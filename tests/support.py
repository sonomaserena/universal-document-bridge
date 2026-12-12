import subprocess
import tempfile
import unittest
from pathlib import Path

from udb.common import ROOT, Failure
from udb.inventory import Snapshot


class Repo(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name)
        self.git("init", "-q", "-b", "main")
        self.config = (ROOT / "examples/.udb.yml").read_text()
        self.put(".udb.yml", self.config)
        self.put("README.md", "Unrelated")
        self.put("docs/source/drafts/ignore.md", "Draft")
        self.put("docs/source/guide.md", "# Guide\n")
        self.commit()

    def git(self, *args):
        return subprocess.check_output(
            [
                "git",
                "-C",
                self.repo,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=test@example.invalid",
                *args,
            ]
        )

    def put(self, path, content):
        file = self.repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(content if isinstance(content, bytes) else content.encode())
        return file

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")

    def snapshot(self):
        return Snapshot(self.repo)

    def assertFails(self, code, fn, *args):
        with self.assertRaises(Failure) as raised:
            fn(*args)
        self.assertEqual(raised.exception.code, code, raised.exception.detail)
        self.assertFalse(self.git("status", "--porcelain"))
        return raised.exception
