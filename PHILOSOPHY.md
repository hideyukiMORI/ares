# Design principles

1. **Protect authority and data first.** Invalid state should fail at construction. Recheck mutable facts such as permission and version at the write boundary.
2. **Make each choice explicit.** For one class of input, specify one admissible representation. Identify every input that affects output, including tool versions and ordering.
3. **Limit the model's authority.** An LLM may propose a specification. Missing authorization rules, effects or rejection cases require clarification. Use fixed generators for repeated structures.
4. **Test meaning independently.** Two identical files can contain the same bug. Exercise permitted and forbidden behavior with examples authored independently of the generator.
5. **Measure enforcement.** Each automatic rule needs a passing fixture, a single violation and the expected diagnostic. An absent checker yields unknown. Required evidence must pass.
6. **Version the decision.** A changed rule identifies its prior version, migration, impact on existing outputs and rollback path. Preserve downstream overrides through explicit review.

Stable source output is scoped to a versioned input and environment. Natural-language interpretation, generated source, build artifacts and runtime behavior each require their own evidence.
