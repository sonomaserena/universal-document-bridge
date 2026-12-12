import json
import posixpath
import re
import time
from urllib.parse import quote, unquote, urlsplit

from .common import Failure, encode, require, safe, under
from .runtime import IMAGE, pandoc, prepare_image

READER = "markdown-smart-latex_macros+gfm_auto_identifiers"
TARGET = "gfm"
UNSUPPORTED = {"RawBlock", "RawInline", "Div", "Span", "DefinitionList", "LineBlock"}


def nodes(value):
    if isinstance(value, list):
        for item in value:
            yield from nodes(item)
    elif isinstance(value, dict):
        if "t" in value:
            yield value
        for item in value.values():
            yield from nodes(item)


def normalized(value):
    """Retain block boundaries and literals. Join adjacent Str tokens after citation mapping."""
    if isinstance(value, list):
        result = []
        for item in value:
            child = normalized(item)
            if (
                isinstance(child, dict)
                and child.get("t") == "Str"
                and result
                and isinstance(result[-1], dict)
                and result[-1].get("t") == "Str"
            ):
                result[-1]["c"] += child["c"]
            else:
                result.append(child)
        return result
    if isinstance(value, dict):
        if value.get("t") == "SoftBreak":
            return {"t": "Space"}
        return {k: normalized(v) for k, v in value.items()}
    return value


def parity(expected, actual):
    if normalized(expected) != normalized(actual):
        kinds = {n["t"] for n in nodes(expected)}
        detail = "Review structure, literals and heading IDs"
        if "Table" in kinds:
            detail = "Review table spans, cells and document structure"
        raise Failure("LOSS_MATERIAL", detail, "", 4)


def local(source, ref):
    decoded = unquote(ref, errors="strict")
    require(
        not decoded.startswith("/") and "\\" not in decoded and decoded.isprintable(),
        "PATH_UNSAFE",
        "Use a relative local reference",
        source,
    )
    # Resolve legitimate ../ links, then enforce the exact resource allowlist.
    return safe(posixpath.normpath(posixpath.join(posixpath.dirname(source), decoded)))


