"""Opt-in, read-only publishing candidate. No Git writes or caller execution.

The conversion container is the security boundary; Pandoc's own --sandbox
cannot be combined with citeproc/PDF and resource embedding in general.
Only vetted AST and explicitly tracked local resources enter the container.
"""
import base64
import collections
import io
import json
import os
import re
import subprocess
import tempfile
import time
import uuid
import zipfile
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

from . import VERSION
from .common import LIMIT, MIB, ROOT, Failure, digest, encode, require, safe, under
from .convert import READER, local, nodes
from .runtime import DOCKER, IMAGE, pandoc

TARGETS = ("docx", "html", "epub", "pdf")
PDF_IMAGE = (ROOT / "publishing-lock/pdf-image").read_text().strip()
META = {"title", "subtitle", "author", "date", "lang", "bibliography", "cover-image"}
MATH_COMMANDS = {
    "frac", "sum", "bar", "sqrt", "alpha", "beta", "gamma", "Delta", "pi",
    "Omega", "times", "cdot", "pm", "le", "ge", "neq", "infty",
    "int", "left", "right", "mathrm", "text", "overline", "mathbf",
}
IMAGE_SIGNATURES = {
    ".png": b"\x89PNG\r\n\x1a\n", ".jpg": b"\xff\xd8\xff", ".jpeg": b"\xff\xd8\xff", ".gif": b"GIF8"
}


def external_link(url):
    # Check the writer's links too. Citeproc may add links from bibliography data.
    parts = urlsplit(url)
    return bool(url.isprintable() and url == url.strip() and "\\" not in url
            and parts.username is None and parts.password is None
            and ((parts.scheme in {"https", "http"} and parts.hostname)
                 or (parts.scheme == "mailto" and not parts.netloc and parts.path)))


def check_attributes(value, source):
    if isinstance(value, list):
        if (len(value) == 3 and isinstance(value[0], str)
                and isinstance(value[1], list) and isinstance(value[2], list)
                and all(isinstance(c, str) for c in value[1])
                and all(isinstance(p, list) and len(p) == 2
                        and all(isinstance(s, str) for s in p) for p in value[2])):
            ident, classes, attrs = value
            require(not ident or re.fullmatch(r"[\w.:-]+", ident), "PATH_UNSAFE", "Review element ID", source)
            require(all(re.fullmatch(r"[\w-]+", c) for c in classes), "PATH_UNSAFE", "Review classes", source)
            for k, v in attrs:
                require((k == "alt" and v.isprintable())
                        or (k in ("width", "height") and re.fullmatch(r"\d{1,4}(?:\.\d{1,3})?(?:%|px|cm|mm|in|pt)?", v)),
                        "PATH_UNSAFE", "Remove unsupported attributes", source)
        for child in value:
            check_attributes(child, source)
    elif isinstance(value, dict):
        for child in value.values():
            check_attributes(child, source)


