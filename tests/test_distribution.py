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

    def test_single_version(self):
        def find(name, pattern):
            found = re.findall(pattern, (ROOT / name).read_text(encoding="utf-8"), re.M)
            self.assertEqual(len(found), 1, (name, pattern))
            return found[0]
        versions = {
            "checker": find("template/tools/ares.py", r"PASS ARES baseline (\d+\.\d+\.\d+) \|"),
            "start": find("template/ares/START.md", r"^# ARES (\d+\.\d+\.\d+) "),
            "rules": find("template/ares/RULES.md", r"^# ARES (\d+\.\d+\.\d+) "),
            "project": find("template/ares/PROJECT.md", r"^- ARES (\d+\.\d+\.\d+) "),
            "archive": find("tools/package.py", r"ares-(\d+\.\d+\.\d+)-preview\.zip"),
            "readme": find("README.md", r"^\*\*(\d+\.\d+\.\d+) preview "),
            "changes": re.findall(r"^## (\d+\.\d+\.\d+) preview", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M)[0],
        }
        self.assertEqual(len(set(versions.values())), 1, versions)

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
