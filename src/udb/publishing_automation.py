"""Read-only optional publishing entry point for a reviewed caller workflow."""
import json
import os
import subprocess
from pathlib import Path

from .common import Failure, digest, encode, require
from .inventory import Snapshot
from .publishing import TARGETS, publish_all


def authorize(event_name, ref, default, actual, expected, config_bytes, config_pin):
    require(event_name in {"push", "workflow_dispatch"} and ref == "refs/heads/" + default,
            "ACCESS_DENIED", "Publishing requires a trusted default-branch push or dispatch")
    require(actual == expected, "STALE_HEAD", "Checkout must match event revision", "", 5)
    require(config_pin and digest(config_bytes) == config_pin,
            "ACCESS_DENIED", "Review and pin exact publishing configuration")


def workflow_staging(snap, runner_temp):
    # RUNNER_TEMP is a trusted runner-provided path, often outside system /tmp.
    root = Path(runner_temp).resolve(strict=True)
    folder = root / "udb-publish-artifacts"
    require(root.is_dir() and not root.is_relative_to(snap.repo)
            and not folder.is_relative_to(snap.repo) and not folder.exists()
            and not folder.is_symlink(), "PATH_UNSAFE", "Use a fresh runner-owned staging directory")
    return folder


def run(env):
    event = json.loads(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
    default = event["repository"]["default_branch"]
    # Reject untrusted events before reading the caller snapshot.
    require(env["GITHUB_EVENT_NAME"] in {"push", "workflow_dispatch"}
            and env["GITHUB_REF"] == "refs/heads/" + default,
            "ACCESS_DENIED", "Publishing requires a trusted default-branch push or dispatch")
    snap = Snapshot(env["UDB_REPO"], env["UDB_CONFIG"], publishing=True)
    authorize(env["GITHUB_EVENT_NAME"], env["GITHUB_REF"], default, snap.sha,
              env["GITHUB_SHA"], snap.read(snap.name), env["UDB_CONFIG_SHA256"])
    enabled = [t for t in TARGETS if snap.cfg["outputs"].get(t, {}).get("enabled")]
    require(enabled, "CONFIG_INVALID", "Enable at least one optional artifact target", "", 2)
    folder = workflow_staging(snap, env["RUNNER_TEMP"])
    # This job neither needs nor passes credentials to the document toolchain.
    for key in ("GH_TOKEN", "GITHUB_TOKEN"):
        os.environ.pop(key, None)
    summary = publish_all(snap, folder, enabled)
    with open(env["GITHUB_OUTPUT"], "a") as stream:
        print("ready=true", file=stream)
        print("retention=" + str(snap.cfg["policies"]["artifact_retention_days"]), file=stream)
    with open(env["GITHUB_STEP_SUMMARY"], "a") as stream:
        print("### UDB optional publishing: " + summary["status"], file=stream)
        print("Source revision: " + snap.sha, file=stream)
        print("See report.json in the caller-local artifact. Candidates require review.", file=stream)
        if summary["status"] == "partial":
            print("Some targets failed; successful candidates are retained. Fix and dispatch current main. No Git writes occur in this job.", file=stream)
    return 4 if summary["status"] == "partial" else 0


def main():
    try:
        return run(os.environ)
    except Failure as issue:
        print(encode({"status": "blocked", "code": issue.code, "detail": issue.detail}).decode(), end="")
        return issue.exit_code
    except (OSError, ValueError, KeyError, TypeError, RecursionError, subprocess.SubprocessError):
        print('{"status":"blocked","code":"PUBLISHING_UNAVAILABLE","detail":"Review caller configuration and runtime"}')
        return 6
