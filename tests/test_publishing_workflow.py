"""Static invariants for the optional reusable workflow."""
import re
import unittest

import yaml

from udb.common import ROOT


class PublishingWorkflow(unittest.TestCase):
    def test_read_only_and_pinned(self):
        raw = (ROOT / ".github/workflows/publish.yml").read_text()
        doc = yaml.safe_load(raw)
        self.assertEqual(doc["permissions"], {"contents": "read"})
        job = doc["jobs"]["publish"]
        self.assertIn("github.event_name == 'push'", job["if"])
        self.assertIn("github.event.repository.default_branch", job["if"])
        self.assertNotIn("pull_request_target", raw)
        self.assertNotIn("secrets:", raw)
        for pin in re.findall(r"uses: (\S+)", raw):
            self.assertRegex(pin, r"@[0-9a-f]{40}$")
        caller, engine = job["steps"][:2]
        self.assertEqual(caller["with"]["ref"], "${{ github.sha }}")
        self.assertEqual(caller["with"]["path"], "caller")
        self.assertEqual(engine["with"]["path"], "engine")
        self.assertEqual(engine["with"]["repository"], "sonomaserena/universal-document-bridge")
        self.assertRegex(engine["with"]["ref"], r"^[0-9a-f]{40}$")
        self.assertFalse(caller["with"]["persist-credentials"])
        self.assertFalse(engine["with"]["persist-credentials"])
        self.assertIn("steps.export.outputs.ready", job["steps"][-2]["if"])
        self.assertIn("steps.upload.outcome == 'failure'", job["steps"][-1]["if"])
