# Universal Document Bridge

Universal Document Bridge converts explicitly selected Pandoc Markdown into GitHub-readable Markdown. A central Python engine runs pinned Pandoc in an isolated Docker container. A caller supplies a configuration and a pinned GitHub Actions workflow. The engine reads committed Git objects, verifies content and links, and stages only managed changes.

**UDB is in maintenance mode** ([terms](docs/engineering-handoff.md#maintenance-mode--effective-when-the-four-branches-are-deleted)): security and dependency fixes only, as 0.1.x patches; anything wider needs owner authorization. **0.1.0 is the stable release** ([record](docs/release-candidate.md#010--released-2026-12-12)) for founder-operated public repositories using direct GFM synchronization on trusted push and dispatch triggers. It carries the patched glibc runtime; an independent scan found no critical or high findings. Pin workflow `2ee0a9ba1f7792a44cf346b0c849933c274b14da`; see the [release record](docs/release-candidate.md#010--released-2026-12-12) for scope, exclusions, upgrade and rollback. Optional DOCX/HTML/EPUB/PDF publishing remains review-required. Existing callers keep their pins until separately upgraded.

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
