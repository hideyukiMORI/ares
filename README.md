# ARES · AYANE Rust Engineering Standards

**Rules, a project template and a checker for Rust code written with an LLM.**

**0.1.5 preview · [MIT](LICENSE) · Linux x86_64 · policy templates in Japanese**

## What it is

An LLM asked for the same thing twice tends to write two different programs, and it will weaken a check to make a build pass. ARES narrows both.

- **Rules.** [One page](template/ares/RULES.md) that names a single admissible form for recurring decisions: boundary contracts, state transitions, error types, limits, dependency review.
- **A template.** `new.py` writes a small Cargo workspace with those rules, agent instructions and a pinned toolchain. The same input gives the same files.
- **A checker.** `tools/ares.py` in the generated project runs the baseline B01–B04. It fails the build when code uses `unsafe`, `unwrap`, `expect`, `panic!`, `todo!` or `unimplemented!`, when a lint is switched off in source, or when code is moved where the lints do not reach.

It is for a team that lets a model write Rust and wants the shortcuts closed before review, not found during it.

## What the checks establish, and what they do not

The checker stops shortcuts that a person or a model can reproduce in a few lines using only the project's own files. [ADR 0004](docs/adr/0004-baseline-scope.md) draws that line.

| Layer | Evidence in this preview |
|---|---|
| Generated project | B01–B04 check selected manifest settings, environment, formatting, local dependency membership, registry origins, source inclusion, member build targets, debug and release Clippy and tests, library doctests and negative fixtures. |
| Generator | Independent directory comparisons cover project files and executable bits, excluding Git metadata and build outputs. |
| Research fixture | A six-cell transition table produces Rust. A separate test detects changes in both directions of permission. |
| Product policy | Architecture, authorization, recovery, coverage, dependency review and independent merge approval still require project-specific evidence. |


A passing baseline does not show that the code is correct, safe or ready to ship. The rule groups D, T, S, Q and G are not enforced automatically. They are checked in review, with examples the project writes. Deliberate evasion through external dependencies or procedural macros is a matter for dependency review (S03).

The baseline runs project code. Use an isolated, unprivileged environment for untrusted changes. See [security boundaries](SECURITY.md).

## Try it in five minutes

You need Linux x86_64 (WSL works), Git, Python 3.10 or newer, and stable Rust 1.98 or newer with Cargo, rustfmt and Clippy. Python 3.11 and newer need no extra packages. For Python 3.10 only, prepare an environment first:

```sh
python3 -m venv .ares-venv
. .ares-venv/bin/activate
python3 -m pip install tomli==2.2.1
```

Generate a project next to the checkout. The generator refuses to write inside it.

```sh
git clone https://github.com/hideyukiMORI/ares.git
python3 ares/new.py demo --profile library
cd demo
python3 tools/ares.py
```

The last line reads `PASS ARES baseline 0.1.5 | B01-B04 only`.

Now take a shortcut. Append this function to `backend/crates/app/src/lib.rs` and run the checker again.

```rust
pub fn first(values: &[u8]) -> u8 {
    values.first().copied().unwrap()
}
```

```text
error: used `unwrap()` on an `Option` value
  = note: requested on the command line with `-F clippy::unwrap-used`
STOP Command '('cargo', 'clippy', '--workspace', '--all-targets', '--frozen', '--', '-Dwarnings')' returned non-zero exit status 101.
```

Adding `#[allow(clippy::unwrap_used)]` above the function does not help. The lint is set to forbid. Return a `Result` instead, and the baseline passes again.

## Start a real project

Choose `library` (default), `cli` or `service` with `--profile`. All three start with the same minimal library crate. The profile changes the acceptance criteria, not the application code.

The generator refuses existing paths, prepares a temporary sibling directory and moves it into place after the baseline passes and Git initialization succeeds. Normal failures remove staging files. Git starts on main with no commits or remote. Cargo generates the initial lockfile offline.

The active stable compiler version is an input. Each project records it once in `backend/rust-toolchain.toml`. Use the same compiler to reproduce a project. In backend/, rustup can install this exact toolchain when connected. The checker can reuse a matching local stable installation offline. Explicit toolchain overrides must match.

Then read [the start guide](template/ares/START.md), fill in [the project profile](template/ares/PROJECT.md), and replace the smoke test in `backend/crates/app/src/lib.rs` with the first accepted domain example. Write each decision record to `docs/adr/<four-digit number>/DECISION.md` in the project, copying the form `ares/DECISION.md`. Leave the forms under `ares/` unchanged.

## Status

This is a preview. Expect the rules to change.

- **Version.** One number covers the rules, the template, the checker and the archive. The third digit rises when wording or guides change. The second digit rises when the checker accepts or rejects something it did not before. [CHANGELOG.md](CHANGELOG.md) lists each version.
- **Platform.** Linux x86_64 only.
- **Language.** The rules and agent instructions in the template are written in Japanese. This page, the decision records and the migration page are in English.
- **Use so far.** One private project has adopted ARES. It moved from documentation revision 1 to 4 with [the migration page](docs/migration.md) alone and merged its first three pure-decision changes with the baseline passing. That is one project and a small amount of code. The rule groups beyond the baseline have little field evidence yet.
- **Review.** Five AI roles examined the design, as summarized in [the research notes](docs/research/README.md). No external expert has audited it.

## Update an existing project

Do not run new.py over an existing tree. Compare the template of the revision the project uses with the new one. Replace a project file only when it is byte-identical to the old template file. Merge every other changed file by hand and keep the project's own values. [The migration page](docs/migration.md) lists the files, the procedure, the verification and the changes in each revision.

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
