# 0001 · Separate generation from acceptance

Status — proposed for discussion

**Problem.** Repeated prompts can produce several valid implementations. Formatting alone leaves control flow, authorization and error precedence unconstrained.

**Choice.** Treat approved, typed data as the input boundary. Sort unordered collections, preserve procedure order, reject incomplete or conflicting decisions, and emit only registered constructs. Keep the expected business outcome outside the generator. Compare fresh output directories before testing the contract.

**Alternatives.** A style-only lint cannot choose an algorithm. A general-purpose embedded Rust field gives each input arbitrary execution power. A universal domain language would force decisions about unfamiliar domains before examples exist.

**Scope.** The project generator and finite-state experiment are separate. A production specification compiler remains a proposal. Promote a pattern only after independent examples demonstrate reuse and a counterexample exercises the boundary.

**Migration.** Record input and renderer versions. Compare previous and proposed generators on a frozen corpus. Explain every changed path and behavior. Revert to the previous renderer and inputs on unexplained drift. Never silently rewrite deployed projects.
