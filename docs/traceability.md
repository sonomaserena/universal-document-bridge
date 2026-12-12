# Traceability · specification §5

requirement_id | implementation_paths | acceptance_case_ids | milestone | status | evidence | deviation
---|---|---|---|---|---|---
UDB-01 | action.yml, .github/workflows/bridge.yml | A01, A19 | M0–M3 | central and public caller verified | [A01, A19](test-evidence.md) | private direct caller and optional artifact verified; protected/fork pending
UDB-02 | src/udb, schemas, profiles | A02, A03 | M1 | M1 local passed | [tests/test_core.py](test-evidence.md) | see docs/profile.md
UDB-03 | src/udb, schemas, profiles | A03–A06 | M1 | M1 local passed | [tests/test_core.py](test-evidence.md) | see docs/profile.md
UDB-04 | src/udb, schemas, profiles | A04–A06 | M1 | M1 local passed | [tests/test_core.py](test-evidence.md) | see docs/profile.md
UDB-05 | src/udb, schemas, profiles | A07, A08 | M1 | M1 local passed | [tests/test_core.py](test-evidence.md) | see docs/profile.md
UDB-06 | src/udb/plan.py, bundle.py, docs/lifecycle.md | A09, A10 | M2 | M2 local passed | [tests/test_lifecycle.py](test-evidence.md) | no publishing
UDB-07 | src/udb/plan.py, bundle.py, docs/lifecycle.md | A11, A12 | M2 | M2 local passed | [tests/test_lifecycle.py](test-evidence.md) | no publishing
UDB-08 | src/udb, schemas, profiles | A02, A13 | M1 | M1 local passed | [tests/test_core.py](test-evidence.md) | see docs/profile.md
UDB-09 | src/udb/plan.py, bundle.py, docs/lifecycle.md | A12, A14 | M2 | M2 local passed | [tests/test_lifecycle.py](test-evidence.md) | no publishing
UDB-10 | examples/caller-workflow.yml, src/udb/automation.py | A15, A16 | M3 | public direct and PR verified | [A15–A16 pilot](test-evidence.md) | real fork pending
UDB-11 | src/udb/sync.py, examples/caller-workflow.yml | A14–A17 | M3 | live head guard and local race passed | [A14–A17](test-evidence.md) | stale stop and fresh dispatch
UDB-12 | docs/compatibility.md, docs/onboarding.md | A18, A19 | M3/M5 | blocked | [A18–A19](test-evidence.md) | public and private direct pilot verified; protected branch/fork pending
UDB-13 | src/udb/runtime.py, inventory.py, automation.py, .github/workflows | A07, A16, A20, A21 | M1–M3 | local passed | [A07, A16, A20, A21](test-evidence.md) | live fork verification pending
UDB-14 | src/udb/sync.py, docs/security.md | A15–A18 | M3 | policy denial and successful retry/direct observed | [A15–A18](test-evidence.md) | live protected branch pending
UDB-15 | src/udb/report.py, docs/operations.md | A17, A22, A27 | M2–M5 | partial | [A17, A27 local](test-evidence.md) | A22 controlled actual upload action failure and recovery passed; service outage not induced
UDB-16 | src/udb/publishing.py, publishing-lock, .github/workflows/publish.yml, tests/publishing_regression.py | A23–A26 | M4 | hosted and private caller verified within profile | [Publishing evidence](publishing.md) | review-required outputs; broader fidelity/accessibility and binary commit limits
UDB-17 | dependency-lock, profiles, CHANGELOG.md | A06, A14, A27 | M1–M5 | candidate pin lifecycle live verified | [M5 evidence](m5-qualification.md) | no prior production release; manual manifest restore unverified
UDB-18 | docs/onboarding.md, docs/user-guide.md, docs/operations.md | A19, A27 | M3–M5 | live candidate lifecycle verified | [M5 evidence](m5-qualification.md) | cleanup preview only; invalid visibility pairing untested
UDB-19 | tests/benchmark.py, docs/security.md | A21, A28 | M3–M5 | measured locally and hosted | [M5 evidence](m5-qualification.md) | account quotas/cost unknown
UDB-20 | AGENTS.md, docs/traceability.md, docs/implementation-report.md | A01, A28 | all | recorded | [M5 evidence](m5-qualification.md) | release withheld; remaining gates explicit
