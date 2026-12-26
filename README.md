# ARES · AYANE Rust Engineering Standards

**An experimental Rust project generator and engineering standard for LLM-assisted development.**

ARES turns repeatable engineering decisions into explicit rules, a small Cargo workspace and executable checks. Its first question is whether the same approved input yields the same files. Its second is whether those files satisfy an independently written contract.

**0.1.4 preview · documentation revision 6 · [MIT](LICENSE) · [日本語の引き継ぎと議論](docs/discussion/README.md)**

## Start a project

Run outside the checkout on Linux x86_64 (including WSL). Install Git, Python 3.10+ and stable Rust 1.98+ with Cargo, rustfmt and Clippy. Python 3.11+ needs no extra packages. For Python 3.10 only, prepare an environment first:

```sh
python3 -m venv .ares-venv
. .ares-venv/bin/activate
python3 -m pip install tomli==2.2.1
```

From the directory containing the `ares` checkout:

```sh
python3 ares/new.py demo --profile library
cd demo
python3 tools/ares.py
```

Choose `library` (default), `cli` or `service` for the review scope. All three start with the same minimal library crate. The profile changes the acceptance criteria, not the application implementation.

The active stable compiler version is an input. Each project records it once in `backend/rust-toolchain.toml`. Use the same compiler to reproduce a project. In backend/, rustup can install this exact toolchain when connected. The checker can reuse a matching local stable installation offline. Explicit toolchain overrides must match. Initial support targets Linux x86_64 only.

The generator refuses existing paths, prepares a temporary sibling directory and moves it into place after the baseline passes and Git initialization succeeds. Normal failures remove staging files. Git starts on main with no commits or remote. Cargo generates the initial lockfile offline.

Read [the start guide](template/ares/START.md), fill in [the project profile](template/ares/PROJECT.md), and replace the smoke test in `backend/crates/app/src/lib.rs` with the first accepted domain example. Write each decision record to `docs/adr/<four-digit number>/DECISION.md` in the project, copying the form `ares/DECISION.md`. Leave the forms under `ares/` unchanged. The current policy templates are in Japanese.

## Update an existing project

Do not run new.py over an existing tree. Compare the template of the revision the project uses with the new one. Replace a project file only when it is byte-identical to the old template file. Merge every other changed file by hand and keep the project's own values. [The migration page](docs/migration.md) lists the files, the procedure, the verification and the changes in each revision.

## What the checks establish

[ADR 0004](docs/adr/0004-baseline-scope.md) explains which shortcuts the baseline prioritizes and when dependency review and independent review are needed. The checker still reports baseline 0.1.4.

| Layer | Evidence in this preview |
|---|---|
| Generated project | B01–B04 check selected manifest settings, environment, formatting, local dependency membership, registry origins, source inclusion, member build targets, debug and release Clippy and tests, library doctests and negative fixtures. |
| Generator | Independent directory comparisons cover project files and executable bits, excluding Git metadata and build outputs. |
| Research fixture | A six-cell transition table produces Rust. A separate test detects changes in both directions of permission. |
| Product policy | Architecture, authorization, recovery, coverage, dependency review and independent merge approval still require project-specific evidence. |

The baseline runs project code. Use an isolated, unprivileged environment for untrusted changes. An all-green baseline does not certify a release. See [security boundaries](SECURITY.md) and [the rule register](template/ares/RULES.md).

## Work on ARES

From this repository's root, run `python3 -m unittest discover -s tests -v`. The tests create short-lived repositories outside the checkout. Run `python3 tools/package.py` to build a source archive and checksum from an explicit file list.

- [Design principles](PHILOSOPHY.md) and [decision record](docs/adr/0001-generation-boundary.md)
- [Optional Tokio runtime pattern](docs/adr/0003-explicit-tokio-runtime.md)
- [Operation IDs before HTTP](docs/adr/0005-operation-id-before-http.md)
- [Where a native call lives](docs/adr/0006-native-calls.md)
- [Deferred input limits](docs/adr/0007-deferred-input-limits.md)
- [What line coverage counts](docs/adr/0008-coverage-denominator.md)
- [Research, limitations and reproduction](docs/research/README.md)
- [Discussion agenda](docs/discussion/README.md) and [contribution guide](CONTRIBUTING.md)
- [Release checklist](docs/release.md) and [changes](CHANGELOG.md)

The [MIT notice](LICENSE) is also copied to `ares/LICENSE` in generated projects. Choose the project's own license separately.
