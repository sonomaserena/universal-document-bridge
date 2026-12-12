"""Trusted maintainer-only image qualification; never executes caller data."""
import json
import subprocess
from pathlib import Path

FIX = "2.39-0ubuntu8.13"
TAGS = ("3.14-ubuntu", "3-ubuntu", "latest-ubuntu")
ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__import__("os").environ["RUNNER_TEMP"]) / "udb-glibc-probe"
OUT.mkdir(exist_ok=False)


def run(*args, timeout=180, check=True, input=None):
    return subprocess.run(args, input=input, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, timeout=timeout, check=check)


def inspect(ref):
    version = run("docker", "run", "--rm", "--network", "none", "--read-only",
                  "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                  "--user", "65534:65534", "--entrypoint", "dpkg-query", ref,
                  "-W", "-f", "${binary:Package}\t${Version}\n",
                  "libc6", "libc-bin").stdout
    packages = dict(line.split("\t") for line in version.strip().splitlines())
    fixed = len(packages) == 2 and all(
        run("dpkg", "--compare-versions", v, "ge", FIX, check=False).returncode == 0
        for v in packages.values())
    pandoc = run("docker", "run", "--rm", "--network", "none", "--read-only",
                 "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                 "--user", "65534:65534", "--entrypoint", "pandoc", ref,
                 "--version").stdout.splitlines()[0]
    return {"packages": packages, "fixed": fixed, "pandoc": pandoc}


def amd64_digest(tag):
    raw = json.loads(run("docker", "buildx", "imagetools", "inspect", "--raw", tag).stdout)
    matches = [m["digest"] for m in raw.get("manifests", [])
               if m.get("platform", {}).get("os") == "linux"
               and m.get("platform", {}).get("architecture") == "amd64"]
    if len(matches) != 1:
        raise RuntimeError("No unique Linux amd64 image manifest")
    return tag.split(":")[0] + "@" + matches[0]


results = {}
for kind, lock in (("core", "dependency-lock/image"), ("latex", "publishing-lock/pdf-image")):
    baseline = (ROOT / lock).read_text().strip()
    checked = {}
    seen = set()
    for tag in TAGS:
        name = f"pandoc/{kind}:{tag}"
        try:
            ref = amd64_digest(name)
            if ref in seen:
                checked[tag] = {"ref": ref, "duplicate": True}
                continue
            seen.add(ref)
            run("docker", "pull", ref, timeout=240)
            checked[tag] = {"ref": ref, **inspect(ref)}
        except (subprocess.SubprocessError, ValueError, RuntimeError) as exc:
            checked[tag] = {"error": str(exc)[:400]}
        print(kind, tag, json.dumps(checked[tag]), flush=True)
    fixed = [v for v in checked.values() if v.get("fixed") and v.get("pandoc") == "pandoc 3.14"]
    results[kind] = {"baseline": baseline, "upstream": checked, "same_version_fixed": fixed}
    (OUT / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    if fixed:
        continue
    # A local, disposable proof only. APT verifies signed Ubuntu repository metadata.
    # Never publish or distribute this image; never use it as a production pin.
    local = f"udb-glibc-proof:{kind}"
    dockerfile = f"""FROM {baseline}
USER root
RUN set -eux; apt-get update; \
    apt-get install -y --no-install-recommends libc6={FIX} libc-bin={FIX}; \
    dpkg-query -W libc6 libc-bin; \
    apt-get clean; rm -rf /var/lib/apt/lists/*
"""
    # No caller context, code, or credentials are supplied to the build.
    proc = run("docker", "build", "--pull", "--no-cache", "-t", local, "-", input=dockerfile,
               timeout=480, check=False)
    (OUT / f"{kind}-build.log").write_text(proc.stdout)
    if proc.returncode:
        results[kind]["local_proof"] = {"status": "failed", "exit": proc.returncode}
    else:
        observed = inspect(local)
        observed["status"] = "package_check_passed" if observed["fixed"] else "package_check_failed"
        results[kind]["local_proof"] = observed
    print(kind, "local proof", json.dumps(results[kind]["local_proof"]), flush=True)
    (OUT / "results.json").write_text(json.dumps(results, indent=2) + "\n")
