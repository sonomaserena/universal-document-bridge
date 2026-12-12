# Universal Document Bridge

Universal Document Bridge converts explicitly selected Pandoc Markdown into GitHub-readable Markdown. A central Python engine runs pinned Pandoc in an isolated Docker container. A caller supplies a configuration and a pinned GitHub Actions workflow. The engine reads committed Git objects, verifies content and links, and stages only managed changes.

**[0.1.0-rc.3](docs/release-candidate.md) is held for qualification.** The new pins passed hosted regression and a public read-only migration check. Earlier pins established the following evidence. Public and private direct GFM synchronization, private opt-in DOCX/HTML/EPUB/PDF artifact publishing, controlled upload recovery and candidate migration/rollback/disconnection/reconnect have live evidence. Rich outputs remain review-required. Full production release is withheld; see [M5 qualification and outstanding gates](docs/m5-qualification.md). Existing caller pins remain unchanged.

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

- [Engineering handoff and escalation log](docs/engineering-handoff.md)
