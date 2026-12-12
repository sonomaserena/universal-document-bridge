import base64
import os
import subprocess
import time
from pathlib import Path

from support import Repo

from udb.common import MIB, ROOT, digest
from udb.config import load
from udb.convert import Converter, parity
from udb.runtime import DOCKER, FLAGS, IMAGE, pandoc, prepare_image

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)
GUIDE = "docs/source/guide.md"


class Core(Repo):
    def test_A02_A13_config_selection(self):
        self.assertEqual(self.snapshot().mapping, {GUIDE: "docs/published/guide.md"})
        for suffix in ["foo: bad", "schema_version: 1", "x: !evil 1", "x: *bad", "["]:
            self.assertFails("CONFIG_INVALID", load, (self.config + suffix).encode())
        for old, new, code in [
            ("version: 1", "version: 2", "CONFIG_INVALID"),
            ("docs/published", "docs/source/x", "PATH_UNSAFE"),
            ("docs/published", "../escape", "PATH_UNSAFE"),
        ]:
            self.assertFails(code, load, self.config.replace(old, new).encode())
        self.put("docs/source/Guide.markdown", "Collision")
        self.commit()
        self.assertFails("OUTPUT_COLLISION", self.snapshot)

    def test_A03_A04_A05_A06_A14_golden(self):
        file = self.put(GUIDE, (ROOT / "tests/core.md").read_bytes())
        self.put("docs/source/refs.json", '[{"id":"key"}]')
        self.put("docs/source/a.png", PNG)
        self.commit()
        before = digest(file.read_bytes())
        for _ in range(2):
            snap = self.snapshot()
            actual = Converter(snap).render(GUIDE)
            self.assertEqual(actual, (ROOT / "tests/golden.md").read_bytes())
            snap.verify_sources()
            self.assertEqual(before, digest(file.read_bytes()))
            self.assertFalse(Path("/tmp/udb-test-canary").exists())
        self.assertFails("LOSS_MATERIAL", parity, ["first", "last"], ["first"])

    def test_A04_A05_A08_A20_rejections(self):
        for body, detail in [
            ("Word\n:   definition", "DefinitionList"),
            ("# Heading {#custom}", "heading"),
            ("[@missing]", "citation"),
            ("+---+---+\n| a | b |\n+===+===+\n| spans |\n+---+---+", "table"),
            ("![bad](missing.png)", "missing"),
            ("[bad](#absent)", "fragment"),
            ("<script>alert(1)</script>", "Raw"),
            ("![bad](https://example.invalid/a.png)", "external"),
            ("[bad](../../../escape)", "path"),
        ]:
            with self.subTest(detail=detail):
                self.put(GUIDE, body)
                self.commit()
                with self.assertRaises(Exception) as caught:
                    Converter(self.snapshot()).render(GUIDE)
                self.assertIn(detail, caught.exception.detail)
                self.assertFalse(self.git("status", "--porcelain"))

    def test_A07_A08_links(self):
        self.put(
            GUIDE,
            "[other](other.markdown#hi-1) [web](https://example.invalid/x)\n\n![logo](../assets/logo.png)",
        )
        self.put("docs/source/other.markdown", "# Hi\n\n# Hi")
        self.put("docs/assets/logo.png", PNG)
        self.commit()
        conv = Converter(self.snapshot())
        result = conv.render(GUIDE)
        for literal in (b"other.md#hi-1", b"https://example.invalid/x", b"../assets/logo.png"):
            self.assertIn(literal, result)
        (self.repo / "docs/source/other.markdown").rename(self.repo / "docs/source/moved.md")
        self.commit()
        self.assertFails("LINK_UNRESOLVED", Converter(self.snapshot()).render, GUIDE)

    def test_A20_A21_boundaries(self):
        canary = self.put("secret", "canary")
        (self.repo / "docs/source/bad.md").symlink_to(canary)
        self.commit()
        self.assertFails("PATH_UNSAFE", self.snapshot)
        probe = """test ! -e /var/run/docker.sock && test ! -e "$1" && test -z "$UDB_CANARY" &&
        test "$(id -u)" = 65534 && test ! -w / && ! grep -q eth /proc/net/dev &&
        grep -q 'NoNewPrivs:.*1' /proc/self/status && grep -q 'CapEff:.*0000000000000000' /proc/self/status"""
        subprocess.run(
            DOCKER + FLAGS + ["--entrypoint", "/bin/sh", prepare_image(IMAGE), "-c", probe, "probe", str(canary)],
            check=True,
            env=dict(os.environ, UDB_CANARY="canary"),
            timeout=20,
        )
        self.assertFails("RESOURCE_LIMIT", pandoc, b"", "markdown", "json", time.monotonic() - 1)
        self.assertEqual(canary.read_text(), "canary")

    def test_A06_locked_extensions(self):
        for dialect in ("markdown", "gfm"):
            actual = subprocess.check_output(
                DOCKER + FLAGS + [prepare_image(IMAGE), "--list-extensions=" + dialect], timeout=20
            )
            self.assertEqual(actual, (ROOT / "profiles" / (dialect + ".txt")).read_bytes())

    def test_A21_size(self):
        self.put(GUIDE, b"x" * (10 * MIB + 1))
        self.commit()
        self.assertFails("RESOURCE_LIMIT", self.snapshot)
