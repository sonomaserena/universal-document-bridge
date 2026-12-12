# Traceability · specification §5

requirement_id | implementation_paths | acceptance_case_ids | milestone | status | evidence | deviation
---|---|---|---|---|---|---
UDB-01 | action.yml, .github/workflows/bridge.yml | A01, A19 | M0–M3 | caller resolution verified | [A01, A19](test-evidence.md) | A19 negative and controls observed, see [M5](m5-qualification.md)
UDB-02 | src/udb, schemas, profiles | A02, A03 | M1 | local and hosted within profile | [tests/test_core.py](test-evidence.md) | see docs/profile.md
UDB-03 | src/udb, schemas, profiles | A03–A06 | M1 | local and hosted within profile | [tests/test_core.py](test-evidence.md) | see docs/profile.md
UDB-04 | src/udb, schemas, profiles | A04–A06 | M1 | local and hosted within profile | [tests/test_core.py](test-evidence.md) | see docs/profile.md
UDB-05 | src/udb, schemas, profiles | A07, A08 | M1 | local and hosted within profile | [tests/test_core.py](test-evidence.md) | see docs/profile.md
UDB-06 | src/udb/plan.py, src/udb/bundle.py, docs/lifecycle.md | A09, A10 | M2 | local and hosted | [tests/test_lifecycle.py](test-evidence.md) | GFM ownership only
UDB-07 | src/udb/plan.py, src/udb/bundle.py, docs/lifecycle.md | A11, A12 | M2 | local and hosted | [tests/test_lifecycle.py](test-evidence.md) | GFM ownership only
UDB-08 | src/udb, schemas, profiles | A02, A13 | M1 | local and hosted within profile | [tests/test_core.py](test-evidence.md) | see docs/profile.md
UDB-09 | src/udb/plan.py, src/udb/bundle.py, docs/lifecycle.md | A12, A14 | M2 | local and hosted | [tests/test_lifecycle.py](test-evidence.md) | GFM ownership only
UDB-10 | examples/caller-workflow.yml, src/udb/automation.py | A15, A16 | M3 | public direct and PR verified | [A15–A16 pilot](test-evidence.md) | rc.3 check live, real fork pending
UDB-11 | src/udb/sync.py, examples/caller-workflow.yml | A14–A17 | M3 | live head guard and local race passed | [A14–A17](test-evidence.md) | stale stop and fresh dispatch
UDB-12 | docs/compatibility.md, docs/onboarding.md | A18, A19 | M3/M5 | partial | [A18–A19](test-evidence.md) | A19 passed including invalid pairing. A18 blocked, see [M5](m5-qualification.md)
UDB-13 | src/udb/runtime.py, src/udb/inventory.py, src/udb/automation.py, .github/workflows | A07, A16, A20, A21 | M1–M3 | scoped checks passed | [A07, A16, A20, A21](test-evidence.md) | A16 live blocked, [audit findings](qualification-audit.md) open
UDB-14 | src/udb/sync.py, docs/security.md | A15–A18 | M3 | policy denial and successful retry/direct observed | [A15–A18](test-evidence.md) | live protected branch pending
UDB-15 | src/udb/report.py, docs/operations.md | A17, A22, A27 | M2–M5 | partial | [A17, A27 local](test-evidence.md) | A22 controlled live recovery and A27 signed restoration passed. No service outage induced
UDB-16 | src/udb/publishing.py, publishing-lock, .github/workflows/publish.yml, tests/publishing_regression.py | A23–A26 | M4 | hosted fixture checks passed, earlier private caller verified | [Publishing evidence](publishing.md) | review-required outputs; broader fidelity/accessibility and binary commit limits
UDB-17 | dependency-lock, profiles, CHANGELOG.md | A06, A14, A27 | M1–M5 | candidate pin lifecycle live verified | [M5 evidence](m5-qualification.md) | manual restore passed on disposable branch. No prior stable version
UDB-18 | docs/onboarding.md, docs/user-guide.md, docs/operations.md | A19, A27 | M3–M5 | live candidate lifecycle verified | [M5 evidence](m5-qualification.md) | cleanup preview only. Invalid pairing failed before jobs
UDB-19 | tests/benchmark.py, docs/security.md | A21, A28 | M3–M5 | measured locally and hosted | [M5 evidence](m5-qualification.md) | account quotas/cost unknown
UDB-20 | AGENTS.md, docs/traceability.md, docs/implementation-report.md | A01, A28 | all | recorded | [M5 evidence](m5-qualification.md) | release withheld; remaining gates explicit

