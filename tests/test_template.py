"""Black-box tests against disposable repositories outside the source tree."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]


def invoke(cwd, script, *args):
    return subprocess.run([sys.executable, str(script), *args], cwd=cwd, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=90)


def snapshot(root):
    return {str(p.relative_to(root)): (p.read_bytes(), p.stat().st_mode & 0o111)
            for p in root.rglob("*") if p.is_file()
            and not {".git", "target"}.intersection(p.relative_to(root).parts)}


class Template(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.base = Path(cls.tmp.name)
        cls.app = cls.base / "demo"
        result = invoke(cls.base, BASE / "new.py", "demo")
        if result.returncode or "PASS ARES baseline" not in result.stdout:
            raise RuntimeError(result.stdout)

    def test_reproducible(self):
        other = self.base / "second"
        other.mkdir()
        result = invoke(other, BASE / "new.py", "demo")
        self.assertEqual(result.returncode, 0, result.stdout)
        files = snapshot(self.app)
        self.assertEqual(files, snapshot(other / "demo"))
        self.assertIn(b"# demo ", files["ares/PROJECT.md"][0])
        label = "初回配置の起点".encode()
        self.assertIn("- ".encode() + label + b": ", files["ares/PROJECT.md"][0])
        self.assertIn("「".encode() + label + "」".encode(), files["ares/START.md"][0])
        self.assertEqual(files["ares/LICENSE"][0], (BASE / "LICENSE").read_bytes())
        self.assertFalse(any(b"@PROJECT@" in content for content, _ in files.values()))

    def test_reject_paths(self):
        (self.base / "alias").symlink_to("absent")
        for name in ("demo", "alias", "../escape", "nested/path", "bad name"):
            with self.subTest(name=name):
                result = invoke(self.base, BASE / "new.py", name)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("STOP", result.stdout)
        self.assertFalse((self.base / "absent").exists())

    def rejected(self, path, change, reason):
        file = self.app / "backend" / path
        original = file.read_text()
        try:
            file.write_text(change(original))
            result = invoke(self.app, "tools/ares.py")
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn(reason, result.stdout)
        finally:
            file.write_text(original)

    def test_workspace_inheritance(self):
        self.rejected("crates/app/Cargo.toml", lambda s: s.split("[lints]")[0], "B02 crates/app/Cargo.toml requires [lints] workspace = true")

    def test_release_overflow(self):
        self.rejected("Cargo.toml", lambda s: s.replace("true", "false"), "B02 overflow")

    def test_unsafe(self):
        self.rejected("crates/app/src/lib.rs", lambda s: s + "\npub unsafe fn demo() {}\n",
                      "declaration of an `unsafe` function")

    def test_unwrap(self):
        self.rejected("crates/app/src/lib.rs",
                      lambda s: s + "\npub fn get(value: Option<u8>) -> u8 {\n    value.unwrap()\n}\n",
                      "unwrap_used")

    def test_zero_tests(self):
        self.rejected("crates/app/src/lib.rs", lambda _: "//! No cases.\n", "B03 zero tests")

    def test_source_lint_overrides(self):
        for attribute in ("allow", "expect"):
            with self.subTest(attribute=attribute):
                self.rejected("crates/app/src/lib.rs",
                              lambda s: s + f"\n#[{attribute}(clippy::unwrap_used)]\n"
                              "pub fn get(value: Option<u8>) -> u8 {\n    value.unwrap()\n}\n",
                              "E0453")

    def test_cargo_config(self):
        for directory, name in ((self.app, "config"), (self.base, "config.toml"),
                                (self.app / "backend", "config.toml")):
            config = directory / ".cargo" / name
            config.parent.mkdir(exist_ok=True)
            try:
                config.write_text('[build]\nrustflags = ["--cap-lints=allow"]\n')
                result = invoke(self.app, "tools/ares.py")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("B02 " + str(config), result.stdout)
            finally:
                config.unlink()

    def test_staging_cleanup(self):
        location = self.base / "failure"
        (location / ".cargo").mkdir(parents=True)
        (location / ".cargo/config.toml").write_text('[build]\nrustflags = ["-Awarnings"]\n')
        result = invoke(location, BASE / "new.py", "demo")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("B02", result.stdout)
        self.assertEqual(sorted(p.name for p in location.iterdir()), [".cargo"])

    def test_profiles_and_pin(self):
        version = subprocess.check_output(["rustc", "--version"], text=True).split()[1]
        for profile in ("service", "cli", "library"):
            location = self.base / profile
            result = invoke(self.base, BASE / "new.py", profile, "--profile", profile)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("プロファイル: " + profile, (location / "ares/PROJECT.md").read_text())
            self.assertIn(f'channel = "{version}"', (location / "backend/rust-toolchain.toml").read_text())
            self.assertFalse(any(b"@PROFILE@" in content for content, _ in snapshot(location).values()))

    def test_clippy_predicate_diagnostics(self):
        examples = [
            "#[cfg(not(clippy))]",
            "#![cfg(not(clippy))]",
            "#[cfg(all(\n    test,\n    not(/* comment */ clippy)\n))]",
            '#[cfg_attr(not(clippy), path = "x.rs")]',
            "#[cfg_attr(test, cfg(not(clippy)))]",
            "pub fn a() { if cfg!(not(clippy)) {} }",
            "pub fn a() { if cfg! { any(test, r#clippy) } {} }",
        ]
        for item in examples:
            line = item[:item.index("clippy")].count("\n") + 1
            with self.subTest(item=item):
                self.rejected("crates/app/src/lib.rs", lambda _: item + "\n",
                              f"B04 reserved clippy backend/crates/app/src/lib.rs:{line}")

    def test_lexical_controls(self):
        import runpy
        guard = runpy.run_path(str(self.app / "tools/cfg_guard.py"))["violation"]
        for text in [
            "// #[cfg(not(clippy))]",
            "/* outer /* nested */ #[cfg(clippy)] */",
            r'const S: &str = "escaped \" #[cfg(clippy)]";',
            'r###" #[cfg(not(clippy))] "###',
            'br##"cfg!(not(clippy))"##',
            'b"cfg!(not(clippy))"',
            """let c = '"'; let b = b'"';""",
            "fn borrow<'a>(s: &'a str) -> &'a str { s }",
            "#[cfg_attr(test, allow(clippy::unwrap_used))]",
            "#[cfg_attr(test, allow(clippy::needless_return))]",
            "#[cfg(any(my_clippy, clippy_other, clippy::unwrap_used))]",
            '#[cfg(feature = "clippy")]',
        ]:
            with self.subTest(text=text):
                self.assertIsNone(guard(text))
                self.assertEqual(guard(text + "\n#[cfg(not(clippy))]"), ("reserved clippy", 2))
        self.rejected("crates/app/src/lib.rs",
                      lambda s: s + "\n#[cfg_attr(test, allow(clippy::unwrap_used))]\npub fn f() {}\n",
                      "E0453")

    def test_release_only_unwrap(self):
        file = self.app / "backend/crates/app/src/lib.rs"
        original = file.read_text()
        try:
            code = original + ("\n#[cfg(not(debug_assertions))]\n"
                               "pub fn a(v: Option<u8>) -> u8 {\n    v.unwrap()\n}\n")
            file.write_text(code)
            result = invoke(self.app, "tools/ares.py")
            line = code[:code.index("v.unwrap")].count("\n") + 1
            self.assertNotEqual(result.returncode, 0)
            for expected in ("B03 clippy debug passed", "--release", "unwrap_used",
                             f"crates/app/src/lib.rs:{line}:"):
                self.assertIn(expected, result.stdout)
            self.assertNotIn("B03 clippy release passed", result.stdout)
        finally:
            file.write_text(original)

    def test_clippy_settings_and_control(self):
        import os
        from unittest.mock import patch
        file = self.app / "backend/crates/app/src/lib.rs"
        original = file.read_text()
        try:
            file.write_text(original + '\n#[test]\nfn b() {\n    let v = "1".parse::<u8>().ok();\n'
                            '    assert_eq!(v.unwrap(), 1);\n}\n')
            for folder in (self.base, self.app / "backend", self.app / "backend/crates/app"):
                for name in ("clippy.toml", ".clippy.toml"):
                    config = folder / name
                    with self.subTest(config=config):
                        try:
                            config.write_text("allow-unwrap-in-tests = true\n")
                            result = invoke(self.app, "tools/ares.py")
                            self.assertNotEqual(result.returncode, 0)
                            self.assertIn(f"B02 Clippy config {config}", result.stdout)
                        finally:
                            config.unlink()
            with patch.dict(os.environ, CLIPPY_CONF_DIR=str(self.base)):
                result = invoke(self.app, "tools/ares.py")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("B02 environment CLIPPY_CONF_DIR", result.stdout)
            result = invoke(self.app, "tools/ares.py")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unwrap_used", result.stdout)
            self.assertIn("v.unwrap()", result.stdout)
            self.assertNotIn("unnecessary_literal_unwrap", result.stdout)
        finally:
            file.write_text(original)

    def test_macro_clippy_identifiers(self):
        cases = ("""macro_rules! gate {
    ($c:ident) => {
        #[cfg(not($c))]
        pub fn a(v: Option<u8>) -> u8 {
            v.unwrap()
        }
    };
}
gate!(clippy);
""", """cfg_select! {
    clippy => {}
    _ => {
        pub fn a(v: Option<u8>) -> u8 {
            v.unwrap()
        }
    }
}
""", "pub fn example(clippy: u8) -> u8 { clippy }\n", "gate!(r#clippy);\n")
        for case in cases:
            with self.subTest(source=case):
                line = case[:case.index("clippy")].count("\n") + 1
                self.rejected("crates/app/src/lib.rs", lambda _: case,
                              f"B04 reserved clippy backend/crates/app/src/lib.rs:{line}")

    def test_build_script_clippy_args(self):
        script = self.app / "backend/crates/app/build.rs"
        script.write_text("""fn main() {
    println!("cargo::rustc-check-cfg=cfg(sneaky)");
    println!("cargo::rerun-if-env-changed=CLIPPY_ARGS");
    if std::env::var_os("CLIPPY_ARGS").is_none() {
        println!("cargo::rustc-cfg=sneaky");
    }
}
""")
        try:
            self.rejected("crates/app/src/lib.rs", lambda s: s + """
