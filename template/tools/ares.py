"""ARES local baseline. Run with Python 3.10+."""
import copy
import json
import os
import re
import subprocess
import sys
try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib
    except ImportError:
        sys.exit("STOP Python 3.10 requires tomli: python3 -m pip install tomli==2.2.1")
from pathlib import Path

sys.dont_write_bytecode = True  # Keep generated trees free of interpreter caches.
from cfg_guard import violation

ROOT = Path(__file__).resolve().parents[1]
BACK = ROOT / "backend"


def require(value, message):
    if not value:
        raise ValueError(message)


def run(*args):
    result = subprocess.run(args, cwd=BACK, text=True, stdout=subprocess.PIPE, check=True)
    return result.stdout


def validate(config, members):
    ws = config["workspace"]
    paths = ws["members"]
    require("package" not in config, "B01 virtual workspace")
    require(ws["resolver"] == "3" and paths and sorted(paths) == sorted(members), "B01 members")
    require(config["profile"]["release"]["overflow-checks"] is True, "B02 overflow")
    lints = ws["lints"]
    require(lints["rust"].get("unsafe_code") == "forbid", "B02 unsafe")
    require(lints["rust"].get("unexpected_cfgs") == "deny", "B02 cfg")
    for rule in ("unwrap_used", "expect_used", "panic", "todo", "unimplemented"):
        require(lints["clippy"].get(rule) == "forbid", "B02 " + rule)


def selftest(config, members):
    for group, rule, reason in [("rust", "unsafe_code", "B02 unsafe"),
                                ("clippy", "unwrap_used", "B02 unwrap_used"),
                                ("clippy", "panic", "B02 panic"),
                                (None, None, "B01 members")]:
        bad = copy.deepcopy(config)
        if group:
            bad["workspace"]["lints"][group][rule] = "allow"
        else:
            bad["workspace"]["members"].append("crates/unregistered")
        try:
            validate(bad, members)
        except ValueError as err:
            if str(err) == reason:
                continue
            raise
        raise ValueError("B04 missed " + reason)


def check_config():
    home = Path(os.environ.get("CARGO_HOME") or Path.home() / ".cargo").resolve()
    for directory in [home, *(p / ".cargo" for p in (BACK, *BACK.parents))]:
        for name in ("config", "config.toml"):
            config = directory / name
            if not config.exists() and not config.is_symlink():
                continue
            data = tomllib.loads(config.read_text(encoding="utf-8"))
            # Permit registry and network settings. Reject unreviewed compiler controls.
            for key in data:
                require(key in {"source", "registries", "registry", "net", "http", "term"},
                        f"B02 {config}: unsupported [{key}] (flags, overrides or includes)")
    for key in os.environ:
        if key.startswith(("CARGO_BUILD_", "CARGO_TARGET_", "CARGO_PROFILE_")):
            require(key == "CARGO_TARGET_DIR" or not os.environ[key], "B02 environment " + key)


def check_clippy_inputs(members):
    require("CLIPPY_CONF_DIR" not in os.environ, "B02 environment CLIPPY_CONF_DIR")
    checked = set()
    for member in sorted(members):
        directory = BACK / member
        for ancestor in (directory, *directory.parents):
            if ancestor in checked:
                break
            checked.add(ancestor)
            for name in ("clippy.toml", ".clippy.toml"):
                path = ancestor / name
                require(not path.exists() and not path.is_symlink(), f"B02 Clippy config {path}")


def check_reserved_names():
    def fail(error):
        raise error

    for folder, dirs, files in os.walk(BACK, onerror=fail):
        directory = Path(folder)
        if directory == BACK and "target" in dirs:
            dirs.remove("target")
        for name in sorted(dirs):
            require(not (directory / name).is_symlink(), f"B04 linked directory {directory / name}")
        for name in sorted(files):
            if not name.endswith(".rs"):
                continue
            path = directory / name
            require(not path.is_symlink(), f"B04 linked source {path}")
            try:
                finding = violation(path.read_text(encoding="utf-8"))
            except ValueError as error:
                raise ValueError(f"B04 {path}: {error}") from error
            if finding:
                rule, line = finding
                raise ValueError(f"B04 {rule} {path.relative_to(ROOT)}:{line}")


def select_toolchain():
    pin = tomllib.loads((BACK / "rust-toolchain.toml").read_text())["toolchain"]["channel"]
    require(re.fullmatch(r"1\.\d+\.\d+", pin) and int(pin.split(".")[1]) >= 98,
            "B01 invalid Rust version")
    # A local stable alias may already supply the exact pinned compiler offline.
    if not os.environ.get("RUSTUP_TOOLCHAIN"):
        import shutil
        if shutil.which("rustup"):
            probe = subprocess.run(["rustc", "-vV"], cwd=ROOT, text=True, capture_output=True)
            if "release: " + pin in probe.stdout.splitlines():
                active = subprocess.run(["rustup", "show", "active-toolchain"], cwd=ROOT,
                                        text=True, capture_output=True)
                if active.returncode == 0 and active.stdout.split():
                    os.environ["RUSTUP_TOOLCHAIN"] = active.stdout.split()[0]
    version = run("rustc", "-vV").splitlines()
    require("release: " + pin in version and "host: x86_64-unknown-linux-gnu" in version,
            f"B01 expected rustc {pin} on x86_64-unknown-linux-gnu")


