"""Test the archive in an isolated source copy."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class Distribution(unittest.TestCase):
    def test_source_distribution(self):
        names = (ROOT / "RELEASE_FILES").read_text().splitlines()
        with TemporaryDirectory() as directory:
            work = Path(directory)
            for name in names:
                (work / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, work / name)
            (work / ".env").write_text("excluded")
            command = [sys.executable, "tools/package.py"]
            subprocess.run(command, cwd=work, check=True, capture_output=True)
            archive = next((work / "dist").glob("*.zip"))
            expected = archive.read_bytes()
            with ZipFile(archive) as bundle:
                self.assertEqual(bundle.namelist(), ["ares/" + name for name in names])
                self.assertIsNone(bundle.testzip())
            subprocess.run(command, cwd=work, check=True, capture_output=True)
            self.assertEqual(archive.read_bytes(), expected)
            (work / "README.md").unlink()
            (work / "README.md").symlink_to(".env")
            result = subprocess.run(command, cwd=work, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"unsafe release path", result.stderr)

    def test_local_links(self):
        names = set((ROOT / "RELEASE_FILES").read_text().splitlines())
        for name in names:
            if not name.endswith(".md"):
                continue
            source = ROOT / name
            for url in re.findall(r"\]\(([^)]+)\)", source.read_text()):
                if url.startswith(("https://", "#")):
                    continue
                target = (source.parent / url.split("#")[0]).resolve()
                self.assertIn(str(target.relative_to(ROOT)), names, (source, url))