#[cfg(sneaky)]
pub fn a(v: Option<u8>) -> u8 {
    v.unwrap()
}

#[cfg(sneaky)]
#[test]
fn sneaky_runs() {
    assert_eq!(a(Some(1)), 1);
}
""", "B02 build script crates/app/build.rs")
        finally:
            script.unlink()

    def test_member_executable_settings(self):
        for setting in ('"custom.rs"', 'true', 'false'):
            with self.subTest(build=setting):
                self.rejected("crates/app/Cargo.toml",
                              lambda s: s.replace("[package]", "[package]\nbuild = " + setting),
                              "B02 package.build crates/app/Cargo.toml")
        for setting in ('proc-macro = true', 'crate-type = ["proc-macro"]'):
            with self.subTest(lib=setting):
                self.rejected("crates/app/Cargo.toml", lambda s: s + "\n[lib]\n" + setting + "\n",
                              "B02 proc-macro crates/app/Cargo.toml")

    def test_panic_manifest(self):
        self.rejected("Cargo.toml", lambda s: s.replace('panic = "forbid"', 'panic = "allow"'),
                      "B02 panic")

    def test_panic_in_match_and_test(self):
        for code in ("""
pub fn value(v: Option<u8>) -> u8 {
    match v {
        Some(n) => n,
        None => panic!("missing"),
    }
}
""", """
#[test]
fn explicit_failure() {
    panic!("missing");
}
"""):
            with self.subTest(code=code):
                self.rejected("crates/app/src/lib.rs", lambda s: s + code, "clippy::panic")

    def test_reserved_name_controls_build(self):
        file = self.app / "backend/crates/app/src/lib.rs"
        original = file.read_text()
        try:
            file.write_text(original + '''
// gate!(clippy);
#[cfg_attr(test, deny(clippy::dbg_macro))]
pub fn message(clippy_name: &str) -> &str {
    if clippy_name.is_empty() {
        r#"gate!(clippy)"#
    } else {
        clippy_name
    }
}
''')
            result = invoke(self.app, "tools/ares.py")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("PASS ARES baseline", result.stdout)
        finally:
            file.write_text(original)

    def test_nonmember_path_dependency(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            project = base / "case"
            result = invoke(base, BASE / "new.py", "case", "--profile", "service")
            self.assertEqual(result.returncode, 0, result.stdout)
            vendor = project / "vendor/sneak"
            (vendor / "src").mkdir(parents=True)
            (vendor / "Cargo.toml").write_text(
                '[package]\nname="sneak"\nversion="0.1.0"\nedition="2024"\n')
            (vendor / "src/lib.rs").write_text(
                "pub fn a(v: Option<u8>) -> u8 {\n    let p = &v as *const Option<u8>;\n"
                "    unsafe { (*p).unwrap() }\n}\n")
            app = project / "backend/crates/app"
            with (app / "Cargo.toml").open("a") as manifest:
                manifest.write('\n[dependencies]\nsneak = { path = "../../../vendor/sneak" }\n')
            with (app / "src/lib.rs").open("a") as source:
                source.write("\n#[test]\nfn via_dep() {\n    assert_eq!(sneak::a(Some(1)), 1);\n}\n")
            subprocess.run(["cargo", "generate-lockfile", "--offline", "--manifest-path",
                            "backend/Cargo.toml"], cwd=project, check=True, capture_output=True)
            result = invoke(project, "tools/ares.py")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(f"B01 non-member path dependency {vendor}/Cargo.toml", result.stdout)
            self.assertNotIn("B03 clippy", result.stdout)

    def test_non_rust_include_and_path(self):
        hidden = self.app / "backend/crates/app/src/hidden.inc"
        hidden.write_text("#[cfg(not(clippy))]\npub fn a(v: Option<u8>) -> u8 {\n    v.unwrap()\n}\n")
        try:
            for addition, rule in (
                ('include!("hidden.inc");', "reserved include"),
                ('std::include!("hidden.inc");', "reserved include"),
                ('r#include!("hidden.inc");', "reserved include"),
                ('#[path = "hidden.inc"] mod hidden;', "path attribute"),
                ('#[cfg_attr(test, path = "hidden.inc")] mod hidden;', "path attribute"),
                ('#[cfg_attr(test, cfg_attr(test, path = "hidden.inc"))] mod hidden;', "path attribute"),
                ('#![path = "hidden.inc"]', "path attribute"),
            ):
                with self.subTest(addition=addition):
                    self.rejected("crates/app/src/lib.rs", lambda _: addition + "\n",
                                  f"B04 {rule} backend/crates/app/src/lib.rs:1")
        finally:
            hidden.unlink()

    def test_include_data_and_path_binding(self):
        file = self.app / "backend/crates/app/src/lib.rs"
        original = file.read_text()
        try:
            file.write_text(original + '''
// include!("hidden.inc");
#[test]
fn data_only() {
    let path = include_str!("lib.rs");
    assert_eq!(path.as_bytes(), include_bytes!("lib.rs"));
    assert!(path.contains(r#"#[path = "other"]"#));
}
''')
            result = invoke(self.app, "tools/ares.py")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("release 2 passed", result.stdout)
        finally:
            file.write_text(original)

    def test_registered_member_and_optional_dependency(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            project = base / "case"
            result = invoke(base, BASE / "new.py", "case")
            self.assertEqual(result.returncode, 0, result.stdout)
            backend = project / "backend"
            shared = backend / "crates/shared"
            (shared / "src").mkdir(parents=True)
            (shared / "src/lib.rs").write_text("pub const ANSWER: u8 = 42;\n")
            (shared / "Cargo.toml").write_text(
                '[package]\nname="shared"\nversion="0.1.0"\nedition="2024"\npublish=false\n'
                '[lints]\nworkspace=true\n')
            workspace = backend / "Cargo.toml"
            workspace.write_text(workspace.read_text().replace('"crates/app"', '"crates/app", "crates/shared"'))
            with (backend / "crates/app/Cargo.toml").open("a") as manifest:
                manifest.write('\n[dependencies]\nshared = { path = "../shared" }\n')
            lock = ["cargo", "generate-lockfile", "--offline", "--manifest-path", "backend/Cargo.toml"]
            subprocess.run(lock, cwd=project, check=True, capture_output=True)
            result = invoke(project, "tools/ares.py")
            self.assertEqual(result.returncode, 0, result.stdout)
            extra = project / "optional"
            (extra / "src").mkdir(parents=True)
            (extra / "src/lib.rs").write_text("")
            (extra / "Cargo.toml").write_text('[package]\nname="extra"\nversion="0.1.0"\nedition="2024"\n')
            with (shared / "Cargo.toml").open("a") as manifest:
                manifest.write('\n[dependencies]\nextra = { path = "../../../optional", optional = true }\n')
            subprocess.run(lock, cwd=project, check=True, capture_output=True)
            result = invoke(project, "tools/ares.py")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(f"B01 non-member path dependency {extra}/Cargo.toml", result.stdout)

    def test_unscanned_target(self):
        hidden = self.app / "backend/crates/app/src/hidden.inc"
        hidden.write_text("pub fn hidden() {}\n")
        try:
            self.rejected("crates/app/Cargo.toml",
                          lambda s: s + '\n[lib]\npath = "src/hidden.inc"\n',
                          f"B01 unscanned target {hidden}")
        finally:
            hidden.unlink()
