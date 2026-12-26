# Security policy

The preview is experimental. Do not send credentials, customer data or private repositories.

Use the hosting platform's private vulnerability report option when enabled. If unavailable, ask the maintainer to establish a private channel using a public issue with no vulnerability details. Share a sanitized reproducer only in private. The maintainer must verify this reporting path before a public release.

The generator runs Git, Cargo and a local checker. Cargo tests, build scripts and procedural macros can execute code. Run untrusted changes in disposable, restricted environments without credentials. Cargo offline mode governs dependency access and does not isolate processes.

A PR can modify its own checks. The included workflows provide feedback. A separate trusted evaluation of the exact revision, access controls and dependency review are required for protected releases. The local checker inspects selected settings. It cannot attest to every compiler wrapper, configuration source or generated dependency.
