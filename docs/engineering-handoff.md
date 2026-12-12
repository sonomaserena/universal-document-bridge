# Engineering continuation and escalation log

Updated 2026-12-12 UTC. Owner direction: retain a durable, actionable log of unresolved engineering work so a subsequent Claude Code or Codex pass can resume efficiently. This is an issue ledger, not a new specification or grant of authority. Governed by [specification](specification.md), [AGENTS.md](../AGENTS.md), and [traceability](traceability.md).

## Resume checkpoint

- Branch: work. Evidence checkpoint: e6e5759cba6dd16ca71cf7a00ab110280235ffe9. Inspect the actual remote head before making changes.
- Candidate engine E: 679e31d32caf83bf9d58ce0d799d0eee2b2e94aa. Candidate reusable workflow W: 702dab463888cb36a011fdfdbf951f77af326e7a.
- Existing Where Stars Hatch M3 integration remains on its independently verified pin; do not upgrade it implicitly.
- [Central core regression: 23/23](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48948728571); [workflow-pin regression](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48948811784); [five-target publishing regression](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48948728605). All passed within their tested scope.
- Rich master source and dependencies unchanged. GFM master rejected as expected; positive GFM and DOCX/HTML/EPUB/PDF generation passed. All three EPUBCheck fixtures clean. DOCX/HTML/EPUB master byte-identical across the recorded runs; PDF extracted text and page renders identical, raw bytes differ. Rich outputs remain review-required.
- Detailed observations and provenance: [publishing](publishing.md), [implementation report](implementation-report.md), [pilot](pilot.md), [test evidence](test-evidence.md).

## Open work and escalation queue

| ID | State | Issue / evidence | Next focused action and exit condition |
|---|---|---|---|
| H-001 | Authorized; blocked on repository bootstrap | Optional publishing reusable workflow implemented and static invariants passed. No live caller execution. | Owner approved disposable test caller; create the repository using the bootstrap kit, then verify pinned config, triggering SHA, read-only job, generated artifact/report, unchanged sources and no writes by publishing. |
| H-002 | Local/hosted rehearsal; live not run | A22 partial target failure and retry preserve Git HEAD. Actual artifact upload failure after successful GFM synchronization untested. | On an approved test caller, safely induce controlled upload failure; verify prior GFM commit remains, explicit partial status, dispatch recovery, no duplicate commit. Do not alter global permissions or billing to manufacture failure. |
| H-003 | Observed limitation | Hosted DOCX and PDF simple table splits across pages (header repeats); final page sparse; PDF untagged. See visual review in publishing.md. | Improve pagination and accessibility proportionately if required by the accepted target profile. Review representative output; report presentation limitations, do not claim broad parity. |
| H-004 | Observed limitation; guarded | PDF raw bytes differ despite identical text and raster samples. Binary commits disabled. | Keep artifact-only behavior. Investigate PDF metadata/ID nondeterminism only if deterministic binary commits become an authorized requirement. Validate exact bytes before enabling any binary commit mode. |
| H-005 | Partial evidence | A23–A26 fixture-native, content and repeat checks passed; general semantic fidelity/accessibility remains unproven. | Identify unsupported constructs and add focused representative coverage and explicit diagnostics where necessary. Preserve canonical bytes and safe rejection policy. |
| H-006 | Not run; authorization required | A16/A18–A19 actual private caller, protected branch and real fork coverage missing. Some Actions settings returned HTTP 403. | Use approved test environments with existing governance. Validate caller/PR boundaries, permissions, signed writes, rejection/recovery. Record any inaccessible capability as blocked. |
| H-007 | Not run | Fresh direct-mode no-op and candidate migration/rollback/disconnect qualification (A27) pending. | With approved test caller, verify fresh no-op, pinned migration, rollback and disconnection while preserving source/outputs; cleanup only by separate authorization and verified ownership. |
| H-008 | Partial evidence | A28 overall production gate open; release not authorized. Account quota/actual cost unknown; representative timings available, wider cold-run workload unmeasured. | Consolidate evidence, remaining limitations, compatibility and operator instructions. Verify required gates in approved scope; seek explicit release decision. Do not claim production ready or merge/tag/release by default. |

