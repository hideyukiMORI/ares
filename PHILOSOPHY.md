# Design principles

1. **Protect authority and data first.** Invalid state should fail at construction. Recheck mutable facts such as permission and version at the write boundary.
2. **Make each choice explicit.** For one class of input, specify one admissible representation. Identify every input that affects output, including tool versions and ordering.
3. **Limit the model's authority.** An LLM may propose a specification. Missing authorization rules, effects or rejection cases require clarification. Use fixed generators for repeated structures.
4. **Test meaning independently.** Two identical files can contain the same bug. Exercise permitted and forbidden behavior with examples authored independently of the generator.
5. **Demonstrate enforcement when writing a rule.** In the same change, write an implementation that deliberately violates only that rule and a control that removes the violation. Run both under the same conditions. Record the expected rejection, the actual reason and the passing control. For automated checks, verify the diagnostic. A missing check or an unrelated failure leaves enforcement unverified. [ADR 0004](docs/adr/0004-baseline-scope.md) defines the scope of the baseline.
6. **Version the decision.** A changed rule identifies its prior version, migration, impact on existing outputs and rollback path. Preserve downstream overrides through explicit review.

Stable source output is scoped to a versioned input and environment. Natural-language interpretation, generated source, build artifacts and runtime behavior each require their own evidence.
