# Evidence and research questions

Five AI roles considered the same design in five passes. The entries summarize proposals and objections. This exercise supplied hypotheses and did not constitute an external expert audit.

| Role | Initial choice | Counterexample | Bypass | Boundary | Acceptance evidence |
|---|---|---|---|---|---|
| Ownership | Consume state | Preserve original on failure | Bind a change to ID and version | Persist enum, restrict typestate to known stages | Reject a stale change after revocation |
| Generation | Two renders | Distinguish sets and sequences | Separate expected results | Restrict operations | Evaluate held-out ambiguities |
| Compiler | Inherit lints | Avoid conflicting groups | Vary features and targets | Exercise negative fixtures | Reject missing targets |
| Concurrency | Versioned write | Preserve invisibility | Replay after disconnect | Serialize revocation | Measure durable effects using two connections |
| Security | Pin dependencies | Refresh advisories | Isolate checker | Separate credentials | Bind release to verified artifact |

## Run the smallest experiment

From the checkout, run `python3 -m unittest discover -s tests -p test_transitions.py -v`. Inspect [the complete table and separate oracle](../../tests/test_transitions.py). Three states and two events yield six explicit decisions. Reversing input order must preserve formatted source bytes. A missing cell, duplicate or unknown event must fail. Two changed tables must compile and then fail their acceptance assertions.

This fixture covers one vocabulary, two orders and two mutations. The oracle is separately written in the same module. It does not test unseen natural-language input or simulate an independent auditor.

## Next experiment

Freeze examples of clear, paraphrased, contradictory and unauthorized requests before evaluation. Compare direct Rust generation, templates and typed specifications with ten fresh sessions per example initially. Record model revision, context, settings, base commit and tools. Report correct specification rate, appropriate deferrals, false acceptance, fresh-tree matches and behavioral success separately. Keep a holdout set and publish failures.

## Reading map

- [PICARD, EMNLP 2021](https://aclanthology.org/2021.emnlp-main.779/) motivates constrained decoding. Its SQL results provide no Rust accuracy estimate.
- [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html) describes JSON canonicalization. Collection semantics must be specified separately.
- [Cargo workspaces](https://doc.rust-lang.org/cargo/reference/workspaces.html), [rustc lint levels](https://doc.rust-lang.org/rustc/lints/levels.html) and [Clippy usage](https://doc.rust-lang.org/clippy/usage.html) inform the inheritance and enforcement checks.
- [Rust procedural macros](https://doc.rust-lang.org/reference/procedural-macros.html) and [GitHub Actions security](https://docs.github.com/en/actions/reference/security/secure-use) inform the execution boundary.
- [Transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html) and [HTTP preconditions](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1) inform future concurrent update tests.
