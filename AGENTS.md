# Working on ARES

Read README.md, PHILOSOPHY.md, CONTRIBUTING.md and the relevant records in docs/adr/
Use `python3 -m unittest discover -s tests -v` before and after a change.
This directory contains the generator. The instructions under template/ describe its output.
Exercise the output in an empty temporary directory outside this checkout.
For policy changes, record the scope, positive example, single failure, expected diagnostic
and remaining gaps. Keep the expected behavior independent of the generator.
Preserve existing users' profiles. Never copy deployment data or credentials into fixtures.
Report the exact checks run and distinguish local evidence from hosted enforcement.
