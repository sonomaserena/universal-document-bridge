import argparse
import subprocess
import tempfile
import time
from pathlib import Path

from .common import Failure, encode, require
from .convert import Converter
from .inventory import Snapshot
from .report import report
from .runtime import pandoc


def staging(snap, name):
    path = Path(name).absolute()
    require(path == path.resolve() and path.is_relative_to(Path(tempfile.gettempdir()).resolve())
            and not path.is_relative_to(snap.repo) and not path.exists(),
            "PATH_UNSAFE", "Use a new path outside the repo under the temporary directory")
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["validate-config", "build", "doctor", "check"])
    parser.add_argument("--repo", required=True)
    parser.add_argument("--config", default=".udb.yml")
    parser.add_argument("--out")
    args = parser.parse_args()
    snap = None
    try:
        snap = Snapshot(args.repo, args.config)
        conv = None
        if args.command == "doctor":
            pandoc(b"# Probe", "markdown", "json", time.monotonic()+60)
        if args.command in ("build", "check"):
            conv = Converter(snap)
            files = {dest: conv.render(path) for path, dest in snap.mapping.items()}
            snap.verify_sources()
            if args.command == "build":
                require(args.out, "CONFIG_INVALID", "Specify --out", "", 2)
                folder = staging(snap, args.out)
                folder.mkdir(mode=0o700)
                for name, content in files.items():
                    file = folder / name
                    file.parent.mkdir(parents=True, exist_ok=True)
                    file.write_bytes(content)
        print(encode(report(snap, conv)).decode(), end="")
        return 0
    except Failure as problem:
        error = problem
    except (OSError, subprocess.SubprocessError):
        error = Failure("TOOLCHAIN_UNAVAILABLE", "Review Git, Docker and staging", "", 6)
    except (ValueError, RecursionError):
        error = Failure("PATH_UNSAFE", "Review encoding and document depth")
    print(encode(report(snap, error=error)).decode(), end="")
    return error.exit_code