## Resolved issues — do not rediscover

- PDF writer generic LOSS_MATERIAL was caused by wrong architecture (arm64 image on amd64). Claude Code repaired pin and classified exec format error at b65aa5f; hosted PDF generation verified at run 48947758890.
- EPUB inert HTML5 doctype rejection repaired at 5ed1c55. External and entity doctypes remain blocked.
- EPUB random publication UUID corrected at 90ac60a; title metadata fallback corrected at 679e31d. Final hosted EPUBCheck master, positive and cover report zero errors or warnings.
- Initial live M3 PR permission denial subsequently resolved; separate direct sync verified. Existing live caller unchanged by M4 work.

## Handoff procedure

1. Read the current head, AGENTS.md, this log and linked evidence. Preserve existing stable IDs and the immutable master fixture.
2. Pick an open item by ID, check required authority, and use the smallest relevant test or reproduction. Do not repeat passed gates solely because a new agent resumed. Run affected regressions after relevant changes and full required regression at release qualification.
3. For each failed attempt or unverified gate, append date, commit/path, exact safe command or workflow link, expected and actual result, error/diagnostic, what was tried, last verified state, next hypothesis, authorization dependency and a clear acceptance condition. Do not include secrets. Distinguish failed, blocked, not run, simulated pass, verified pass, and known limitation.
4. Update the row's status and retain historical evidence after a fix. Update traceability and implementation report when acceptance status changes. Commit the log before ending a substantive engineering pass.
5. Prefer local/CI execution for deterministic tests. Reserve model-intensive diagnosis or broad redesign for items that materially need it. If the available environment cannot perform a required gate, record the blocker and hand off rather than imply success.

## Copy-ready targeted handoff

Resume sonomaserena/universal-document-bridge on the work branch. Read AGENTS.md and docs/engineering-handoff.md. Work on the specified open H-item(s) only. Preserve verified behavior, canonical files, existing caller pins and authorization boundaries. Use targeted reproduction, tests and actual evidence. Update the handoff ledger with results and remaining blockers, and commit changes. Do not repeat passed work unnecessarily or declare full production readiness while required gates remain open.

## Disposable pilot continuation — 2026-12-12 UTC

- Founder approved the dedicated disposable caller and remaining live integration testing. No existing production caller changes or release authorized.
- Proposed private repository: sonomaserena/udb-integration-test, initialized with README on main. Exact GitHub repository lookup returned HTTP 404. Current GitHub connector exposes repository reads and existing-repository writes but no repository creation, fork creation, branch rule writes or workflow dispatch; plugin discovery found no alternative repository-creation capability and the local container has no gh executable. Do not interpret this as a general GitHub restriction. Do not repurpose an unrelated repository. Owner must create the empty test repo and grant connector access if needed.
- Bootstrap kit and real publishing-entrypoint test committed at deff9317a42b12d11fa5d9218d6ae9de88202c89: [pilot kit](pilot-kit/README.md). Independently verified the example configuration SHA-256 matches the three workflow pins: e6672d6c56b0b7e929e1a7c7bdf7c39d890461db0cb687abbc1bced9b66e4226. The initial synthetic input intentionally stays within the GFM profile.
- [Hosted rehearsal run 48950172471](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48950172471): Hosted rehearsal passed the actual publishing-entrypoint missing-resource, partial output retention, recovery and repeat case. Ran 24 tests in 16.617s This uses synthetic Git and event metadata, not a real reusable caller invocation, remote GFM sync or artifact upload. H-001/H-002 and the live compatibility gates remain open.
- Next: initialize the private disposable repository, verify it is accessible, commit the pinned configuration/workflow/fixture together, and observe actual GitHub Actions results. No changes to Where Stars Hatch.
