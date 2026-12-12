import argparse
import subprocess
import tempfile
import time
from pathlib import Path

from .bundle import build, load_bundle, publish, read_json, verify
from .common import MIB, Failure, digest, encode, require
from .inventory import Snapshot
from .plan import Plan
from .report import report
from .runtime import IMAGE, pandoc, prepare_image


def staging(snap, name):
    path = Path(name).absolute()
    require(
        path == path.resolve()
        and path.is_relative_to(Path(tempfile.gettempdir()).resolve())
        and not path.is_relative_to(snap.repo)
        and not path.exists(),
        "PATH_UNSAFE",
        "Use a new path outside the repo under the temporary directory",
    )
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "command", choices=["validate-config", "build", "doctor", "check", "plan", "verify", "reconcile", "publish"]
    )
    parser.add_argument("--repo", required=True)
    parser.add_argument("--config", default=".udb.yml")
    parser.add_argument("--out")
    parser.add_argument("--target", action="append", choices=["docx", "html", "epub", "pdf"])
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--bundle", type=Path)
    parser.add_argument("--trusted-manifest")
    parser.add_argument("--bundle-digest")
    parser.add_argument("--repository", default="local")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--require-clean", action="store_true")
    args = parser.parse_args()
    snap = None
    try:
        snap = Snapshot(args.repo, args.config, publishing=args.command == "publish")
        if args.command == "publish":
            from .publishing import publish_all
            require(args.out, "CONFIG_INVALID", "Specify --out", "", 2)
            folder = staging(snap, args.out)
            result = publish_all(snap, folder, args.target)
            print(encode(result).decode(), end="")
            return 4 if result["status"] == "partial" else 0
        result = report(snap)
        if args.command == "doctor":
            prepare_image(IMAGE)
            pandoc(b"# Probe", "markdown", "json", time.monotonic() + 60)
            result["checks"].append("isolated Pandoc")
        elif args.command != "validate-config":
            plan = Plan(snap, args.trusted_manifest, args.repository)
            if args.command == "plan":
                require(args.out, "CONFIG_INVALID", "Specify --out", "", 2)
                publish(staging(snap, args.out), encode(plan.data))
                result = plan.data
            else:
                if args.command in ("verify", "reconcile"):
                    require(
                        args.command != "reconcile" or args.dry_run, "ACCESS_DENIED", "Use --dry-run"
                    )
                    require(
                        args.bundle and args.bundle_digest,
                        "CONFIG_INVALID",
                        "Specify --bundle and independent --bundle-digest",
                        "",
                        2,
                    )
                    bundle = load_bundle(args.bundle, args.bundle_digest)
                else:
                    if args.plan:
                        require(
                            read_json(args.plan, 16 * MIB) == plan.data,
                            "STALE_HEAD",
                            "Regenerate plan",
                            "",
                            5,
                        )
                    bundle = build(plan)
                changes = verify(plan, bundle)
                raw = encode(bundle)
                if args.command == "build":
                    require(args.out, "CONFIG_INVALID", "Specify --out", "", 2)
                    folder = staging(snap, args.out)
                    with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
                        publish(Path(tmp) / "bundle.json", raw)
                        Path(tmp).rename(folder)
                result = dict(
                    bundle["report"],
                    bundle_digest=digest(raw),
                    plan_digest=digest(encode(plan.data)),
                    changes=sorted(changes),
                )
                if changes and args.require_clean:
                    raise Failure("STALE_HEAD", "Reconcile managed files", "", 5)
        print(encode(result).decode(), end="")
        return 0
    except Failure as problem:
        error = problem
    except (OSError, subprocess.SubprocessError):
        error = Failure("TOOLCHAIN_UNAVAILABLE", "Review Git, Docker and staging", "", 6)
    except (ValueError, RecursionError):
        error = Failure("PATH_UNSAFE", "Review encoding and document depth")
    print(encode(report(snap, error=error)).decode(), end="")
    return error.exit_code
