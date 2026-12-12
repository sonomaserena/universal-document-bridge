"""Exercise all five UDB targets against the immutable master fixture.

A safe GFM rejection is a negative test, not a successful conversion.
Rich outputs are review candidates until the remaining fidelity gates pass.
Run only against the checked-in synthetic fixture, never arbitrary input.
"""
import collections
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from xml.etree import ElementTree as ET
import zipfile

from udb.common import ROOT, Failure, digest, encode
from udb.convert import Converter, READER, nodes
from udb.inventory import Snapshot
from udb.publishing import TARGETS, Markup, export
from udb.runtime import pandoc

FIXTURE = ROOT / "tests/fixtures/udb-master-test"
EXPECTED = json.loads((FIXTURE / "expected-results.json").read_bytes())


def hashes():
    actual = {name: digest((FIXTURE / name).read_bytes()) for name in EXPECTED["files"]}
    assert actual == EXPECTED["files"], "Canonical fixture hash mismatch"
    return actual


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), "-c", "user.name=Fixture",
                                   "-c", "user.email=fixture@example.invalid", *args])


def repository(repo):
    git(repo, "init", "-q", "-b", "main")
    shutil.copytree(FIXTURE, repo / "source")
    (repo / "source/positive.md").write_text("# Positive fixture\n\n- [x] Complete\n- [ ] Pending\n\nUDB-POSITIVE-001.\n")
    (repo / ".udb.yml").write_text(
        "schema_version: 1\nsources:\n  - root: source\n    dialect: pandoc-markdown\n"
        "outputs:\n  gfm: {destination: output/gfm, storage: artifact}\n"
        + "".join("  " + t + ": {enabled: true, destination: output/" + t + ", storage: artifact}\n" for t in TARGETS)
        + "policies:\n  synchronization: artifact_only\n  deletion: retain\n")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "Regression fixture")
    return Snapshot(repo, publishing=True)


ALT = "Three boxes labeled Source, Validate, and Publish, joined by arrows."
CAPTION = "Figure A. Three stages in the synthetic archive workflow."
MANUAL = "https://pandoc.org/MANUAL.html"


def check_navigation(links):
    assert MANUAL in links
    for anchor in ("introduction", "tabular-records", "fn1", "fn2"):
        assert any(url.endswith("#" + anchor) for url in links), anchor


def content_checks(path, target):
    # These are fixture-specific checks; broader source parity is still open.
    if target == "docx":
        with zipfile.ZipFile(path) as z:
            documents = [ET.fromstring(z.read(n)) for n in ("word/document.xml", "word/footnotes.xml")]
            text = " ".join("".join(e.itertext()) for e in documents)
            word = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
            body = documents[0]
            assert any(e.get("descr") == ALT for e in body.iter())
            assert any(e.get("Target") == MANUAL for e in ET.fromstring(z.read("word/_rels/document.xml.rels")))
            refs = [e.get(word+"id") for e in body.iter(word+"footnoteReference")]
            assert len(set(refs)) == 2 and set(refs) <= {e.get(word+"id") for e in documents[1].iter(word+"footnote")}
            anchors = {e.get(word+"anchor") for e in body.iter(word+"hyperlink") if word+"anchor" in e.attrib}
            assert len(anchors) == 2 and anchors <= {e.get(word+"name") for e in body.iter(word+"bookmarkStart")}
            assert sum(e.get(word+"val", "").startswith("Heading") for e in body.iter(word+"pStyle")) >= 16
    elif target == "epub":
        with zipfile.ZipFile(path) as z:
            docs = [ET.fromstring(z.read(n)) for n in z.namelist() if n.endswith(".xhtml")]
            text = " ".join(" ".join(doc.itertext()) for doc in docs)
            elements = [e for doc in docs for e in doc.iter()]
            assert all(doc.get("lang") == "en-US" for doc in docs)
            assert any(e.get("alt") == ALT for e in elements)
            assert any(e.tag.endswith("}ol") and e.get("start") == "3" for e in elements)
            assert ["checked" in e.attrib for e in elements if e.get("type") == "checkbox"] == EXPECTED["task_states"]
            check_navigation([e.get("href", "") for e in elements])
    elif target == "html":
        p = Markup()
        p.feed(path.read_text())
        text = " ".join(p.text)
        assert p.tasks == EXPECTED["task_states"] and str(EXPECTED["expected_ordered_list_start"]) in p.starts
        assert p.language == "en-US" and [i.get("alt") for i in p.images] == [ALT]
        assert p.tags["figcaption"] == 1 and p.tags["h1"] >= 8
        check_navigation(p.links)
    else:
        if not shutil.which("pdftotext"):
            return ["PDF extraction tool unavailable; layout and text checks pending"]
        text = subprocess.check_output(["pdftotext", str(path), "-"], timeout=30).decode()
    # Normalize whitespace between XML runs, but do not claim exact text parity.
    compact = " ".join(text.split())
    if target != "pdf":
        assert CAPTION in compact
    assert "left|right" in compact and "status=ready" in compact
    for sentinel in EXPECTED["sentinels"]:
        assert sentinel in compact, "Missing sentinel: " + sentinel
    for literal in ("CAT-0042", "12.50", "First observation.", "Second observation.",
                    "Synthetic Archive Protocols", "Controlled Field Observations"):
        assert literal in compact, "Missing protected fixture content: " + literal
    return ["Opening/final sentinels, selected protected literals, table paragraphs and bibliography present"]


