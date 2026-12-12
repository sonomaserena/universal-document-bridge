import subprocess
import tempfile
import time
import uuid

from .common import MIB, ROOT, Failure, require
from .image_patch import prepare_image

IMAGE = (ROOT / "dependency-lock/image").read_text().strip()
DOCKER = ["docker", "--host=unix:///var/run/docker.sock"]
FLAGS = """run -i --rm --pull=never --read-only --network none --user 65534:65534
--cap-drop ALL --security-opt no-new-privileges --memory 512m --cpus 1 --pids-limit 64
--tmpfs /tmp:rw,noexec,nosuid,size=16m --ulimit data=536870912 --ulimit nproc=64
--ulimit cpu=55 --log-driver none""".split()


def pandoc(data, reader, writer, deadline):
    require(time.monotonic() < deadline, "RESOURCE_LIMIT", "Reduce conversion complexity", "", 7)
    image = prepare_image(IMAGE)
    name = "udb-" + uuid.uuid4().hex
    args = (
        DOCKER
        + FLAGS
        + [
            "--name",
            name,
            image,
            "--sandbox",
            "--fail-if-warnings",
            "--wrap=none",
            "--from",
            reader,
            "--to",
            writer,
        ]
    )
    # A regular input descriptor avoids pipe deadlock while both streams are drained.
    with (
        tempfile.TemporaryFile() as source,
        tempfile.TemporaryFile() as out,
        tempfile.TemporaryFile() as err,
    ):
        source.write(data)
        source.seek(0)
        with subprocess.Popen(args, stdin=source, stdout=out, stderr=err) as process:
            while process.poll() is None:
                if time.monotonic() > deadline or out.tell() > 32 * MIB or err.tell() > MIB:
                    process.kill()
                    subprocess.run(DOCKER + ["kill", name], capture_output=True, timeout=10)
                    raise Failure("RESOURCE_LIMIT", "Reduce conversion complexity", "", 7)
                time.sleep(0.02)
            require(
                out.tell() <= 32 * MIB and err.tell() <= MIB and process.returncode != 137,
                "RESOURCE_LIMIT",
                "Reduce converter input or output",
                "",
                7,
            )
            require(
                process.returncode not in (125, 126, 127),
                "TOOLCHAIN_UNAVAILABLE",
                "Check Docker and pinned image",
                "",
                6,
            )
            require(
                process.returncode == 0,
                "LOSS_MATERIAL",
                "Review Pandoc parser or writer diagnostics",
                "",
                4,
            )
            out.seek(0)
            return out.read()
