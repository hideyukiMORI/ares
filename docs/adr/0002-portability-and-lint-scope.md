# 0002 · Pin projects at creation and forbid lint overrides

Status — implemented in 0.1.1 preview

A source-level allow on unwrap_used passed the old deny configuration. Testing a modified manifest did not catch this. Require forbid for four Clippy lints and exercise the source-level overrides independently in the distribution tests. A text scan for allow would miss aliases and falsely flag comments. Treat Cargo configuration that may alter compilation as unsupported in this baseline, even if a particular build setting is harmless.

For reproducibility, the active stable release is now an explicit generation input. Save its value once in the generated backend manifest for rustup. Reject a different effective release on later runs. A single global release previously blocked projects with other installed compilers. Repeatability across different releases remains outside the claim.

The generator checks a temporary sibling directory before moving it into place. A failing precondition must leave the intended destination absent. Existing projects retain their old checks until a reviewed migration. To roll back, restore the entire prior snapshot and isolate it from release use because its lint override gap remains.