def prepare(snap, source, directory, target=None):
    raw = snap.read(source)
    require(b"\0" not in raw, "LOSS_MATERIAL", "Remove binary source", source, 4)
    raw.decode()
    ast = json.loads(pandoc(raw, READER, "json", time.monotonic() + 60))
    require(set(ast["meta"]) <= META, "LOSS_MATERIAL", "Review unsupported publishing metadata", source, 4)
    dependencies = {}
    names = {}

    def resource(ref, extensions):
        path = local(source, ref)
        require(any(under(path, root) for root in snap.resources[source]),
                "PATH_UNSAFE", "Declare local resource root", source)
        suffix = PurePosixPath(path).suffix.lower()
        require(suffix in extensions, "PATH_UNSAFE", "Use an approved resource type", source)
        data = snap.read(path)
        if suffix in IMAGE_SIGNATURES:
            require(data.startswith(IMAGE_SIGNATURES[suffix]), "PATH_UNSAFE", "Use matching image bytes", source)
        else:
            data.decode()
            require(b"\0" not in data, "PATH_UNSAFE", "Remove binary bibliography", source)
        if path not in names:
            name = "resource-" + str(len(names) + 1) + suffix
            (directory / name).write_bytes(data)
            names[path] = name
        dependencies[path] = digest(data)
        return names[path]

    if "bibliography" in ast["meta"]:
        bib = ast["meta"]["bibliography"]
        require(bib["t"] == "MetaInlines" and len(bib["c"]) == 1 and bib["c"][0]["t"] == "Str",
                "LOSS_MATERIAL", "Declare one local BibTeX or CSL JSON bibliography", source, 4)
        bib["c"][0]["c"] = resource(bib["c"][0]["c"], {".bib", ".json"})
    if "cover-image" in ast["meta"]:
        cover = ast["meta"]["cover-image"]
        require(cover["t"] == "MetaInlines" and len(cover["c"]) == 1 and cover["c"][0]["t"] == "Str",
                "LOSS_MATERIAL", "Declare one local EPUB cover image", source, 4)
        if target == "epub":
            cover["c"][0]["c"] = resource(cover["c"][0]["c"], IMAGE_SIGNATURES)
        else:
            # This metadata field is EPUB-specific; it is not a body figure.
            del ast["meta"]["cover-image"]
    for k, v in ast["meta"].items():
        if k not in {"bibliography", "cover-image"}:
            require(v["t"] in {"MetaInlines", "MetaString", "MetaList"}
                    and all(n["t"] in {"MetaInlines", "MetaString", "MetaList", "Str", "Space", "SoftBreak"}
                            for n in nodes(v)), "LOSS_MATERIAL", "Use plain publishing metadata", source, 4)
    headings = [n["c"][1][0] for n in nodes(ast["blocks"]) if n["t"] == "Header"]
    require(len(headings) == len(set(headings)), "LOSS_MATERIAL", "Use unique heading IDs", source, 4)
    check_attributes(ast, source)
    for n in nodes(ast["blocks"]):
        kind = n["t"]
        require(kind not in {"RawBlock", "RawInline"}, "PATH_UNSAFE", "Remove raw HTML/TeX", source)
        if kind == "Math":
            expr = n["c"][1]
            require(not re.search(r"[%#]|\^\^", expr)
                    and all(cmd in MATH_COMMANDS for cmd in re.findall(r"\\([A-Za-z]+)", expr))
                    and not re.search(r"\\[^A-Za-z{} ,;!]", expr),
                    "PATH_UNSAFE", "Review unsupported math commands", source)
        if kind in {"Link", "Image"}:
            url = n["c"][2][0]
            require(url and url == url.strip() and url.isprintable() and "\\" not in url,
                    "PATH_UNSAFE", "Review URL", source)
            parts = urlsplit(url)
            if kind == "Image":
                require(not parts.scheme and not parts.netloc and not parts.query and not parts.fragment,
                        "PATH_UNSAFE", "Use a tracked local image", source)
                n["c"][2][0] = resource(parts.path, IMAGE_SIGNATURES)
            elif parts.scheme:
                require(external_link(url),
                        "PATH_UNSAFE", "Use safe external hyperlinks", source)
            else:
                require(not parts.netloc and not parts.path and not parts.query
                        and unquote(parts.fragment) in headings,
                        "LINK_UNRESOLVED", "Publishing v1 candidate supports same-document anchors only", source, 4)
    return ast, dependencies


