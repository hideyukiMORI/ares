# Security policy

The preview is experimental. Do not send credentials, customer data or private repositories.

Report a vulnerability privately: open the Security tab of this repository on GitHub and choose "Report a vulnerability". If that option is not shown, open a public issue that asks for a private channel and contains no vulnerability details. Share a sanitized reproducer only in private.

In scope: a way to pass the baseline while using what it forbids, a way for the generator or checker to write or run something outside the project directory, and a flaw in the packaging script. A rule that is merely unenforced is a normal issue. The rule groups beyond B01–B04 are checked in review by design.

The generator runs Git, Cargo and a local checker. Cargo tests, build scripts and procedural macros can execute code. Run untrusted changes in disposable, restricted environments without credentials. Cargo offline mode governs dependency access and does not isolate processes.

A PR can modify its own checks. The included workflows provide feedback. A separate trusted evaluation of the exact revision, access controls and dependency review are required for protected releases. The local checker inspects selected settings. It cannot attest to every compiler wrapper, configuration source or generated dependency.
