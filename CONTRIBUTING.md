# Contributing

[Project home](README.md) | [Türkçe ana sayfa](README.tr.md)

Use English for documentation, issues and commit messages. Open an atomic issue with acceptance criteria, dependencies and test plan. Branch from `develop` using `feature/<issue>-<slug>` or `fix/<issue>-<slug>`. Use Conventional Commits and pull requests targeting `develop`. Releases use a PR from `develop` to `main` and semantic version tags. No direct commits to permanent branches.

## Quality gates
- Reproducible Docker-based development and pinned dependencies.
- Formatting, lint, static typing, unit and integration tests in CI.
- Target 100% line and branch coverage for deterministic core and safety policy; review exclusions explicitly.
- Firmware bench, fault injection and hardware-in-loop validation before vehicle deployment.
- Maintainer review before merge.

These gates are planned; CI and branch protection are not yet configured. Record architecture decisions as ADRs. Never commit secrets, VINs or private vehicle captures. Report vulnerabilities privately to the maintainer.

## Pull requests and issue closure

Use a focused PR title and include a validation section with exact commands and
results. Link the issue by number and list acceptance criteria that remain
unimplemented. Close an issue only when its independently verifiable acceptance
criteria are complete; software foundations and a passing unit test do not close
hardware, bench, vehicle or safety epics.

## Documentation localization

Use `README.md` for English and `README.<language>.md` for translations (for example `README.tr.md`). Apply the same suffix convention to other Markdown documents. Each translated sibling must link to all existing language versions; every nested document must link to the project home using relative paths. Keep translations synchronized with source changes; never link to nonexistent translations.