def run_writer(ast, directory, target):
    image = PDF_IMAGE if target == "pdf" else IMAGE
    require(re.fullmatch(r"pandoc/(?:core|latex)@sha256:[a-f0-9]{64}", image),
            "TOOLCHAIN_UNAVAILABLE", "Review immutable image pin", "", 6)
    # Image acquisition occurs outside document execution and only for enabled targets.
    result = subprocess.run(DOCKER + ["pull", image], capture_output=True, timeout=180)
    require(result.returncode == 0, "TOOLCHAIN_UNAVAILABLE", "Acquire reviewed publishing image", "", 6)
    name = "udb-publish-" + uuid.uuid4().hex
    writer = {"docx": "docx", "html": "html5", "epub": "epub3", "pdf": "pdf"}[target]
    args = DOCKER + [
        "run", "-i", "--rm", "--pull=never", "--name", name,
        "--read-only", "--network", "none", "--user", "65534:65534",
        "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--memory", "1g", "--cpus", "1", "--pids-limit", "64",
        "--tmpfs", "/tmp:rw,noexec,nosuid,size=128m,mode=1777",
        "--ulimit", "data=805306368", "--ulimit", "cpu=110", "--log-driver", "none",
        "--mount", "type=bind,src=" + str(directory) + ",dst=/input,readonly",
        "--workdir", "/input", "--env", "HOME=/tmp", "--env", "XDG_CACHE_HOME=/tmp",
        "--env", "TEXMFVAR=/tmp/texmf-var", "--env", "SOURCE_DATE_EPOCH=1735689600",
        "--entrypoint", "pandoc", image, "--from=json", "--to=" + writer,
        "--standalone", "--citeproc", "--fail-if-warnings", "--output=-"
    ]
    if target == "html":
        args += ["--embed-resources", "--mathml"]
    if target == "epub":
        args += ["--mathml"]
    if target == "pdf":
        args += ["--pdf-engine=xelatex", "--pdf-engine-opt=-no-shell-escape", "-V", "mainfont=DejaVu Serif"]
    with tempfile.TemporaryFile() as stdin, tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        stdin.write(encode(ast))
        stdin.seek(0)
        with subprocess.Popen(args, stdin=stdin, stdout=out, stderr=err) as process:
            deadline = time.monotonic() + 120
            while process.poll() is None:
                if time.monotonic() > deadline or out.tell() > 32 * MIB or err.tell() > MIB:
                    process.kill()
                    subprocess.run(DOCKER + ["kill", name], capture_output=True, timeout=10)
                    raise Failure("RESOURCE_LIMIT", "Reduce publishing complexity", "", 7)
                time.sleep(0.02)
            require(out.tell() <= 32 * MIB and err.tell() <= MIB and process.returncode != 137,
                    "RESOURCE_LIMIT", "Reduce publishing complexity", "", 7)
            require(process.returncode not in {125, 126, 127}, "TOOLCHAIN_UNAVAILABLE",
                    "Check Docker and pinned publishing image", "", 6)
            if process.returncode != 0:
                err.seek(0)
                diagnostic = err.read(MIB).decode("utf-8", errors="replace").lower()
                # A wrong-architecture image cannot start; report a toolchain fault, not material loss.
                require("exec format error" not in diagnostic, "TOOLCHAIN_UNAVAILABLE",
                        "Check publishing image platform matches the host", "", 6)
                reasons = (
                    (("fontspec error", "font cannot be found", "font not found"), "Check pinned image font availability"),
                    (("xelatex not found",), "Check XeLaTeX installation in pinned image"),
                    (("incompatible api", "incompatible pandoc", "api version"), "Check Pandoc JSON AST version compatibility"),
                    (("read-only file system", "permission denied", "cannot write", "cannot open"), "Check isolated scratch-directory permissions"),
                    (("missing character", "missing glyph"), "Check font glyph coverage"),
                    (("latex error", "error producing pdf"), "Check isolated LaTeX writer and required packages"),
                )
                detail = next((label for needles, label in reasons if any(n in diagnostic for n in needles)),
                              "Review isolated publishing writer diagnostics")
                raise Failure("LOSS_MATERIAL", detail, "", 4)
            out.seek(0)
            return out.read()


def xml(data):
    # Allow only the fixed inert HTML5 doctype in EPUB XHTML.
    data = re.sub(rb"<!DOCTYPE\s+html\s*>", b"", data, flags=re.I)
    require(b"<!DOCTYPE" not in data.upper() and b"<!ENTITY" not in data.upper(),
            "PATH_UNSAFE", "Review package XML")
    return ET.fromstring(data)


def local_tag(tag):
    return tag.rsplit("}", 1)[-1]