class Converter:
    def __init__(self, snapshot):
        self.snap = snapshot
        self.parsed = {}
        self.deadlines = {}
        self.warnings = []
        self.dependencies = {}
        self.converted = []

    def parse(self, path):
        if path not in self.parsed:
            raw = self.snap.read(path)
            require(b"\0" not in raw, "LOSS_MATERIAL", "Remove binary content", path, 4)
            raw.decode()
            prepare_image(IMAGE)
            end = time.monotonic() + 60
            ast = json.loads(pandoc(raw, READER, "json", end))
            self.deadlines[path] = end - time.monotonic()
            headings = [n["c"][1][0] for n in nodes(ast["blocks"]) if n["t"] == "Header"]
            require(
                len(set(headings)) == len(headings) and "" not in headings,
                "LOSS_MATERIAL",
                "Use distinct resolvable heading IDs",
                path,
                4,
            )
            self.parsed[path] = (ast, headings)
        return self.parsed[path]

    def warn(self, path, reason):
        require(self.snap.cfg["policies"]["on_loss"] != "fail_all", "LOSS_MATERIAL", reason, path, 4)
        self.warnings.append({"path": path, "detail": reason})

    def resource(self, source, path):
        require(
            any(under(path, root) for root in self.snap.resources[source]),
            "PATH_UNSAFE",
            "Declare resource root",
            source,
        )
        self.dependencies[source].add(path)
        return self.snap.read(path)

    def reference(self, path, node):
        url = node["c"][2][0]
        image = node["t"] == "Image"
        require(
            url and url.isprintable() and "\\" not in url and url == url.strip(),
            "PATH_UNSAFE",
            "Review URL",
            path,
        )
        parts = urlsplit(url)
        if parts.scheme or parts.netloc:
            require(
                not image
                and ((parts.scheme in ("https", "http") and parts.hostname) or parts.scheme == "mailto")
                and not parts.username,
                "PATH_UNSAFE",
                "Remove external media or unsafe scheme",
                path,
            )
            return
        require(not parts.query, "LINK_UNRESOLVED", "Remove local query string", path, 4)
        dest = local(path, parts.path) if parts.path else path
        fragment = unquote(parts.fragment, errors="strict")
        if dest in self.snap.mapping:
            require(not image, "PATH_UNSAFE", "Use a local image asset", path)
            self.dependencies[path].add(dest)
            if fragment:
                require(
                    fragment in self.parse(dest)[1],
                    "LINK_UNRESOLVED",
                    "Repair heading fragment",
                    path,
                    4,
                )
            mapped = self.snap.mapping[dest]
        else:
            require(
                not fragment and not dest.lower().endswith((".md", ".markdown")),
                "LINK_UNRESOLVED",
                "Declare linked document or repair fragment",
                path,
                4,
            )
            data = self.resource(path, dest)
            if image:
                signatures = {
                    ".png": b"\x89PNG\r\n\x1a\n",
                    ".jpg": b"\xff\xd8\xff",
                    ".jpeg": b"\xff\xd8\xff",
                    ".gif": b"GIF8",
                }
                ext = posixpath.splitext(dest)[1].lower()
                require(
                    ext in signatures and data.startswith(signatures[ext]),
                    "PATH_UNSAFE",
                    "Use a matching PNG, JPEG or GIF",
                    path,
                )
            mapped = dest
        rel = posixpath.relpath(mapped, posixpath.dirname(self.snap.mapping[path]))
        node["c"][2][0] = (quote(rel) if parts.path else "") + (
            "#" + quote(fragment) if fragment else ""
        )

    def adapt(self, path, ast):
        meta = ast["meta"]
        require(
            set(meta) <= {"bibliography", "title"},
            "LOSS_MATERIAL",
            "Review unsupported metadata keys",
            path,
            4,
        )
        keys = set()
        if "bibliography" in meta:
            bib = meta.pop("bibliography")
            require(
                bib["t"] == "MetaInlines" and len(bib["c"]) == 1 and bib["c"][0]["t"] == "Str",
                "LOSS_MATERIAL",
                "Use one local CSL JSON bibliography",
                path,
                4,
            )
            filename = local(path, bib["c"][0]["c"])
            items = json.loads(self.resource(path, filename))
            require(
                isinstance(items, list)
                and all(isinstance(i, dict) and isinstance(i.get("id"), str) for i in items),
                "LOSS_MATERIAL",
                "Review CSL JSON IDs",
                path,
                4,
            )
            keys = {i["id"] for i in items}
            require(len(keys) == len(items), "LOSS_MATERIAL", "Remove duplicate citation IDs", path, 4)
            self.warn(
                path, "Bibliography metadata used for key validation only. Citations remain literal."
            )
        if "title" in meta:
            title = meta.pop("title")
            require(title["t"] == "MetaInlines", "LOSS_MATERIAL", "Use a plain title", path, 4)
            ast["blocks"].insert(0, {"t": "Para", "c": [{"t": "Strong", "c": title["c"]}]})
            self.warn(path, "Title metadata displayed as bold text.")
        for node in nodes(ast["blocks"]):
            kind = node["t"]
            require(kind not in UNSUPPORTED, "LOSS_MATERIAL", "Review unsupported " + kind, path, 4)
            if kind == "Cite":
                citations, literal = node["c"]
                require(
                    all(c["citationId"] in keys for c in citations)
                    and len(literal) == 1
                    and literal[0]["t"] == "Str",
                    "LOSS_MATERIAL",
                    "Review unresolved or complex citation",
                    path,
                    4,
                )
                node.update(literal[0])
            elif kind == "Figure":
                attrs, caption, body = node["c"]
                require(
                    attrs == ["", [], []]
                    and len(body) == 1
                    and len(body[0]["c"]) == 1
                    and body[0]["c"][0]["t"] == "Image"
                    and caption == [None, [{"t": "Plain", "c": body[0]["c"][0]["c"][1]}]],
                    "LOSS_MATERIAL",
                    "Review distinct figure caption",
                    path,
                    4,
                )
                node.update(t="Para", c=body[0]["c"])
                self.warn(path, "Implicit figure caption represented by identical image alt text.")
            elif kind in ("Link", "Image"):
                self.reference(path, node)
            elif kind == "Header":
                require(
                    node["c"][1][1:] == [[], []], "LOSS_MATERIAL", "Review heading attributes", path, 4
                )
            elif kind == "Math":
                require(
                    not re.search(
                        r"\\(input|include|href|write|open|read|html|url|def|require)",
                        node["c"][1],
                        re.I,
                    ),
                    "PATH_UNSAFE",
                    "Remove active TeX",
                    path,
                )

    def render(self, path):
        self.dependencies[path] = set()
        try:
            ast, _ = self.parse(path)
            deadline = time.monotonic() + self.deadlines[path]
            self.adapt(path, ast)
            result = pandoc(encode(ast), "json", TARGET, deadline)
            target = json.loads(pandoc(result, TARGET, "json", deadline))
            parity(ast, target)
            self.converted.append(path)
            return result
        except Failure as error:
            error.path = error.path or path
            raise
        except (ValueError, RecursionError, KeyError, TypeError, IndexError):
            raise Failure("LOSS_MATERIAL", "Review encoding, resources and AST", path, 4)
