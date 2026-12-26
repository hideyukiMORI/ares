# Changes

## 0.1.4 preview — unreleased

- Compare the full all-features Cargo metadata graph with registered members. Reject non-member local packages, non-registry external sources and unscanned member target entry points. Fetch locked dependencies before offline verification.
- Reserve the Rust identifier include and reject path attributes, including inside cfg_attr. Keep include_str!, include_bytes! and ordinary path bindings available.
- Migrate the checker and lexer together. Review local paths and Git dependencies before switching.

## 0.1.3 preview — previous local candidate

- Reserve standalone clippy identifiers across scanned Rust sources, including macro arguments and cfg_select arms. Rename local bindings named clippy. Paths such as clippy::unwrap_used remain valid.
- Reject member build.rs, explicit package.build (even false) and workspace procedural macros before compiling. External dependencies remain subject to separate review.
- Forbid clippy::panic across the workspace including tests. Add a manifest self-test and match/test fixtures. This check does not cover implicit panics from indexing or arithmetic.
- For migration, review the workspace lint table and both checker files together. No downstream project is updated automatically.

## 0.1.2 preview — previous local candidate

- Check directly written Clippy-dependent Rust predicates, run Clippy in both debug and release, and reject Clippy configuration overrides.
- Add source-level controls, release-only diagnostics and parent configuration tests. Record the explicit Tokio runtime pattern in ADR 0003.
- Migrate tools/ares.py and tools/cfg_guard.py together. Review downstream settings before switching. Existing generated workspaces do not change automatically.

## 0.1.1 preview — previous local candidate

- Raised four Clippy lints from deny to forbid. Tested source-level allow and expect on unwrap_used. B04 itself tests manifest mutations.
- Added a Cargo configuration allowlist, explicit crate diagnostics and main push feedback. Local compiler settings outside the allowlist now stop the check.
- Stage before creating the destination. Allow Python 3.10 with tomli. Capture the active stable Rust release in the generated backend/rust-toolchain.toml.
- Split applicability into library, cli and service profiles. Existing projects must review the toolchain file, checker, workspace lints, workflows and profile together. Preserve local fields. Do not run new.py over an existing tree.

## 0.1.0 preview — previous local candidate

- Added a Rust 2024 workspace generator, B01–B04 baseline and downstream agent instructions.
- Added independent source comparisons, policy failure tests and a complete decision-table experiment.
- Added a reproducible source archive, MIT attribution and separate upstream and downstream CI.
- Compared with early local prototypes, the checker requires ares/LICENSE and publish=false. Review these changes before migrating existing workspaces.
