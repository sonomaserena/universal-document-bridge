# Disposable UDB pilot — authorized 2026-12-12 UTC

Scope: founder approved a dedicated disposable caller for H-001/H-002 and remaining live compatibility tests. This does not authorize changes to Where Stars Hatch, production release, spending, or global policy changes.

## Historical bootstrap at 702dab4

The owner subsequently made the disposable repository public. The linked example has advanced since bootstrap. For the exact historical pair read it at commit 504e246. Use the [release record](../release-candidate.md) for the new pins.

Proposed repository: sonomaserena/udb-integration-test (private, initialized main branch with README; synthetic content only). Repository creation is unavailable through the current chat GitHub connector; no authenticated gh CLI is available in the local container. Owner can create the repository in GitHub and grant the installed GitHub app access if necessary. Do not reuse an existing production repository. If a repository with this name already exists, inspect and confirm it is the approved disposable caller before writes.

Use the exact config and workflow from [the paired publishing example](../examples/publishing/README.md), copied into .udb.yml and .github/workflows/udb.yml. Config SHA-256 verified independently: e6672d6c56b0b7e929e1a7c7bdf7c39d890461db0cb687abbc1bced9b66e4226. Workflow W = 702dab463888cb36a011fdfdbf951f77af326e7a; engine E = 679e31d32caf83bf9d58ce0d799d0eee2b2e94aa. Copy positive.md in this folder to docs/source/pilot.md. Do not use the rich master as the combined caller source because the strict GFM gate intentionally rejects it. Commit bootstrap files together to main to trigger one run; no manual approval required for the authorized disposable test scope.

## Acceptance sequence

1. Record caller visibility/default branch, head, rules and available Actions permissions; do not change global settings or paid features. If a required policy endpoint is inaccessible, log it.
2. Observe the actual push-triggered GFM build/sync and optional read-only publishing job. Compare source blob before/after, signed managed paths and manifest, report source SHA, all four candidate paths and artifact hashes. Confirm no recursive run and no unexpected writes. Retain evidence (artifact expiry seven days).
3. Verify a fresh no-op using workflow dispatch if available, or an allowed caller-only configuration/workflow trigger that changes no canonical source bytes. Confirm no redundant managed commit. Record missing dispatch capability rather than pretending the repeat occurred.
4. A22: perform a controlled real upload failure and recovery only using a reviewed test-only mechanism. Do not disable repository-wide permissions, spend money, or loosen protection. Confirm prior successful GFM commit survives, partial result explicit, recovery on current main, no duplicate managed commit. Local simulated retry or actual converter failure alone does not satisfy A22.
5. Record private caller evidence here; protected branch and real fork cases require suitable approved test environments and supported management operations. Do not change the private test repo visibility merely to force a fork. Record blockers separately. Do not delete the repository without specific cleanup authority.

## Hosted rehearsal

The focused test tests/test_publishing_entrypoint.py exercises the actual read-only automation entry point in the central hosted regression, using a synthetic Git repo and synthetic trusted-event metadata. It tests a real missing resource, successful HTML retained despite a blocked sibling, corrected committed input, and a same-revision repeat. It deliberately does not claim actual reusable workflow invocation, GitHub upload, signed remote writes or private/protected/fork qualification. See the handoff ledger for results.

## Bootstrap status

Repository created by founder. Initial private caller run 48951193591 passed all three required jobs and verified artifact checksums, source integrity and signed GFM commit. See [handoff](../engineering-handoff.md) for actual evidence and A22 test status.
