"""Release qualification: compatibility, ownership and exact candidate example."""
import hashlib
import json
import unittest
from unittest.mock import patch

import yaml

from support import Repo
from udb.bundle import build, verify
from udb.common import ROOT, MANIFEST, digest, encode
from udb.plan import Plan
from udb.sync import trusted_manifest


class ReleaseQualification(Repo):
    def test_A27_unknown_manifest_schema_and_manual_revert_fail_closed(self):
        snapshot = self.snapshot()
        plan = Plan(snapshot)
        for path, data in verify(plan, build(plan)).items():
            self.put(path, data)
        self.commit()
        snap = self.snapshot()
        raw = snap.read(MANIFEST)
        with patch("udb.sync.api", return_value=[{
            "author": {"login": "owner"},
            "commit": {"verification": {"verified": True},
                       "message": "Manual revert\n\nUDB-Manifest: " + digest(raw)}
        }]):
            self.assertFails("MANIFEST_UNTRUSTED", trusted_manifest, snap, "fixture/repo")
        obj = json.loads(raw)
        obj["schema_version"] = 999
        new_raw = encode(obj)
        self.put(MANIFEST, new_raw)
        self.commit()
        self.assertFails("MANIFEST_UNTRUSTED", Plan, self.snapshot(), digest(new_raw))

    def test_A27_cleanup_preview_only_exact_owned_paths(self):
        snap = self.snapshot()
        plan = Plan(snap)
        for path, data in verify(plan, build(plan)).items():
            self.put(path, data)
        self.put("docs/published/manual.md", "Unrelated authored file")
        self.commit()
        snap = self.snapshot()
        raw = snap.read(MANIFEST)
        plan = Plan(snap, digest(raw))
        preview = [(p, e["output_digest"]) for p, e in sorted(plan.old.items())]
        self.assertEqual([p for p, _ in preview], ["docs/published/guide.md"])
        for path, checksum in preview:
            self.assertEqual(digest(snap.read(path)), checksum)
        self.assertFalse(self.git("status", "--porcelain"))
        self.assertEqual(self.git("rev-parse", "HEAD").decode().strip(), snap.sha)
        self.assertEqual(snap.read("docs/published/manual.md"), b"Unrelated authored file")


class ReleaseExample(unittest.TestCase):
    def test_candidate_example_pins_and_optional_boundary(self):
        root = ROOT / "docs/examples/publishing"
        checksum = hashlib.sha256((root / ".udb.yml").read_bytes()).hexdigest()
        jobs = yaml.safe_load((root / "udb.yml").read_text())["jobs"]
        self.assertEqual({job["with"]["config_sha256"] for job in jobs.values()}, {checksum})
        self.assertEqual(len({job["uses"].rsplit("@", 1)[1] for job in jobs.values()}), 1)
        self.assertEqual(jobs["publish"]["permissions"], {"contents": "read"})
        self.assertEqual(jobs["publish"]["needs"], "sync")
        self.assertEqual(jobs["check"]["permissions"], {"contents": "read"})
        self.assertEqual(jobs["sync"]["permissions"], {"contents": "write"})

    def test_stable_workflow_distribution(self):
        # Verify every example resolves the same W, and both reusable workflows use E.
        workflow = "2ee0a9ba1f7792a44cf346b0c849933c274b14da"
        engine = "32d13a910c55c00fca81f82e8fe9d089296e1d9f"
        for path in ("examples/caller-workflow.yml", "examples/pull-request/udb.yml",
                     "docs/examples/publishing/udb.yml"):
            for job in yaml.safe_load((ROOT / path).read_text())["jobs"].values():
                self.assertTrue(job["uses"].endswith("@" + workflow))
        bridge = yaml.safe_load((ROOT / ".github/workflows/bridge.yml").read_text())
        for job in bridge["jobs"].values():
            self.assertEqual([s["uses"] for s in job["steps"]
                              if s.get("uses", "").startswith("sonomaserena/")],
                             ["sonomaserena/universal-document-bridge@" + engine])
        publish = yaml.safe_load((ROOT / ".github/workflows/publish.yml").read_text())
        self.assertEqual(publish["jobs"]["publish"]["steps"][1]["with"]["ref"], engine)
