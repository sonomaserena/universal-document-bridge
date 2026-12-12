import hashlib
import re
import unittest

import yaml

from udb.common import ROOT


class Workflow(unittest.TestCase):
    def test_A16_A19_caller_boundary_and_pins(self):
        caller = yaml.safe_load((ROOT / "examples/caller-workflow.yml").read_text())
        workflow = yaml.safe_load((ROOT / ".github/workflows/bridge.yml").read_text())
        action = yaml.safe_load((ROOT / "action.yml").read_text())
        check = caller["jobs"]["check"]
        sync = caller["jobs"]["sync"]
        self.assertEqual(check["permissions"], {"contents": "read"})
        self.assertEqual(sync["permissions"], {"contents": "write"})
        self.assertEqual(check["uses"], sync["uses"])
        self.assertIn("github.ref == 'refs/heads/main'", sync["if"])
        self.assertEqual(workflow["jobs"]["build"]["permissions"], {"contents": "read"})
        gated = workflow["jobs"]["synchronize"]
        self.assertIn("github.event.repository.default_branch", gated["if"])
        self.assertIn("github.event_name == 'push'", gated["if"])
        self.assertEqual(gated["needs"], "build")
        for document in [workflow, caller, action]:
            source = yaml.safe_dump(document)
            self.assertNotIn("pull_request_target", source)
            self.assertNotIn("secrets:", source)
            for pin in re.findall(r"uses: (\S+)", source):
                self.assertRegex(pin, r"@[0-9a-f]{40}$")
        build = workflow["jobs"]["build"]["steps"]
        self.assertIn("github.event.pull_request.head.repo.full_name != github.repository", build[0]["if"])
        self.assertIn("exit 1", build[0]["run"])
        for checkout in (build[1], gated["steps"][0]):
            self.assertFalse(checkout["with"]["persist-credentials"])
        self.assertTrue(gated["steps"][1]["with"]["skip-decompress"])
        self.assertIn("needs.build.outputs.report_artifact", gated["steps"][1]["with"]["artifact-ids"])

    def test_A18_reviewed_pr_template(self):
        for name in ("caller-workflow.yml", "pull-request/udb.yml"):
            path = ROOT / "examples" / name
            config = (path.parent / ".udb.yml").read_bytes()
            jobs = yaml.safe_load(path.read_text())["jobs"]
            for job in jobs.values():
                self.assertEqual(job["with"]["config_sha256"], hashlib.sha256(config).hexdigest())
            self.assertEqual(jobs["check"]["permissions"], {"contents": "read"})
            strategy = yaml.safe_load(config)["policies"]["synchronization"]
            self.assertEqual(jobs["sync"]["with"]["sync_strategy"], strategy)
            if strategy == "pull_request":
                self.assertEqual(jobs["sync"]["permissions"], {"contents": "write", "pull-requests": "write"})
