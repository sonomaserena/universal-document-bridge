"""Hosted rehearsal of the real publishing entry point, using a synthetic caller.

No remote repository, GitHub token, actual upload, or live branch protection is
involved. H-001 and H-002 still require separately observed live caller evidence.
"""
import json
import tempfile
from pathlib import Path

from support import Repo
from udb.common import digest
from udb.publishing_automation import run


class PublishingEntryPoint(Repo):
    def test_actual_partial_export_and_retry(self):
        config = self.config.replace("outputs:\n",
            "outputs:\n  html: {enabled: true, destination: exports/html, storage: artifact}\n")
        self.put(".udb.yml", config)
        self.put("docs/source/guide.md", "# Pilot guide\n\nUDB-PILOT-POSITIVE-001.\n")
        self.put("docs/source/missing.md", "# Repair fixture\n\n![Missing](absent.png)\n")
        self.commit()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            event = root / "event.json"
            event.write_text(json.dumps({"repository": {"default_branch": "main"}}))
            def invoke(label):
                runner = root / label
                runner.mkdir()
                head = self.git("rev-parse", "HEAD").decode().strip()
                outputs = runner / "outputs.txt"
                summary = runner / "summary.md"
                env = dict(GITHUB_EVENT_PATH=str(event), GITHUB_EVENT_NAME="push",
                           GITHUB_REF="refs/heads/main", GITHUB_SHA=head,
                           UDB_REPO=str(self.repo), UDB_CONFIG=".udb.yml",
                           UDB_CONFIG_SHA256=digest(config.encode()),
                           RUNNER_TEMP=str(runner), GITHUB_OUTPUT=str(outputs),
                           GITHUB_STEP_SUMMARY=str(summary))
                result = run(env)
                folder = runner / "udb-publish-artifacts"
                report = json.loads((folder / "report.json").read_text())
                self.assertEqual(report["source_sha"], head)
                self.assertEqual(self.git("rev-parse", "HEAD").decode().strip(), head)
                self.assertFalse(self.git("status", "--porcelain"))
                self.assertIn("ready=true", outputs.read_text())
                return result, folder, report, summary.read_text()
            before = self.git("rev-parse", "HEAD")
            status, folder, report, summary = invoke("first")
            self.assertEqual(status, 4)
            self.assertEqual(report["status"], "partial")
            self.assertIn("Some targets failed", summary)
            self.assertTrue((folder / "exports/html/guide.html").is_file())
            self.assertFalse((folder / "exports/html/missing.html").exists())
            blocked = [e for e in report["entries"] if e["status"] == "blocked"]
            self.assertEqual(len(blocked), 1)
            self.assertEqual(blocked[0]["code"], "LINK_UNRESOLVED")
            self.assertEqual(self.git("rev-parse", "HEAD"), before)
            original = (folder / "exports/html/guide.html").read_bytes()
            # Recovery uses a new committed source revision and staging directory.
            self.put("docs/source/missing.md", "# Repair fixture\n\nUDB-PILOT-RECOVERED-001.\n")
            self.commit()
            recovered = self.git("rev-parse", "HEAD")
            status, folder, report, _ = invoke("second")
            self.assertEqual(status, 0)
            self.assertEqual(report["status"], "review_required")
            self.assertIn(b"UDB-PILOT-RECOVERED-001.", (folder / "exports/html/missing.html").read_bytes())
            self.assertEqual(original, (folder / "exports/html/guide.html").read_bytes())
            status, folder, report, _ = invoke("repeat")
            self.assertEqual(status, 0)
            self.assertEqual(original, (folder / "exports/html/guide.html").read_bytes())
            self.assertEqual(self.git("rev-parse", "HEAD"), recovered)