## 0.1.0 release overlay

A15 signed managed write, fresh no-op, A27 rollback and forward migration passed live on the exact stable pins (W `2ee0a9b`), public direct GFM only. Security gate: patched glibc, CVE-2026-136270 absent, 0 critical/high. [Release record](release-candidate.md#010--released-2026-12-12). Scope limits of rc.3 still apply to A16, A18 and private writes.

## rc.3 evidence overlay

[Final M5 results](m5-qualification.md#final-rc3-assessment--2026-12-12-utc) and [release pins](release-candidate.md) apply to the rows above. Original acceptance criteria remain in specification §21.

| Cases | Evidence | Scope |
|---|---|---|
| A01 | [Handoff](engineering-handoff.md#m5-final-pass--2026-12-12-utc) | Remote, local and governance inspection passed |
| A02–A14, A20–A21 | [30-test suite](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48957516074) | Profile 2 golden unchanged, negative fixtures and bounded sandbox passed. Optional features outside GFM remain separate |
| A15, A17 | [Pilot](pilot.md), [sync tests](../tests/test_sync.py) | Earlier direct write and no-op live. Race, wrong branch, substitution and duplicate plan simulated. Stale stop with fresh dispatch |
| A16, A18 | [Workflow](../.github/workflows/bridge.yml), [M5](m5-qualification.md) | Live blocked, local and hosted controls only |
| A19, A27 | [Handoff](engineering-handoff.md#m5-final-pass--2026-12-12-utc) | Visibility controls, manual recovery and read-only rc.3 migration live. No prior released schema |
| A22 | [Failure](https://github.com/sonomaserena/udb-integration-test/actions/runs/48951828041), [recovery](https://github.com/sonomaserena/udb-integration-test/actions/runs/48952022228) | Earlier private run, controlled missing path |
| A23–A26 | [Publishing checks](publishing.md#rc3-evidence) | Fixture expectations passed. General semantic and accessibility qualification open |
| A28 | [Audit](qualification-audit.md), [benchmark and verdict](m5-qualification.md) | Recorded with blockers. Costs unknown |

Separate §21 event probes remain unverified for cancellation immediately before/during sync, changes during optional publishing and an actual hostile fork. In-flight cancellation needs current head and signed history inspection before fresh dispatch. Do not infer those outcomes from simulated races. Required downstream checks, signed merge preservation and any caller-specific governance must be verified before enabling the corresponding mode.

## Exact rc.3 public direct GFM rehearsal overlay

A15 signed managed write and fresh no-op passed with current pins; A27 compatible pin rollback passed. Forward migration passed both jobs, signed bot ebd04823ad8d268178db0224832950405f9eb772 changed only manifest, restored exact rc.3 manifest blob and all six document blobs. Caller remains on exact rc.3 workflow. See [release candidate](release-candidate.md). This does not satisfy A16/A18, private rc.3 write, final stable-pin rehearsal or release authorization.

## Security patch overlay

UDB-13/UDB-17/A20/A21/A28: source patch 81e363a adds exact signed-APT-derived package checksum lock and network-disabled local preparation, uses verified image ID in isolated converters. 33 tests and five publishing expectations passed; patched scanner evidence and stable-pin live rehearsal pending. See [audit](qualification-audit.md#patch-first-qualification-checkpoint--2026-12-12-utc).
