# 0004 · Decide which shortcuts belong in the baseline

Accepted on 2026-12-26 for 0.1.4 preview, documentation revision 1.

## Evidence

A source-level lint override passed an earlier manifest-only check. A release-only function escaped debug Clippy. A macro argument could hide a predicate, and a member build script could change the code seen by Clippy. Later, a locally written dependency outside the workspace bypassed member lints, and including a non-Rust file hid code from the source scan.

The local dependency case matters because a developer can add a dependency without obtaining any external code. Conversely, banning every path dependency would reject a legitimate dependency between registered members.

## Decision

The [generated rules](../../template/ares/RULES.md) contain the approved scope. Prioritize shortcuts a person or model can reproduce in a few lines using only project files, including a self-authored local dependency. Use that as a triage guide. Assess severity independently of line count. Refer deliberately engineered evasions involving external dependencies or procedural macros to S03 and independent review. A baseline pass alone cannot establish safety.

For each new case, pair the smallest violating implementation with a passing control before deciding whether to extend the baseline. When adopting a rule, ship both examples with it and demonstrate the intended rejection. A different failure cannot establish enforcement.

## Evidence for this decision

The existing [template tests](../../tests/test_template.py) illustrate the distinction. For an unregistered local dependency, expect B01 to identify its manifest. A registered member dependency must pass. For source inclusion, expect B04 to reject the include identifier. Data-only inclusion must pass. These checks illustrate existing behavior. This decision adds no automatic check for the review process itself.

## Impact and rollback

The executable baseline stays at 0.1.4. New projects receive the scope in their rules. Existing projects can review and copy the scope section without changing their local profile. To revert, restore the prior documents and distribution manifest. Preserve the prior checks and their fixtures. Record a new decision before changing the boundary again.
