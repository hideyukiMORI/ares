"""Generate a new ARES project from an explicit list of source files."""
import argparse
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import shutil

BASE = Path(__file__).resolve().parent
FILES = (
    "AGENTS.md", "CLAUDE.md", ".github/workflows/ares.yml",
    "ares/START.md", "ares/PROJECT.md", "ares/RULES.md",
    "ares/TASK.md", "ares/DECISION.md", "tools/ares.py", "tools/cfg_guard.py",
    "backend/rust-toolchain.toml", "backend/Cargo.toml", "backend/crates/app/Cargo.toml",
    "backend/crates/app/src/lib.rs",
)


def environment():
    if sys.version_info < (3, 10):
        raise ValueError("Python 3.10+ required")
    if sys.version_info < (3, 11):
        try:
            import tomli
        except ImportError as error:
            raise ValueError("Python 3.10 requires tomli: python3 -m pip install tomli==2.2.1") from error
    for tool in ("git", "cargo", "rustc", "cargo-clippy", "rustfmt"):
        if not shutil.which(tool):
            raise ValueError(f"missing executable: {tool}")
    version = subprocess.check_output(["rustc", "--version"], text=True).split()[1]
    if not re.fullmatch(r"1\.\d+\.\d+", version) or int(version.split(".")[1]) < 98:
        raise ValueError(f"expected stable Rust 1.98 or newer, got {version}")
    return version


def generate(name: str, profile: str) -> None:
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", name):
        raise ValueError("use a lower-case project name such as my-project")
    root = Path.cwd() / name
    if root.exists() or root.is_symlink():
        raise ValueError(f"existing path: {root}")
    if root.is_relative_to(BASE):
        raise ValueError("run outside the ARES source directory")
    version = environment()
    files = {}
    for relative in FILES:
        source = BASE / "template" / relative
        if source.resolve(strict=True) != source:
            raise ValueError(f"unexpected link: {relative}")
        contents = source.read_text(encoding="utf-8")
        if relative == "ares/PROJECT.md":
            contents = contents.replace("@PROJECT@", name).replace("@PROFILE@", profile)
        if relative == "backend/rust-toolchain.toml":
            contents = contents.replace("@RUST@", version)
        files[relative] = contents
    files["ares/LICENSE"] = (BASE / "LICENSE").read_text(encoding="utf-8")
    files["README.md"] = (
        f"# {name}\n\nRead [AGENTS.md](AGENTS.md), then run `python3 tools/ares.py`.\n\n"
        "ARES template files carry the [MIT notice](ares/LICENSE).\n"
    )
    files[".gitignore"] = "/backend/target/\n.env\n.env.*\n__pycache__/\n"
    with tempfile.TemporaryDirectory(prefix=".ares-", dir=root.parent) as staging:
        project = Path(staging) / name
        project.mkdir()
        for relative, contents in files.items():
            path = project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(contents, encoding="utf-8", newline="\n")
        subprocess.run([sys.executable, "tools/ares.py", "--bootstrap"], cwd=project, check=True)
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=project, check=True)
        if root.exists() or root.is_symlink():
            raise ValueError(f"existing path: {root}")
        project.rename(root)
    print(root / "AGENTS.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    try:
        parser.add_argument("--profile", choices=("library", "cli", "service"), default="library")
        args = parser.parse_args()
        generate(args.name, args.profile)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"STOP {error}")
