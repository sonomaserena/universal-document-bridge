import io
import json
import unittest
from unittest.mock import patch

from udb.common import Failure, digest
from udb.image_patch import LOCK, package_versions, prepare_image, verified_package
from udb.runtime import IMAGE


class Response(io.BytesIO):
    def geturl(self):
        return "https://archive.ubuntu.com/ubuntu/"


class SecurityPatch(unittest.TestCase):
    def test_exact_core_packages(self):
        image = prepare_image(IMAGE)
        version = json.loads(LOCK.read_bytes())["version"]
        self.assertEqual(package_versions(image),
                         {"libc-bin": version, "libc6:amd64": version})
        self.assertRegex(image, r"^sha256:[a-f0-9]{64}$")

    def test_checksum_mismatch_blocks(self):
        name, checksum = next(iter(json.loads(LOCK.read_bytes())["packages"].items()))
        with patch("udb.image_patch.urllib.request.urlopen", return_value=Response(b"wrong")):
            with self.assertRaises(Failure) as ctx:
                verified_package(name, checksum)
        self.assertEqual(ctx.exception.code, "TOOLCHAIN_UNAVAILABLE")

    def test_nonlocked_base_rejected(self):
        with self.assertRaises(Failure) as ctx:
            prepare_image("pandoc/core:latest")
        self.assertEqual(ctx.exception.code, "TOOLCHAIN_UNAVAILABLE")
