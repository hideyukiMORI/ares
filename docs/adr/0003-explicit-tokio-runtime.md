# 0003 · Build the Tokio runtime at the service boundary

Status — accepted for the 0.1.2 service profile when a project chooses Tokio.

Keep Tokio optional. Do not add it to the starter, domain or application solely to satisfy this record. Other runtimes and synchronous services carry no Tokio requirement. The runtime belongs at the composition root (T03).

## Reproduction

In a disposable service workspace on Linux x86_64 with rustc 1.100.1, add this dependency to the app manifest for the negative case.

```toml
[dependencies]
tokio = { version = "=1.55.0", default-features = false, features = ["rt-multi-thread", "macros"] }
```

Use these files separately or run Clippy on all targets.

```rust
// src/main.rs
#[tokio::main]
async fn main() {}
```

```rust
// src/lib.rs
#[tokio::test]
async fn smoke() {}
```

Both expansions attempted to allow clippy::expect_used. Clippy reported E0453 at each attribute under the workspace forbid. Keep forbid in force.

## Selected pattern

For this single-thread example, replace the dependency with the following entry and remove the negative fixtures. Regenerate the disposable lockfile and run the baseline. Production dependencies and lock changes require separate review.

```toml
[dependencies]
tokio = { version = "=1.55.0", default-features = false, features = ["rt"] }
```

Use a shared runtime constructor and return initialization errors to the caller. This example uses no timer or network driver.

```rust
fn runtime() -> std::io::Result<tokio::runtime::Runtime> {
    tokio::runtime::Builder::new_current_thread().build()
}

fn main() -> std::io::Result<()> {
    runtime()?.block_on(async { Ok(()) })
}

#[test]
fn smoke() -> std::io::Result<()> {
    let value = runtime()?.block_on(async { 42 });
    assert_eq!(value, 42);
    Ok(())
}
```

The binary and smoke test passed debug and release checks with this configuration. Select additional runtime features and drivers only when justified by the service. Test their startup and shutdown in that project.

Re-evaluate on a Tokio, tokio-macros, compiler or Clippy update, or when the runtime model changes. Re-run both macro fixtures and the explicit example under the unchanged forbid policy. Reconsider the decision only after both attributes pass in both profiles and an independent review confirms error handling and driver behavior. Preserve the explicit constructor as the rollback.
