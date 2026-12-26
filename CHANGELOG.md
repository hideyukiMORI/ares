# Changes

To copy a revision into an existing project, follow [the migration page](docs/migration.md). It lists the changed template files of each revision and how to handle them.

## 0.1.5 preview (2026-12-27)

- Use one version number for the rules, the template, the checker and the archive. The checker prints `baseline 0.1.5`, the template headings say 0.1.5 and the package script writes `ares-0.1.5-preview.zip`.
- The checker accepts and rejects exactly what 0.1.4 did. Only the printed number changed. 0.1.5 contains the six documentation revisions of 0.1.4 listed below.
- From here on, the third digit rises when wording or guides change, and the second when the checker accepts or rejects something it did not before. The name "documentation revision" is retired.
- To migrate, replace tools/ares.py together with tools/cfg_guard.py in a separate pull request, as [the migration page](docs/migration.md) describes for a checker change. Keep the version in the initial-placement line of ares/PROJECT.md. It records the version the project started from.

## 0.1.4 preview · documentation revision 6 (2026-12-27)

- Name the location of decision records in a generated project: `docs/adr/<four-digit number>/DECISION.md`. The files ares/TASK.md and ares/DECISION.md are forms and stay unchanged. A project that filled in ares/DECISION.md moves that text to docs/adr/ and restores the form.
- Add to S01 how a pure decision may leave an input limit undecided, where to record it, and that the change connecting external input decides and tests it. Record the decision in ADR 0007.
- Define in Q01 what line coverage counts: product code only, documentation tests not measured, the core as recorded paths, and three separately reported values. Record the decision in ADR 0008.
- Rewrite the README entry for first-time readers: what ARES is, what the checks establish and what they do not, and a five-minute trial with a passing and a rejected example. State the reporting path in SECURITY.md and the language and decision process in CONTRIBUTING.md.
- The checker, generator, tests and package script are unchanged.

## 0.1.4 preview · documentation revision 5 (2026-12-27)

- Add to the migration page what to compare against and what to record when the default branch and a work branch hold different revisions.
- No template file changed. The checker, generator, tests and package script are unchanged.

## 0.1.4 preview · documentation revision 4 (2026-12-27)

- Collect the migration procedure for existing projects in docs/migration.md: which files to replace, which to merge by hand, what to keep and how to verify.
- No template file changed. The checker, generator, tests and package script are unchanged. The handoff archive uses the suffix `-docs.4`.

## 0.1.4 preview · documentation revision 3 (2026-12-27)

- Add S04 for features that call the operating system or a native library. Ask first whether the call can stay outside the application. Otherwise choose a helper program or a reviewed crate by condition. A helper moves unsafe code outside the baseline, so it passes the S03 review. Record the decision in ADR 0006.
- The checker, generator, tests and package script are unchanged. The handoff archive uses the suffix `-docs.3`. Existing projects can copy the section by hand.

## 0.1.4 preview · documentation revision 2 (2026-12-27)

- State when the origin of the initial placement is recorded. The first commit holds the template unchanged. Its SHA is written to the new field in `ares/PROJECT.md` in the next change. Existing projects can add the field by hand.
- Add to D01 how a service names its operations before HTTP exists, with an example and the handover to operationId. Record the decision in ADR 0005.
- The checker, generator and package script are unchanged. The handoff archive uses the suffix `-docs.2`.

## 0.1.4 preview · documentation revision 1 (2026-12-26)

- Record the approved baseline scope in the generated rules and ADR 0004. Require a deliberate violation and a passing control when introducing a rule.
- The checker, generator, tests and package script are unchanged. The handoff archive uses the suffix `-docs.1`. The package script still writes `ares-0.1.4-preview.zip`. Rebuild in a fresh directory to preserve earlier artifacts.

## 0.1.4 preview — initial candidate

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
