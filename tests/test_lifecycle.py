import copy
import json
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

from support import Repo
from udb.bundle import build, load_bundle, verify
from udb.common import MANIFEST, digest, encode
from udb.plan import Plan

SOURCE = "docs/source/guide.md"
OUTPUT = "docs/published/guide.md"


class Lifecycle(Repo):
    trust = None

    def plan(self):
        return Plan(self.snapshot(), self.trust)

    def simulate(self):
        plan = self.plan()
        candidate = build(plan)
        changes = verify(plan, candidate)
        for path, data in changes.items():
            if data is None:
                (self.repo / path).unlink()
            else:
                self.put(path, data)
        if changes:
            self.commit()
            self.trust = digest((self.repo / MANIFEST).read_bytes())
        return candidate, changes

    def test_A09_unowned(self):
        for content in ("# Guide\n", "Manual"):
            file = self.put(OUTPUT, content)
            self.commit()
            self.assertFails("OUTPUT_COLLISION", self.plan)
            self.assertEqual(file.read_text(), content)

    def test_A10_A11_tamper(self):
        self.simulate()
        self.put(OUTPUT, "Manual")
        (self.repo / SOURCE).unlink()
        self.commit()
        self.assertFails("OUTPUT_EDITED", self.plan)
        self.assertEqual((self.repo / OUTPUT).read_text(), "Manual")
        self.put(MANIFEST, "{}")
        self.commit()
        self.assertFails("MANIFEST_UNTRUSTED", self.plan)

    def test_A11_A12_rename_retain_prune(self):
        neighbor = self.put("docs/published/manual.md", "Keep")
        self.commit()
        self.simulate()
        renamed = self.repo / "docs/source/new.md"
        (self.repo / SOURCE).rename(renamed)
        self.commit()
        result, changes = self.simulate()
        self.assertEqual(set(changes), {MANIFEST, "docs/published/new.md"})
        self.assertEqual(result["manifest"]["entries"][0]["status"], "retained_orphan")
        renamed.unlink()
        self.commit()
        self.put(".udb.yml", self.config.replace("retain", "prune_verified"))
        self.commit()
        _, changes = self.simulate()
        self.assertEqual(set(changes), {MANIFEST, OUTPUT, "docs/published/new.md"})
        self.assertEqual(neighbor.read_text(), "Keep")
        self.assertEqual(self.simulate()[1], {})

    def test_A06_A12_A14_dependencies_repeat(self):
        self.put(SOURCE, "---\nbibliography: refs.json\n---\n\n[@key]")
        self.put("docs/source/refs.json", '[{"id":"key"}]')
        self.put("docs/source/other.md", "# Other")
        self.commit()
        self.assertEqual(encode(build(self.plan())), encode(build(self.plan())))
        self.simulate()
        base = self.git("rev-parse", "HEAD")
        candidate, changes = self.simulate()
        self.assertEqual(changes, {})
        self.assertEqual(candidate["report"]["counts"]["converted"], 0)
        self.assertEqual(base, self.git("rev-parse", "HEAD"))
        self.put("docs/source/refs.json", '[{"id":"key","title":"new"}]')
        self.commit()
        self.assertEqual([op["action"] for op in self.plan().ops], ["replace", "retain"])
        self.assertEqual(self.simulate()[0]["report"]["counts"]["converted"], 1)
        with patch("udb.plan.VERSION", "0.1.1"):
            self.assertTrue(all(op["action"] == "replace" for op in self.plan().ops))
        self.put(".udb.yml", self.config.replace("gfm:", "gfm:\n    enabled: false"))
        self.commit()
        self.assertEqual([op["diagnostic"] for op in self.plan().ops], ["RETAINED_ORPHAN"]*2)

    def test_A17_A20_stale_interrupted(self):
        plan = self.plan()
        candidate = build(plan)
        damaged = copy.deepcopy(candidate)
        damaged["files"].append(damaged["files"][0])
        self.assertFails("PATH_UNSAFE", verify, plan, damaged)
        self.put(SOURCE, "[broken](missing.markdown)")
        self.commit()
        self.assertFails("STALE_HEAD", verify, plan, candidate)
        self.assertFails("LINK_UNRESOLVED", build, self.plan())
        self.assertFalse((self.repo / MANIFEST).exists())
        self.assertFalse((self.repo / OUTPUT).exists())
        self.put(SOURCE, "Restored")
        self.commit()
        self.simulate()
        self.assertEqual((self.repo / OUTPUT).read_text(), "Restored\n")
        (self.repo / OUTPUT).unlink()
        self.commit()
        self.assertEqual(self.plan().ops[0]["diagnostic"], "OUTPUT_MISSING")
        self.assertIn(OUTPUT, self.simulate()[1])

    def test_A17_A20_cli(self):
        def run(action, *args, expected=0):
            process = subprocess.run(["./udb", action, "--repo", self.repo, *args], capture_output=True)
            self.assertEqual(process.returncode, expected, process.stderr or process.stdout)
            return json.loads(process.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "bundle"
            plan = Path(tmp) / "plan"
            run("plan", "--out", plan)
            result = run("build", "--plan", plan, "--out", folder)
            args = ["--bundle", folder, "--bundle-digest", result["bundle_digest"]]
            self.assertEqual(run("verify", *args), result)
            self.assertEqual(run("reconcile", *args, "--dry-run")["changes"], [MANIFEST, OUTPUT])
            (folder / "extra").write_text("foreign")
            run("verify", *args, expected=3)
            self.assertFalse(self.git("status", "--porcelain"))
