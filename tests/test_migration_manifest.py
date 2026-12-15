from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "migration_manifest.py"


class MigrationManifestTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def scan(self, *args: str, success: bool = True) -> bytes:
        result = subprocess.run(
            [sys.executable, "-IB", str(SCRIPT), str(self.root), *args],
            capture_output=True,
            timeout=10,
            check=False,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")
            self.assertIn("清单生成失败", result.stderr.decode())
        return result.stdout

    def test_deterministic_relative_paths_and_content(self) -> None:
        folder = self.root / "子 目录"
        folder.mkdir()
        sample = folder / "记录.txt"
        sample.write_bytes(b"one")
        (self.root / ".hidden").touch()
        expected = (
            f"{hashlib.sha256(b'').hexdigest()}\t0\t./.hidden\n"
            f"{hashlib.sha256(b'one').hexdigest()}\t3\t./子 目录/记录.txt\n"
        ).encode()
        self.assertEqual(self.scan(), expected)
        stamp = sample.stat().st_mtime_ns
        sample.write_bytes(b"two")
        os.utime(sample, ns=(stamp, stamp))
        self.assertNotEqual(self.scan(), expected)

    def test_only_selects_requested_files_and_detects_extras_on_full_scan(self) -> None:
        (self.root / "inventory.md").touch()
        before = self.scan()
        (self.root / "progress.md").touch()
        self.assertNotEqual(self.scan(), before)
        self.assertEqual(self.scan("--only", "inventory.md"), before)
        for name in ("../inventory.md", "/inventory.md", "missing", ".", ".."):
            with self.subTest(name=name):
                self.scan("--only", name, success=False)

    def test_refuses_empty_tree_unsafe_names_links_and_special_files(self) -> None:
        self.scan(success=False)
        (self.root / "first").touch()
        for name in ("z\tfile", "z\nfile", "#comment", ";comment"):
            with self.subTest(name=name):
                path = self.root / name
                path.touch()
                self.scan(success=False)
                path.unlink()
        link = self.root / "zlink"
        link.symlink_to(self.root)
        self.scan(success=False)
        link.unlink()
        os.mkfifo(self.root / "zpipe")
        self.scan(success=False)
