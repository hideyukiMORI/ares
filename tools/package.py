"""Build a source-only ZIP with stable ordering, permissions and timestamps."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]


def package():
    manifest = ROOT / "RELEASE_FILES"
    if manifest.resolve() != manifest:
        raise ValueError("linked manifest")
    paths = manifest.read_text(encoding="utf-8").splitlines()
    if not paths or paths != sorted(set(paths)) or "RELEASE_FILES" not in paths:
        raise ValueError("expected a sorted, unique release manifest including itself")
    files = {}
    for name in paths:
        path = ROOT / name
        if (not path.is_relative_to(ROOT) or path.resolve() != path
                or path.relative_to(ROOT).as_posix() != name or "\\" in name
                or not path.is_file() or any(part in {".git", "dist", "target", "__pycache__"}
                                            or part.startswith(".env") for part in Path(name).parts)):
            raise ValueError(f"unsafe release path: {name}")
        files[name] = path.read_bytes()
    dist = ROOT / "dist"
    if dist.is_symlink():
        raise ValueError("linked dist")
    dist.mkdir(exist_ok=True)
    archive = dist / "ares-0.1.5-preview.zip"
    checksum = archive.with_suffix(".zip.sha256")
    if archive.is_symlink() or checksum.is_symlink():
        raise ValueError("linked output")
    with ZipFile(archive, "w") as bundle:
        for name, data in files.items():
            entry = ZipInfo("ares/" + name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            bundle.writestr(entry, data)
    digest = sha256(archive.read_bytes()).hexdigest()
    checksum.write_text(f"{digest}  {archive.name}\n", encoding="ascii")
    print(f"{len(files)} files, {archive.name}, SHA256 {digest}")


if __name__ == "__main__":
    package()
