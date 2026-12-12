import json
import os
import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch

from support import Repo

from udb.automation import receive, run, transfer_file
from udb.bundle import build, verify
from udb.common import MANIFEST, digest, encode
from udb.plan import Plan
from udb.sync import guard, publish, signed


class Sync(Repo):
    def test_A16_A18_event_policy(self):
        for event, ref in [
            ("pull_request", "refs/heads/main"),
            ("pull_request_target", "refs/heads/main"),
            ("workflow_dispatch", "refs/heads/other"),
            ("push", "refs/tags/main"),
        ]:
            self.assertFails("ACCESS_DENIED", guard, event, ref, "main", "sync", "direct", "direct")
        self.assertFails(
            "ACCESS_DENIED", guard, "push", "refs/heads/main", "main", "sync", "direct", "pull_request"
        )
        guard("pull_request", "refs/pull/4/merge", "main", "check", "artifact_only", "direct")
        self.assertFalse(signed({"author": {"login": "other"}, "commit": {}}, "forged"))

    def test_A15_A17_A18_A20_transaction_simulation(self):
        plan = Plan(self.snapshot(), repository="fixture/demo")
        payload = encode(build(plan))
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.dict("os.environ", RUNNER_TEMP=tmp, GITHUB_RUN_ID="10", GITHUB_RUN_ATTEMPT="1"),
        ):
            folder = Path(tmp) / "udb-incoming"
            folder.mkdir()
            file = folder / transfer_file().name
            file.write_bytes(payload)
            self.assertFails("PATH_UNSAFE", receive, "0" * 64)
            changes = verify(plan, receive(digest(payload)))
            file.rename(folder / "udb-9-1.json")
            self.assertFails("PATH_UNSAFE", receive, digest(payload))
        head = {"commit": {"sha": plan.snap.sha}}
        response = {"data": {"createCommitOnBranch": {"commit": {"oid": "new"}}}}
        args = ("fixture/demo", "main", "direct", plan)
        with patch("udb.sync.api", return_value=head) as api:
            self.assertEqual(publish(*args, {}), "clean")
            api.assert_called_once()
        with patch("udb.sync.api", return_value={"commit": {"sha": "advanced"}}) as api:
            self.assertFails("STALE_HEAD", publish, *args, changes)
            api.assert_called_once()
        with patch("udb.sync.api", side_effect=[head, response]) as api:
            self.assertEqual(publish(*args, changes), "changed")
            body = api.call_args.args[1]["variables"]["input"]
            self.assertEqual(body["expectedHeadOid"], plan.snap.sha)
            self.assertEqual(
                {c["path"] for c in body["fileChanges"]["additions"]},
                {MANIFEST, "docs/published/guide.md"},
            )
        with patch(
            "udb.sync.api", side_effect=[head, [], [], {}, head, response, head, {"number": 3}, {}]
        ) as api:
            publish("fixture/demo", "main", "pull_request", plan, changes)
            self.assertEqual(api.call_count, 9)
            branch = api.call_args_list[3].args[1]["ref"]
            self.assertTrue(branch.startswith("refs/heads/udb/sync-"))
        pr = {"state": "open", "head": {"sha": "generated"}}
        commit = {
            "author": {"login": "github-actions[bot]"},
            "parents": [{"sha": plan.snap.sha}],
            "commit": {"verification": {"verified": True}, "message": body["message"]["body"]},
        }
        with patch("udb.sync.api", side_effect=[head, [pr], commit]) as api:
            publish("fixture/demo", "main", "pull_request", plan, changes)
            self.assertEqual(api.call_count, 3)

    def test_A15_A16_A17_action_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            event = folder / "event.json"
            event.write_text(json.dumps({"repository": {"default_branch": "main"}}))
            sha = self.snapshot().sha
            environment = dict(
                GITHUB_EVENT_PATH=str(event),
                GITHUB_REPOSITORY="fixture/demo",
                GITHUB_WORKSPACE=str(self.repo),
                GITHUB_EVENT_NAME="push",
                GITHUB_REF="refs/heads/main",
                GITHUB_SHA=sha,
                UDB_MODE="sync",
                UDB_CONFIG=".udb.yml",
                UDB_STRATEGY="direct",
                UDB_PHASE="build",
                GITHUB_OUTPUT=str(folder / "output"),
                GITHUB_STEP_SUMMARY=str(folder / "summary"),
                RUNNER_TEMP=tmp,
                GITHUB_RUN_ID="12",
                GITHUB_RUN_ATTEMPT="1",
            )
            with patch.dict(os.environ, environment), patch("udb.sync.api", return_value=[]):
                self.assertFails("ACCESS_DENIED", run)
                os.environ["UDB_CONFIG_SHA256"] = digest((self.repo / ".udb.yml").read_bytes())
                run()
                values = dict(
                    line.split("=", 1) for line in (folder / "output").read_text().splitlines()
                )
                self.assertEqual(values["transfer"], transfer_file().name)
                incoming = folder / "udb-incoming"
                incoming.mkdir()
                shutil.copy(transfer_file(), incoming)
                os.environ.update(UDB_DIGEST=values["digest"], UDB_PHASE="apply")
                with patch("udb.automation.publish", return_value="changed") as publish:
                    run()
                    self.assertEqual(
                        set(publish.call_args.args[-1]), {MANIFEST, "docs/published/guide.md"}
                    )
                    os.environ["GITHUB_EVENT_NAME"] = "pull_request"
                    event.write_text(
                        json.dumps(
                            {
                                "repository": {"default_branch": "main"},
                                "pull_request": {"head": {"repo": {"full_name": "foreign/fork"}}},
                            }
                        )
                    )
                    self.assertFails("ACCESS_DENIED", run)
                    publish.assert_called_once()