def main():
    target = sys.argv[1]
    output = Path(sys.argv[2]).resolve()
    output.mkdir(parents=True, exist_ok=True)
    before = hashes()
    result = dict(target=target, fixture=EXPECTED["fixture_id"], input_hashes=before)
    try:
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            snap = repository(repo)
            source = "source/" + EXPECTED["source"]
            ast = json.loads(pandoc(snap.read(source), READER, "json", time.monotonic() + 60))
            counts = collections.Counter(n["t"] for n in nodes(ast["blocks"]))
            for kind, expected in EXPECTED["expected_source_ast"].items():
                assert counts[kind] == expected, (kind, counts[kind], expected)
            if target == "gfm":
                positive = Converter(snap).render("source/positive.md")
                assert b"UDB-POSITIVE-001." in positive
                (output / "positive.md").write_bytes(positive)
                try:
                    data = Converter(snap).render(source)
                except Failure as exc:
                    assert exc.code == "LOSS_MATERIAL", exc.code
                    result.update(status="expected_rejection", code=exc.code, detail=exc.detail,
                                  positive="passed", master_conversion="not produced")
                else:
                    (output / "master.md").write_bytes(data)
                    raise AssertionError("Strict GFM unexpectedly accepted the rich fixture; review semantic preservation")
            else:
                data, entry = export(snap, source, target)
                path = output / ("master." + target)
                path.write_bytes(data)
                result.update(entry)
                result["fixture_checks"] = content_checks(path, target)
                result["status"] = "review_required"
                # Positive path should work independently of the rich fixture.
                data, positive = export(snap, "source/positive.md", target)
                (output / ("positive." + target)).write_bytes(data)
                result["positive"] = positive["status"]
            if target == "epub":
                # Independent cover fixture, leaving the immutable master untouched.
                (repo / "source/cover.md").write_text("---\ntitle: Cover fixture\ncover-image: assets/bridge-diagram.png\nlang: en-US\n---\n# Cover example\n\nUDB-COVER-001.\n")
                git(repo, "add", "source/cover.md")
                git(repo, "commit", "-qm", "Independent cover fixture")
                snap = Snapshot(repo, publishing=True)
                covered, cover_report = export(snap, "source/cover.md", "epub")
                (output / "cover.epub").write_bytes(covered)
                result["cover"] = cover_report["status"]
            snap.verify_sources()
            assert not git(repo, "status", "--porcelain")
            result["source_integrity"] = "passed"
    except (Failure, AssertionError, OSError, ValueError, KeyError, subprocess.SubprocessError, ET.ParseError, zipfile.BadZipFile) as exc:
        result.update(status="blocked", code=getattr(exc, "code", type(exc).__name__),
                      detail=getattr(exc, "detail", str(exc))[:300])
    finally:
        assert hashes() == before, "Fixture changed"
        (output / "report.json").write_bytes(encode(result))
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["status"] == "blocked" else 0


if __name__ == "__main__":
    sys.exit(main())
