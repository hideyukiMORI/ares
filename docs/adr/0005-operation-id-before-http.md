# 0005 · Name service operations before HTTP exists

Accepted on 2026-12-27 for 0.1.4 preview, documentation revision 2. Issue #4. Affects D01.

## Evidence

D01 named the source of an operation ID for HTTP (the OpenAPI operationId), a CLI (the command) and a library (the fully qualified public function). A service whose first change is a pure decision with no HTTP surface matched none of the three. The first adopter placed a provisional name and continued, which left the decision table without a stable key.

## Options considered

- **Use the fully qualified function name, as a library does.** Rejected. The name follows the module layout, so moving a function renames the operation. It also cannot be reused as an operationId, which forces a second mapping when HTTP arrives.
- **Leave the ID empty until HTTP is added.** Rejected. Acceptance and rejection examples need a key from the first change.
- **Fix the ID in the decision table first.** Selected.

## Decision

In a service without HTTP, the decision table is the source of the operation ID. The ID is an ASCII identifier, unique within the service, written in a form that can later serve as the operationId unchanged. The fully qualified name of the implementing function is recorded as the implementation location. It is not the ID.

When HTTP is added, the OpenAPI operationId is the same string. From then on the existing D01 comparison between operationId and the decision table applies. Renaming an ID is a specification change. The decision table, the tests and the OpenAPI document change together.

## Examples

Passing. The decision table of a service with no HTTP lists `approveRequest`. The implementation location is `app::approval::approve_request`. Later the OpenAPI document declares `operationId: approveRequest`. The two sets of IDs are equal.

Single violation. Same table, but the OpenAPI document declares `operationId: approve_request`. Expected finding under D01: `approveRequest` has no matching operationId and `approve_request` has no row in the decision table.

## Remaining gaps

No automatic check reads the decision table or an OpenAPI document. The comparison is made in review, as for the rest of D01. This record prescribes no letter case. It does not cover a service that exposes a non-HTTP protocol.

## Impact and rollback

The executable baseline stays at 0.1.4. New projects receive the sentence in D01. Existing projects can copy it without changing their local profile. A project that placed a provisional name fixes the ID in its decision table in its next specification change. To revert, restore the prior D01 text and remove this record from the distribution manifest.
