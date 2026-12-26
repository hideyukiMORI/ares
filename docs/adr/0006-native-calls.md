# 0006 · Decide where a native call lives

Accepted on 2026-12-27 for 0.1.4 preview, documentation revision 3. Issue #5. Adds S04. Relies on S01, S03 and T03.

## Evidence

Workspace code forbids `unsafe`, so it cannot call a C library or an operating system interface directly. Three shapes remain: let something outside the application do the work, run a separate helper program, or depend on a crate that wraps the foreign interface. The rules named none of them and gave no way to choose. The first adopter expects to need such a feature.

## Options considered

- **Allow `unsafe` in one workspace crate.** Rejected. G02 permits no exception for in-house unsafe code, and an exception would need a checker that can verify an approval record.
- **Always prefer a helper program, because the Rust side then contains no unsafe code.** Rejected as a ranking. A helper does not remove the unsafe code. It moves it out of the workspace, where B01–B04 no longer see it. A helper written in Rust under these rules would need the same wrapping crate. The real benefits of a helper are privilege separation, fault isolation and reuse of an implementation that already has a record in the deployment environment.
- **Always prefer a wrapping crate.** Rejected. A secret or a privilege would then live in the application process, and the review covers the crate, its build script and its transitive dependencies.
- **Ask first whether the application needs the call at all, then choose by condition.** Selected.

## Decision

1. First ask whether a front server, the operating system or the platform already provides the function. If so, leave it there. The application then trusts the result, so a test sends the same input by another route and expects rejection.
2. If the application must make the call, choose by condition. Use a helper program in a separate process when the call handles a privilege or a secret, when a failure must not take down the main process, or when an existing implementation with a record in the deployment environment can be used as it is, in any language. Pass secrets on standard input. Otherwise, for example a computation that needs neither privilege nor secret, use a crate reviewed under S03.
3. A self-written helper passes the same review as a dependency under S03: origin, execution privilege, input limits, and no secret in arguments, environment variables or logs. For a tool the operating system already ships, record its version and location in PROJECT.md.
4. In every shape, keep the call behind one boundary (T03) and replace it with a fake in tests. Keep one separate test that calls the real implementation in an environment equal to the deployment target. Record in PROJECT.md where that test runs and where its result is kept, because a development machine may not reach the real implementation.
5. Record in PROJECT.md the differences between the build and run environments, such as the libc version.

## Examples

Passing. A service needs a signature from a key that only a privileged account can read. A helper program owned by that account reads the payload and the passphrase from standard input and writes the signature to standard output. The application calls it through one boundary type. Unit tests use a fake. One test on a host equal to the deployment target calls the real helper. PROJECT.md names that host and the place where the result is kept.

Single violation. The same design, but the application passes the passphrase as a command-line argument. Expected finding under S04 and S01: a test that builds the command with a dummy passphrase finds the dummy value in the argument list. The control passes it on standard input and the argument list does not contain it.

Passing, other branch. A command-line tool decompresses an archive format through a wrapping crate. No privilege or secret is involved. The crate, its build script and its transitive dependencies are reviewed under S03, and the call sits behind one boundary.

## Remaining gaps

No automatic check enforces S04. The baseline does not inspect a helper program, a front server or the internals of a wrapping crate. The examples above are written, not executed in this repository. The record names no authentication method, product or protocol. A checker change, if any, needs a separate issue.

## Impact and rollback

The executable baseline stays at 0.1.4. New projects receive S04 in their rules. Existing projects can copy the section without changing their local profile. A project without native calls has nothing to record. To revert, restore the prior rules and remove this record from the distribution manifest.
