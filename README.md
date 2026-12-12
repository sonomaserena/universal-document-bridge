# Universal Document Bridge

Universal Document Bridge converts explicitly selected Pandoc Markdown into GitHub-readable Markdown. A central Python engine runs pinned Pandoc in an isolated Docker container. A caller supplies a configuration and a pinned GitHub Actions workflow. The engine reads committed Git objects, verifies content and links, and stages only managed changes.

**Pilot candidate.** The [live pilot](docs/pilot.md) converted one source and created a signed proposal branch. Check the [implementation report](docs/implementation-report.md) for the current live gate. Optional publishing is disabled.

## Start here

- [Author's quick start and manual](docs/user-guide.md)
- [Connect a repository and copy the Codex instruction](docs/onboarding.md)
- [Configuration, installation and CLI](docs/configuration.md)
- [Conversion profile and limitations](docs/profile.md)
- [Ownership and reconciliation](docs/lifecycle.md)
- [Security, permissions and runtime limits](docs/security.md)
- [Diagnostics, upgrades, rollback and disconnection](docs/operations.md)

## Engineering record

The [specification](docs/specification.md) governs the implementation. See [baseline and architecture decisions](docs/baseline.md), [traceability](docs/traceability.md), [test evidence](docs/test-evidence.md), [compatibility](docs/compatibility.md) and [changes](CHANGELOG.md). The repository has no project license assigned.
