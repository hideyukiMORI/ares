# 0007 · Defer an input limit until the input becomes external

Proposed on 2026-12-27 for 0.1.4 preview, documentation revision 6. Issue #13. Affects S01. Awaiting the maintainer's confirmation.

## Evidence

S01 requires a limit on external input. A project may first build a pure decision that has no I/O. The right limit on the number or depth of its inputs can depend on real data that is not yet available. The first adopter did not guess. It accepted only decoded values, processed them by iteration, and wrote in PROJECT.md that the limit would be decided before the code is connected to the outside. S01 did not say whether this was acceptable or where to write it.

## Options considered

- **Require a limit in the first change.** Rejected. A guessed number looks decided. It is then copied into tests and contracts without the evidence that should set it.
- **Say nothing until an external boundary exists.** Rejected. The open item is easily forgotten, and nothing prevents the decision from being wired directly to a request.
- **Allow the limit to stay open under stated conditions, and close it in the change that connects external input.** Selected.

## Decision

While a decision has no external input, its limit may stay undecided if all of the following hold.

1. No guessed value is written.
2. The decision accepts decoded values only. It does not parse or read external data.
3. Work that grows with the size or depth of the input is written as iteration, not recursion. Without a limit, stack depth is the one resource the decision could exhaust.
4. PROJECT.md lists the undecided limit and states that it is decided in the change that first connects external input.

The change that first connects external input decides the limit, enforces it at the boundary before the decision runs, and tests that input over the limit is rejected. It removes the open item from PROJECT.md. Until then the decision is not reachable from external input.

## Examples

Passing. A decision takes a list of line items. PROJECT.md says: undecided, the maximum number of line items, to be decided in the change that connects external input. The decision takes a slice of validated items and loops over it. Later, the change that adds the request handler sets the maximum to a recorded value, rejects a longer list at the boundary, tests that rejection, and removes the open item.

Single violation. The same later change adds the request handler and leaves the open item in PROJECT.md. Expected finding under S01 in review: external input reaches the decision with no limit, and no test sends input over a limit.

## Remaining gaps

No automatic check reads PROJECT.md or detects that a function has become reachable from external input. Review finds the violation. The examples are written, not executed in this repository. Time limits are not deferred by this record. They arise only with I/O, where S01 already applies.

## Impact and rollback

The executable baseline stays at 0.1.4. New projects receive the paragraph in S01. Existing projects can copy it. To revert, restore the prior S01 text and remove this record from the distribution manifest.
