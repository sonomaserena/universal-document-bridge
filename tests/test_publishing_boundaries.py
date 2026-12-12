"""Focused qualification for opt-in publishing: no caller writes."""
import base64
import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from support import Repo
from udb.common import Failure, digest
from udb.inventory import Snapshot
from udb.publishing import inspect_output, prepare, publish_all, xml
from udb.publishing_automation import authorize, workflow_staging


class PublishingBoundaries(Repo):
    def configure(self):
        self.put(".udb.yml", self.config.replace("outputs:\n", "outputs:\n  docx: {enabled: true, destination: output/docx, storage: artifact}\n  html: {enabled: true, destination: output/html, storage: artifact}\n"))
        self.commit()

    def test_A22_partial_retry_retains_success_without_writes(self):
        self.configure()
        snap = Snapshot(self.repo, publishing=True)
        start = snap.sha
        def writer(snapshot, source, target):
            if target == "html":
                raise Failure("TOOLCHAIN_UNAVAILABLE", "Synthetic independent target failure")
            return b"candidate", {"target": target, "source": source, "status": "review_required"}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with patch("udb.publishing.export", side_effect=writer):
                first = publish_all(snap, root / "first")
            self.assertEqual(first["status"], "partial")
            self.assertTrue((root / "first/output/docx/guide.docx").is_file())
            self.assertFalse((root / "first/output/html/guide.html").exists())
            with patch("udb.publishing.export", side_effect=lambda s,p,t: (b"candidate", {"target": t, "source": p, "status": "review_required"})):
                second = publish_all(snap, root / "second")
            self.assertEqual(second["status"], "review_required")
            self.assertTrue((root / "second/output/html/guide.html").is_file())
            self.assertEqual((root / "first/output/docx/guide.docx").read_bytes(),
                             (root / "second/output/docx/guide.docx").read_bytes())
        self.assertEqual(self.git("rev-parse", "HEAD").decode().strip(), start)
        self.assertFalse(self.git("status", "--porcelain"))

    def test_A24_A26_reject_hostile_resources_and_active_content(self):
        self.configure()
        variants = [
            ("<script>alert(1)</script>\n", "PATH_UNSAFE"),
            ("![x](https://example.invalid/image.png)\n", "PATH_UNSAFE"),
            ("![x](missing.png)\n", "LINK_UNRESOLVED"),
            ("[x](javascript:alert%281%29)\n", "PATH_UNSAFE"),
            ("$\\input{secret}$\n", "PATH_UNSAFE"),
            ("---\nheader-includes: unsafe\n---\n# Test\n", "LOSS_MATERIAL"),
        ]
        for text, code in variants:
            with self.subTest(code=code, text=text):
                self.put("docs/source/guide.md", text)
                self.commit()
                snap = Snapshot(self.repo, publishing=True)
                with tempfile.TemporaryDirectory() as tmp:
                    with self.assertRaises(Failure) as error:
                        prepare(snap, "docs/source/guide.md", Path(tmp))
                    self.assertEqual(error.exception.code, code)
                self.assertFalse(self.git("status", "--porcelain"))

    def test_A16_trusted_event_and_config_pin(self):
        data = b"config"
        for event, ref, actual, pin, code in [
            ("pull_request", "refs/heads/main", "same", digest(data), "ACCESS_DENIED"),
            ("push", "refs/heads/other", "same", digest(data), "ACCESS_DENIED"),
            ("push", "refs/heads/main", "different", digest(data), "STALE_HEAD"),
            ("push", "refs/heads/main", "same", "", "ACCESS_DENIED"),
            ("push", "refs/heads/main", "same", digest(b"other"), "ACCESS_DENIED"),
        ]:
            with self.assertRaises(Failure) as error:
                authorize(event, ref, "main", actual, "same", data, pin)
            self.assertEqual(error.exception.code, code)
        authorize("workflow_dispatch", "refs/heads/main", "main", "same", "same", data, digest(data))

    def test_workflow_staging_outside_checkout(self):
        snap = Snapshot(self.repo, publishing=True)
        with tempfile.TemporaryDirectory() as tmp:
            folder = workflow_staging(snap, tmp)
            self.assertEqual(folder.name, "udb-publish-artifacts")
            folder.mkdir()
            with self.assertRaises(Failure):
                workflow_staging(snap, tmp)
        with self.assertRaises(Failure):
            workflow_staging(snap, str(self.repo))

    def test_A25_xml_doctype_boundary(self):
        self.assertEqual(xml(b"<!DOCTYPE html><html/>").tag, "html")
        for body in [b'<!DOCTYPE html SYSTEM "file:///secret"><html/>',
                     b'<!DOCTYPE html [<!ENTITY x "hidden">]><html>&x;</html>']:
            with self.assertRaises(Failure) as error:
                xml(body)
            self.assertEqual(error.exception.code, "PATH_UNSAFE")

    def test_A24_writer_boundary_checks_generated_links_and_media(self):
        ast = {"blocks": []}
        for data in (b'<a href="javascript:void(0)">citation</a>',
                     b'<base href="https://example.invalid/">',
                     b'<img src="data:image/svg+xml;base64,AAAA">',
                     b'<meta http-equiv="refresh" content="0">'):
            self.assertFails("PATH_UNSAFE", inspect_output, data, "html", ast, {})
        self.assertFails("LINK_UNRESOLVED", inspect_output, b'<i id="a"></i><i id="a"></i>', "html", ast, {})
        ast["blocks"] = [{"t": "Image"}]
        data = b'<img alt="test" src="data:image/png;base64,' + base64.b64encode(b"fixture") + b'">'
        self.assertFails("LOSS_MATERIAL", inspect_output, data, "html", ast, {"a.png": digest(b"other")})
        inspect_output(data, "html", ast, {"a.png": digest(b"fixture")})
