"""Acquire verified Ubuntu security packages and prepare a runner-local image.

The input base and patch bytes are centrally locked. No caller data, credentials,
network, or Docker socket enters a conversion. Never distribute the built image.
"""
import functools
import json
import re
import subprocess
import tempfile
import urllib.request
from pathlib import Path

from .common import ROOT, MIB, Failure, digest, require

DOCKER = ["docker", "--host=unix:///var/run/docker.sock"]
LOCK = ROOT / "dependency-lock/glibc-patch.json"
BASES = (ROOT / "dependency-lock/image", ROOT / "publishing-lock/pdf-image")
ARCHIVE = "https://archive.ubuntu.com/ubuntu/pool/main/g/glibc/"


def verified_package(name, checksum):
    require(re.fullmatch(r"libc(?:6|-bin)_2\.39-0ubuntu8\.13_amd64\.deb", name)
            and re.fullmatch(r"[a-f0-9]{64}", checksum),
            "TOOLCHAIN_UNAVAILABLE", "Review locked Ubuntu patch package", "", 6)
    try:
        with urllib.request.urlopen(ARCHIVE + name, timeout=30) as response:
            require(response.geturl().startswith("https://"),
                    "TOOLCHAIN_UNAVAILABLE", "Require HTTPS patch acquisition", "", 6)
            data = response.read(8 * MIB + 1)
    except (OSError, ValueError) as exc:
        raise Failure("TOOLCHAIN_UNAVAILABLE", "Acquire exact locked Ubuntu security package", "", 6) from exc
    require(len(data) <= 8 * MIB and digest(data) == checksum,
            "TOOLCHAIN_UNAVAILABLE", "Ubuntu patch checksum mismatch; stop without conversion", "", 6)
    return data


def command(*args, timeout=180):
    try:
        return subprocess.run(DOCKER + list(args), capture_output=True, check=True,
                              timeout=timeout).stdout.decode().strip()
    except (OSError, subprocess.SubprocessError, UnicodeError) as exc:
        raise Failure("TOOLCHAIN_UNAVAILABLE", "Prepare locked security-patched image", "", 6) from exc


def package_versions(image):
    raw = command("run", "--rm", "--pull=never", "--network", "none", "--read-only",
                  "--user", "65534:65534", "--cap-drop", "ALL",
                  "--security-opt", "no-new-privileges", "--entrypoint", "dpkg-query",
                  image, "-W", "-f", "${binary:Package}\t${Version}\n",
                  "libc6", "libc-bin", timeout=30)
    return dict(line.split("\t") for line in raw.splitlines())


@functools.cache
def prepare_image(base):
    require(base in {p.read_text().strip() for p in BASES}
            and re.fullmatch(r"pandoc/(?:core|latex)@sha256:[a-f0-9]{64}", base),
            "TOOLCHAIN_UNAVAILABLE", "Review immutable base image pin", "", 6)
    lock = json.loads(LOCK.read_bytes())
    version = lock["version"]
    packages = lock["packages"]
    require(version == "2.39-0ubuntu8.13"
            and set(packages) == {f"libc6_{version}_amd64.deb", f"libc-bin_{version}_amd64.deb"},
            "TOOLCHAIN_UNAVAILABLE", "Review exact glibc package lock", "", 6)
    # The build context contains only the verified upstream packages and our
    # fixed Dockerfile. Package installation is network-disabled. No fallback.
    command("pull", base, timeout=180)
    with tempfile.TemporaryDirectory(prefix="udb-glibc-") as tmp:
        folder = Path(tmp)
        for name, checksum in sorted(packages.items()):
            (folder / name).write_bytes(verified_package(name, checksum))
        recipe = (
            "FROM " + base + "\nUSER 0:0\nCOPY *.deb /udb-patch/\n"
            "RUN DEBIAN_FRONTEND=noninteractive dpkg -i /udb-patch/libc6_*.deb "
            "/udb-patch/libc-bin_*.deb && rm -rf /udb-patch\nUSER 65534:65534\n"
        )
        (folder / "Dockerfile").write_text(recipe)
        iid = folder / "iid"
        command("build", "--network=none", "--pull=false", "--iidfile", str(iid),
                str(folder), timeout=240)
        image = iid.read_text().strip()
    require(re.fullmatch(r"sha256:[a-f0-9]{64}", image),
            "TOOLCHAIN_UNAVAILABLE", "Require exact local patched image ID", "", 6)
    require(package_versions(image) == {"libc-bin": version, "libc6:amd64": version},
            "TOOLCHAIN_UNAVAILABLE", "Verify both fixed glibc packages inside built image", "", 6)
    return image
