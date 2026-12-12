# Changes

## 0.1.0-rc.3 · 2026-12-12 · unreleased

- Engine E `67673c8d1f3989dacd0eade9b96ffc9a00e2d83e`, workflow W `ce5409066c06cd66bcaa88fba0e9eaa9e305f200`. [Paired template and release record](docs/release-candidate.md).
- Move both immutable images to Ubuntu Pandoc 3.14. GFM profile 2, unchanged golden and schemas v1. One regeneration expected on migration. [Security review](docs/qualification-audit.md) records remaining glibc findings and license decision.
- Fail closed on foreign PRs before checkout. Include hidden outputs from the dedicated publishing stage. Check generated hyperlinks, Word media relationships and HTML image bytes. Report language, alt and format review needs.
- Verify task states, numbering, notes, navigation, descriptions, captions and PDF page fingerprints. Controlled visibility denial, exact signed branch recovery and read-only caller migration passed. [M5](docs/m5-qualification.md) lists release gates. No live caller upgrade.

## Historical publishing and M5 qualification candidate

- Engine E 679e31d32caf83bf9d58ce0d799d0eee2b2e94aa; workflow W 702dab463888cb36a011fdfdbf951f77af326e7a. Same internal rc.2 version string as earlier GFM-only candidate; use immutable SHAs, not the version string, to distinguish them.
- Four opt-in artifact-only publishing adapters, immutable master fixture, conformance and native checks; private caller and controlled failure recovery verified.
- Live candidate rollback, forward migration, disconnect/reconnect, final 27-test suite and bounded benchmark. See [M5 qualification](docs/m5-qualification.md) for scope and remaining blockers. No release tag.

## 0.1.0-rc.2 · scoped PR pilot

- Workflow `642005734e703f1e908ff1a64c900cd8b6069b59`, action `740c53616ded2d488e9bd2d2da1ec203c14c9770`. Earlier candidate pins remain immutable.
- Writing requires the reviewed config_sha256 input in both jobs. Update that input whenever the config bytes change. Schema and profile versions stay at 1.
- Use the existing documentation label. See the [PR example](examples/pull-request/udb.yml) and [public pilot](docs/pilot.md).

## 0.1.0-rc.1 · pilot candidate

First implementation of strict v1 configuration, GFM profile 1, isolated Pandoc conversion, Git-based ownership, lifecycle planning, staged bundles and separate GitHub build and sync paths. New installations only. No earlier schema to migrate. Review [current limits](docs/compatibility.md) before use.

- Engine/action E `3191b5ad305547e9d2e63a46581cfdfc15e155ea`
- Workflow W `c11ad3cf121d2761e11b8b9283901926441014ab`
- Pandoc image `pandoc/core@sha256:5b8a29d9b70d5d8ca766e5d1dcfc41916b23ab79276a80527be70516110f4c1e`
- Config, plan, bundle, manifest and report schemas v1
- Linux CPython 3.12.14 dependencies in dependency-lock/requirements.txt

No production release tag. Optional publishing and production qualification depend on the live integration gate.

## Unreleased patch-first security work

- Corrected glibc 2.39-0ubuntu8.13 package pair SHA-256 locked and applied locally to exact Pandoc 3.14 Ubuntu bases, with installed version checks and isolated converters. No registry distribution.
- 33 core tests and five target expectations passed at 81e363a. Independent scanner startup blocked; release and stable exact-pin rehearsal remain pending.
