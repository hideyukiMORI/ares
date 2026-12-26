# 0008 · Define what line coverage counts

Proposed on 2026-12-27 for 0.1.4 preview, documentation revision 6. Issue #14. Affects Q01. Awaiting the maintainer's confirmation.

## Evidence

Q01 sets introduction targets of 80% overall and 90% for the core, and requires the measured configuration and value to be recorded. It did not say which lines are counted. The first adopter could not tell whether test code belongs in the denominator and reported two figures. It also had to separate, on its own, three numbers that Q01 did not distinguish: line coverage, the count of ordinary tests that B03 requires to be non-zero, and the number of decision-table cells exercised. Documentation tests were not part of the measurement, which the rule did not mention.

## Options considered

- **Count every line the tool reports, tests included.** Rejected. Test code executes almost entirely, so it raises the figure without saying anything about the product. Adding tests would raise coverage twice.
- **Count product code only.** Selected.
- **Leave the choice to each project and require it to be recorded.** Rejected. Two projects, or two reports from one project, would not be comparable.

## Decision

1. The denominator is product code: the lines under each member's `src/`, without test code. Test code is the `tests/` directory and modules compiled only for tests.
2. The numerator comes from the ordinary tests. Documentation tests are outside the measurement. A report says so.
3. The core is a set of paths recorded once in PROJECT.md. Overall means all product code of the workspace.
4. If the tool cannot exclude a test module that shares a file with product code, the report labels the figure as including tests. Such a figure does not count as meeting a target. Putting the test module in its own file, for example `src/approval/tests.rs`, lets it be excluded by path.
5. A report gives line coverage, the number of ordinary tests and the number of decision-table cells exercised as three separate values. None stands in for another.
6. A report names the tool and version, the build configuration and features, and the exclusion used, with covered and total lines beside each percentage.

The targets and the rule that an unmeasured value is not an achieved one are unchanged.

## Examples

Passing report.

```text
Line coverage (product code only; tests/ and src/**/tests.rs excluded; doc tests not measured)
  overall 84.3% (412/489 lines)
  core    93.0% (120/129 lines), paths: backend/crates/app/src/approval/
Measured with <tool and version>, debug, default features
Ordinary tests: 18 passed (B03)
Decision table: 12 of 12 cells exercised
```

Single violation. The same report with `overall 91.5% (1040/1137 lines)` where the totals include test code and the first line is unchanged. Expected finding under Q01 in review: the total exceeds the product line count, so the figure includes tests and does not count toward the target.

## Remaining gaps

The baseline does not measure coverage and does not read reports. No tool is prescribed. Whether a given tool can exclude a test module inside a product file was not tested in this repository. Branch coverage is not addressed.

## Impact and rollback

The executable baseline stays at 0.1.4. New projects receive the text in Q01. Existing projects can copy it. A project that reported a figure including tests restates it. To revert, restore the prior Q01 text and remove this record from the distribution manifest.