class Markup(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = collections.Counter()
        self.text = []
        self.ids = set()
        self.links = []
        self.images = []
        self.active = False
        self.tasks = []
        self.starts = []
        self.language = None

    def handle_starttag(self, tag, attrs):
        self.tags[tag] += 1
        values = dict(attrs)
        self.active |= tag in {"script", "iframe", "object", "embed", "form", "base", "link",
                               "svg", "audio", "video", "source"} or any(
            k.startswith("on") or k in {"srcset", "http-equiv", "ping", "formaction"} for k in values)
        if tag == "input":
            self.active |= values.get("type") != "checkbox"
            self.tasks.append("checked" in values)
        if tag == "ol":
            self.starts.append(values.get("start", "1"))
        if tag == "html":
            self.language = values.get("lang")
        if "id" in values:
            require(values["id"] not in self.ids, "LINK_UNRESOLVED", "Review duplicate HTML anchors", "", 4)
            self.ids.add(values["id"])
        if tag == "a" and "href" in values:
            self.links.append(values["href"])
        if tag == "img":
            self.images.append(values)

    def handle_data(self, data):
        self.text.append(data)


def inspect_output(data, target, ast, dependencies):
    """Bounded native package checks, deliberately not full semantic certification."""
    counts = collections.Counter(n["t"] for n in nodes(ast["blocks"]))
    checks = []
    if target in {"docx", "epub"}:
        with zipfile.ZipFile(io.BytesIO(data)) as package:
            names = package.namelist()
            require(len(names) == len(set(names)) <= 4096
                    and sum(i.file_size for i in package.infolist()) <= LIMIT
                    and all(not n.startswith("/") and ".." not in PurePosixPath(n).parts
                            and "\\" not in n for n in names),
                    "PATH_UNSAFE", "Review publishing package members")
            require(package.testzip() is None, "LOSS_MATERIAL", "Review damaged package", "", 4)
            if target == "docx":
                for n in ("[Content_Types].xml", "_rels/.rels", "word/document.xml", "word/_rels/document.xml.rels"):
                    require(n in names, "LOSS_MATERIAL", "Missing Word package part", "", 4)
                body = xml(package.read("word/document.xml"))
                tags = collections.Counter(local_tag(e.tag) for e in body.iter())
                require(tags["tbl"] >= counts["Table"] and tags["oMath"] >= counts["Math"]
                        and tags["footnoteReference"] >= counts["Note"]
                        and tags["drawing"] >= counts["Image"], "LOSS_MATERIAL", "Review missing Word structures", "", 4)
                rels = xml(package.read("word/_rels/document.xml.rels"))
                media = set()
                for rel in rels:
                    dest = rel.attrib["Target"]
                    if rel.get("TargetMode") == "External":
                        require(rel.get("Type", "").endswith("/hyperlink") and external_link(dest),
                                "PATH_UNSAFE", "Review external Word relationship")
                    elif rel.get("Type", "").endswith("/image"):
                        require(dest.startswith("media/") and "word/" + dest in names,
                                "LOSS_MATERIAL", "Repair Word media relationship", "", 4)
                        media.add(rel.attrib["Id"])
                embeds = [e.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
                          for e in body.iter() if local_tag(e.tag) == "blip"]
                require(len(embeds) >= counts["Image"] and set(embeds) <= media,
                        "LOSS_MATERIAL", "Review unlinked Word drawings", "", 4)
                checks += ["Word ZIP, XML, tables, equations, footnote anchors and media relationships"]
            else:
                require(package.read("mimetype") == b"application/epub+zip"
                        and names[0] == "mimetype"
                        and package.getinfo("mimetype").compress_type == zipfile.ZIP_STORED,
                        "LOSS_MATERIAL", "Review EPUB mimetype", "", 4)
                container = xml(package.read("META-INF/container.xml"))
                opfs = [e.attrib["full-path"] for e in container.iter() if local_tag(e.tag) == "rootfile"]
                require(len(opfs) == 1 and opfs[0] in names, "LOSS_MATERIAL", "Review EPUB package", "", 4)
                opf = xml(package.read(opfs[0]))
                require(any("nav" in e.attrib.get("properties", "").split() for e in opf.iter())
                        and any(local_tag(e.tag) == "itemref" for e in opf.iter()),
                        "LOSS_MATERIAL", "Review EPUB navigation and spine", "", 4)
                if "cover-image" in ast["meta"]:
                    require(any("cover-image" in e.attrib.get("properties", "").split() for e in opf.iter()),
                            "LOSS_MATERIAL", "Review missing EPUB cover relationship", "", 4)
                docs = [xml(package.read(n)) for n in names if n.endswith(".xhtml")]
                for doc in docs:
                    for element in doc.iter():
                        tag = local_tag(element.tag)
                        require(tag not in {"script", "iframe", "object", "embed", "form"}
                                and not any(local_tag(a).lower().startswith("on") for a in element.attrib),
                                "PATH_UNSAFE", "Review active EPUB markup")
                        for attr, value in element.attrib.items():
                            if local_tag(attr) in {"href", "src"}:
                                ref = urlsplit(value)
                                require((not ref.scheme and not ref.netloc and not value.startswith(("/", "\\")))
                                        or (tag == "a" and external_link(value)),
                                        "PATH_UNSAFE", "Review EPUB resource or hyperlink")
                tags = collections.Counter(local_tag(e.tag) for doc in docs for e in doc.iter())
                require(tags["table"] >= counts["Table"] and tags["math"] >= counts["Math"]
                        and tags["img"] >= counts["Image"], "LOSS_MATERIAL", "Review EPUB structures", "", 4)
                checks += ["EPUB ZIP, container, OPF, spine, navigation, tables, equations and images"]
            images = {digest(package.read(n)) for n in names if PurePosixPath(n).suffix.lower() in IMAGE_SIGNATURES}
            expected = {sha for p, sha in dependencies.items() if PurePosixPath(p).suffix.lower() in IMAGE_SIGNATURES}
            require(expected <= images, "LOSS_MATERIAL", "Review missing or changed embedded media", "", 4)
            checks.append("Embedded local image bytes")
    elif target == "html":
        parser = Markup()
        parser.feed(data.decode())
        parser.close()
        require(not parser.active and all(u and (u.startswith("#") or external_link(u)) for u in parser.links),
                "PATH_UNSAFE", "Review active HTML or unsafe hyperlinks")
        expected = {sha for p, sha in dependencies.items() if PurePosixPath(p).suffix.lower() in IMAGE_SIGNATURES}
        embedded = set()
        for image in parser.images:
            prefix, _, payload = image.get("src", "").partition(",")
            require(prefix in {"data:image/png;base64", "data:image/jpeg;base64", "data:image/gif;base64"},
                    "PATH_UNSAFE", "Review embedded HTML image type")
            embedded.add(digest(base64.b64decode(payload, validate=True)))
        require(embedded == expected, "LOSS_MATERIAL", "Review changed HTML media", "", 4)
        require(parser.tags["table"] >= counts["Table"] and parser.tags["math"] >= counts["Math"]
                and parser.tags["img"] == counts["Image"],
                "LOSS_MATERIAL", "Review HTML structures and embedded images", "", 4)
        require(all(not u.startswith("#") or unquote(u[1:]) in parser.ids for u in parser.links),
                "LINK_UNRESOLVED", "Review HTML anchors", "", 4)
        checks += ["HTML structure, local anchors, embedded images and active-tag check"]
    else:
        require(data.startswith(b"%PDF-") and data.rstrip().endswith(b"%%EOF"),
                "LOSS_MATERIAL", "Review PDF output", "", 4)
        checks += ["PDF signature and end marker only"]
    return checks


def export(snap, source, target):
    require(target in TARGETS, "CONFIG_INVALID", "Select a publishing target", source, 2)
    with tempfile.TemporaryDirectory(prefix="udb-publish-") as tmp:
        directory = Path(tmp)
        directory.chmod(0o755)
        ast, dependencies = prepare(snap, source, directory, target)
        derived_title = False
        if target == "epub":
            if "title" not in ast["meta"]:
                heading = next((n for n in nodes(ast["blocks"])
                                if n["t"] == "Header" and n["c"][0] == 1), None)
                require(heading is not None and heading["c"][2],
                        "LOSS_MATERIAL", "EPUB requires a title or first-level heading", source, 4)
                require(all(n["t"] in {"Str", "Space", "SoftBreak", "Emph", "Strong", "Code"}
                            for n in nodes(heading["c"][2])), "LOSS_MATERIAL",
                        "Supply explicit plain EPUB title metadata", source, 4)
                ast["meta"]["title"] = {"t": "MetaInlines", "c": heading["c"][2]}
                derived_title = True
            # Pandoc generates a random UUID otherwise. Bind edition identity to
            # source and tracked dependency bytes, not a runner path or time.
            edition = digest(encode([digest(snap.read(source)), dependencies]))
            ast["meta"]["identifier"] = {"t": "MetaString", "c": "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "udb:" + edition))}
        data = run_writer(ast, directory, target)
        checks = inspect_output(data, target, ast, dependencies)
    # A native package check alone does not certify source parity, layout, or
    # reproducibility. The candidate is retained for review, not auto-committed.
    limitations = ["Review semantic fidelity, reading order, layout and accessibility before use.",
                   "Committed binary outputs remain disabled."]
    if target == "pdf":
        limitations.append("Untagged PDF profile. Check text, links and pagination. Bytes can vary.")
    elif target == "docx":
        limitations.append("Review table page breaks, headings and reading order in Word.")
    if "lang" not in ast["meta"]:
        limitations.append("Document language unspecified. Review language metadata.")
    if any(n["t"] == "Image" and not n["c"][1] for n in nodes(ast["blocks"])):
        limitations.append("Empty image text. Confirm decorative intent or supply alternative text.")
    return data, dict(
        source=source, target=target, source_sha256=digest(snap.read(source)),
        mappings=["EPUB title derived from first-level heading"] if derived_title else [],
        dependencies=dependencies, output_sha256=digest(data), bytes=len(data),
        status="review_required", checks=checks,
        limitations=limitations,
    )


def publish_all(snap, folder, targets=None):
    enabled = [t for t in TARGETS if snap.cfg["outputs"].get(t, {}).get("enabled")]
    targets = targets or enabled
    require(targets and set(targets) <= set(enabled), "CONFIG_INVALID", "Enable requested artifact targets", "", 2)
    entries, total = [], 0
    folder.mkdir(mode=0o700)
    for target in targets:
        root = snap.cfg["outputs"][target]["destination"]
        for source in sorted(snap.mapping):
            try:
                data, entry = export(snap, source, target)
                total += len(data)
                require(total <= LIMIT, "RESOURCE_LIMIT", "Reduce publication batch", source, 7)
                rel = source if len(snap.cfg["sources"]) > 1 else next(
                    source[len(rule["root"]) + 1:] for rule in snap.cfg["sources"] if under(source, rule["root"]))
                path = safe(root + "/" + str(PurePosixPath(rel).with_suffix("." + target)))
                output = folder / path
                output.parent.mkdir(parents=True, exist_ok=True)
                with output.open("xb") as stream:
                    stream.write(data)
                entry["path"] = path
                entries.append(entry)
            except Failure as error:
                entries.append(dict(source=source, target=target, status="blocked", code=error.code,
                                    detail=error.detail, path=error.path))
            except (OSError, ValueError, KeyError, TypeError, IndexError, RecursionError,
                    ET.ParseError, zipfile.BadZipFile, subprocess.SubprocessError):
                entries.append(dict(source=source, target=target, status="blocked",
                                    code="PUBLISHING_UNAVAILABLE", detail="Review toolchain, package and source syntax"))
    snap.verify_sources()
    summary = dict(schema_version=1, engine_version=VERSION, source_sha=snap.sha, entries=entries,
                   status="partial" if any(e["status"] == "blocked" for e in entries) else "review_required")
    (folder / "report.json").write_bytes(encode(summary))
    return summary