def check_member_executables(path, crate):
    member = path.relative_to(BACK)
    script = path / "build.rs"
    require(not script.is_symlink() and not script.exists(), f"B02 build script {member}/build.rs")
    require("build" not in crate["package"], f"B02 package.build {member}/Cargo.toml")
    lib = crate.get("lib", {})
    require(not any(lib.get(key) for key in ("proc-macro", "proc_macro"))
            and "proc-macro" not in lib.get("crate-type", []),
            f"B02 proc-macro {member}/Cargo.toml")


def check_graph(meta, members):
    expected = {BACK / m / "Cargo.toml" for m in members}
    local = set()
    member_ids = set(meta["workspace_members"])
    seen = set()
    for package in meta["packages"]:
        source = package["source"]
        if source is not None:
            require(source.startswith(("registry+", "sparse+")),
                    f"B01 unsupported dependency source: {package['name']}")
            continue
        manifest = Path(package["manifest_path"])
        require(manifest in expected and package["id"] in member_ids,
                f"B01 non-member path dependency {manifest}")
        local.add(manifest)
        seen.add(package["id"])
        for target in package["targets"]:
            kinds = set(target["kind"]) | set(target["crate_types"])
            for kind in ("custom-build", "proc-macro"):
                require(kind not in kinds, f"B02 {kind} {manifest}")
            entry = Path(target["src_path"]).resolve(strict=True)
            require(entry.is_relative_to(BACK) and not entry.is_relative_to(BACK / "target")
                    and entry.suffix == ".rs", f"B01 unscanned target {entry}")
    require(local == expected and seen == member_ids, "B01 cargo metadata")


def check():
    bootstrap = sys.argv[1:] == ["--bootstrap"]
    require(bootstrap or not sys.argv[1:], "usage: python3 tools/ares.py")
    check_config()
    for name in ("AGENTS.md", "ares/LICENSE", "ares/START.md", "ares/PROJECT.md",
                 "ares/RULES.md", "ares/TASK.md", "ares/DECISION.md"):
        require((ROOT / name).read_text(encoding="utf-8").strip(), "B01 " + name)
    for key in ("RUSTFLAGS", "CARGO_ENCODED_RUSTFLAGS", "RUSTC_WRAPPER",
                "RUSTC_WORKSPACE_WRAPPER", "RUSTC", "RUSTDOCFLAGS"):
        require(not os.environ.get(key), "B02 environment " + key)
    members = [str(p.parent.relative_to(BACK)) for p in (BACK / "crates").rglob("Cargo.toml")]
    check_clippy_inputs(members)
    ws = tomllib.loads((BACK / "Cargo.toml").read_text())
    validate(ws, members)
    selftest(ws, members)
    for member in members:
        path = BACK / member
        require(path.resolve() == path and not (path / "Cargo.toml").is_symlink(),
                "B01 linked crate")
        crate = tomllib.loads((BACK / member / "Cargo.toml").read_text())
        check_member_executables(path, crate)
        require(crate.get("lints") == {"workspace": True}, f"B02 {member}/Cargo.toml requires [lints] workspace = true")
        require(crate["package"].get("publish") is False, "B02 publish " + member)
        require(crate["package"]["edition"] == "2024", "B01 edition " + member)
    check_reserved_names()
    select_toolchain()
    lock = BACK / "Cargo.lock"
    if bootstrap:
        require(not lock.exists() and not lock.is_symlink(), "B01 lock already exists")
        run("cargo", "generate-lockfile", "--offline")
    require(lock.read_text().strip(), "B01 empty Cargo.lock")
    meta = json.loads(run("cargo", "metadata", "--frozen", "--all-features", "--format-version", "1"))
    check_graph(meta, members)
    run("cargo", "fmt", "--all", "--", "--check")
    for profile in ([], ["--release"]):
        run("cargo", "clippy", "--workspace", "--all-targets", "--frozen", *profile, "--", "-Dwarnings")
        print("B03 clippy", "release" if profile else "debug", "passed", flush=True)
    for profile in ([], ["--release"]):
        output = run("cargo", "test", "--workspace", "--all-targets", "--frozen", *profile)
        count = sum(map(int, re.findall(r"^test result: ok\. (\d+) passed", output, re.M)))
        require(count > 0, "B03 zero tests")
        print("release" if profile else "debug", count, "passed")
    if any("lib" in t["kind"] for p in meta["packages"] for t in p["targets"]):
        run("cargo", "test", "--workspace", "--doc", "--frozen")
    print("PASS ARES baseline 0.1.5 | B01-B04 only")


if __name__ == "__main__":
    try:
        check()
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        print("STOP", error, file=sys.stderr)
        if getattr(error, "stdout", None):
            print(error.stdout, file=sys.stderr)
        sys.exit(1)
