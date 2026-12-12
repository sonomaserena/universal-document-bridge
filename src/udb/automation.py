"""Entry point for the immutable action. Only the trusted job may call publish."""

import base64
import html
import json
import os
import subprocess
from pathlib import Path

from .bundle import build, read_json, verify
from .common import MIB, Failure, digest, encode, require
from .inventory import Snapshot
from .plan import Plan
from .report import report
from .runtime import DOCKER, IMAGE
from .sync import guard, publish, trusted_manifest


def transfer_file():
    env = os.environ
    return Path(env["RUNNER_TEMP"]) / f"udb-{env['GITHUB_RUN_ID']}-{env['GITHUB_RUN_ATTEMPT']}.json"


def receive(checksum):
    folder = Path(os.environ["RUNNER_TEMP"]) / "udb-incoming"
    files = list(folder.iterdir())
    require(
        len(files) == 1 and files[0].name in (transfer_file().name, transfer_file().name + ".zip"),
        "PATH_UNSAFE",
        "Review same-run bundle identity",
    )
    require(len(checksum) == 64, "PATH_UNSAFE", "Missing trusted digest")
    return read_json(files[0], 160 * MIB, checksum)


def emit(**outputs):
    with open(os.environ["GITHUB_OUTPUT"], "a") as stream:
        for key, value in outputs.items():
            require("\n" not in value and "\r" not in value, "PATH_UNSAFE", "Review output encoding")
            print(key + "=" + value, file=stream)


def run():
    env = os.environ
    event = json.loads(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
    repo = env["GITHUB_REPOSITORY"]
    default = event["repository"]["default_branch"]
    mode, strategy = env["UDB_MODE"], env["UDB_STRATEGY"]
    apply = env["UDB_PHASE"] == "apply"
    require(env["UDB_PHASE"] in ("apply", "build"), "ACCESS_DENIED", "Invalid action phase")
    require(
        env["GITHUB_EVENT_NAME"] != "pull_request"
        or event["pull_request"]["head"]["repo"]["full_name"] == repo,
        "ACCESS_DENIED",
        "Fork validation requires isolated review",
    )
    snap = Snapshot(env["GITHUB_WORKSPACE"], env["UDB_CONFIG"])
    guard(
        env["GITHUB_EVENT_NAME"],
        env["GITHUB_REF"],
        default,
        mode,
        strategy,
        snap.cfg["policies"]["synchronization"],
    )
    require(snap.sha == env["GITHUB_SHA"], "STALE_HEAD", "Check event revision", "", 5)
    expected = env.get("UDB_CONFIG_SHA256", "")
    if expected or (mode == "sync" and strategy != "artifact_only"):
        require(expected == digest(snap.read(snap.name)), "ACCESS_DENIED",
                "Review the configuration and update its workflow SHA-256 pin")
    trust = trusted_manifest(snap, repo)
    plan = Plan(snap, trust, repo)
    if apply:
        require(
            mode == "sync" and strategy != "artifact_only" and not plan.artifact,
            "ACCESS_DENIED",
            "Check workflow permission boundary",
        )
        bundle = receive(env["UDB_DIGEST"])
        changes = verify(plan, bundle)
        result = publish(repo, default, strategy, plan, changes)
        emit(result=result)
        return
    # The read credential is needed only for the history lookup.
    env.pop("GH_TOKEN", None)
    require(
        mode == "check" or (strategy == "artifact_only") == plan.artifact,
        "CONFIG_INVALID",
        "Align GFM storage and strategy",
        "",
        2,
    )
    if any(op["action"] in ("create", "replace", "artifact") for op in plan.ops):
        subprocess.run(DOCKER + ["pull", IMAGE], check=True, capture_output=True, timeout=100)
    bundle = build(plan)
    raw = encode(bundle)
    summary = bundle["report"]
    result = summary["status"]
    transfer = ""
    if mode == "sync" and strategy != "artifact_only" and verify(plan, bundle):
        with transfer_file().open("xb") as stream:
            stream.write(raw)
        transfer = transfer_file().name
    elif mode == "sync" and plan.artifact:
        folder = Path(env["RUNNER_TEMP"]) / "udb-export"
        folder.mkdir(mode=0o700)
        for item in bundle["files"]:
            path = folder / item["path"]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(base64.b64decode(item["data"]))
        (folder / "inventory.json").write_bytes(
            encode({item["path"]: item["digest"] for item in bundle["files"]})
        )
    emit(
        result=result,
        source_sha=snap.sha,
        plan_digest=digest(encode(plan.data)),
        transfer=transfer,
        digest=digest(raw),
        retention=str(snap.cfg["policies"]["artifact_retention_days"]),
    )
    with open(env["GITHUB_STEP_SUMMARY"], "a") as stream:
        print(
            f"### UDB {result}\n\n{len(snap.mapping)} files, {summary['counts']['converted']} converted.",
            file=stream,
        )
        for diagnostic in summary["diagnostics"][:30]:
            print(
                "- "
                + diagnostic["code"]
                + " · "
                + "<code>"
                + html.escape(diagnostic["path"])
                + "</code> "
                + html.escape(diagnostic["detail"]),
                file=stream,
            )


def main():
    try:
        run()
        return 0
    except Failure as issue:
        error = issue
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        RecursionError,
        subprocess.SubprocessError,
    ):
        error = Failure("TOOLCHAIN_UNAVAILABLE", "Review runtime and integration", "", 6)
    summary = report(error=error)
    emit(result=summary["status"])
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as stream:
        print(
            "### UDB "
            + summary["status"]
            + "\n\n"
            + error.code
            + " <code>"
            + html.escape(error.path)
            + "</code> "
            + html.escape(error.detail)
            + ". Last outputs may be stale. Review diagnostics and rerun current HEAD.",
            file=stream,
        )
    print(encode(summary).decode())
    return error.exit_code
