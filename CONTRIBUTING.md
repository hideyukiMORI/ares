# Contributing

Issues and pull requests are welcome in English or Japanese. ARES is a preview with one maintainer. A change to the rules is the maintainer's decision, so open an issue before writing one.

Start with a minimal public reproducer or a [rule proposal](.github/ISSUE_TEMPLATE/rule.md). Remove deployment details and private data. Report security issues through [the security process](SECURITY.md).

1. Agree on an issue, expected output and rejection case. Branch from current main as `type/number-summary`.
2. Keep one decision per PR. Use Conventional Commits and reference the issue. For changed policy, include an ADR, rationale, migration, rollback and an independent reviewer.
3. Include one passing example and one failing example per rule. Check the intended diagnostic. A compiler crash or missing executable does not establish enforcement.
4. Run `python3 -m unittest discover -s tests -v` and `python3 tools/package.py`. Include the command, tool versions, output changes and unverified scope.
5. Keep the release list in sync with the intended distribution. Update new.py's template list only for files meant to reach downstream projects. Update CHANGELOG.md.

Review policy changes against the prior trusted checker. Require an up-to-date branch and independent approval before merging. These are maintainer procedures. Verify hosted settings separately.
