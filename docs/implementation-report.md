# Verified implementation report · 2026-12-12

**Verdict.** The GFM engine and local lifecycle passed M0–M2. The M3 candidate is available on the central work branch. GitHub hosted regression passed. Cross-repository automatic synchronization is awaiting an authorized live trial. Foundational and full production readiness are withheld.

## Repository and evidence

[sonomaserena/universal-document-bridge](https://github.com/sonomaserena/universal-document-bridge/tree/work) started clean on work at 8d14307c9d273416294d8e05903f805ddfbffe04, matching public main with only a README. No project license or earlier implementation. [Baseline and architecture](baseline.md) records observed governance, toolchain, permission gaps and plugin decisions. The attachment is preserved byte-for-byte at [specification.md](specification.md). The [ledger](traceability.md) joins stable IDs to paths and acceptance cases. See [test evidence](test-evidence.md) for exact commands, fixtures, timings, initial failures, corrections and skipped cases.

| Gate and changed paths | Observed evidence | Status |
|---|---|---|
| M0 · UDB-01, 20 · AGENTS.md, .gitignore, docs/specification.md, baseline.md, traceability.md | f618b47, checkout inspection and SHA-256 comparison | passed |
| M1 · UDB-02–05, 08, 13, 17 · udb, src/udb core, profiles/, config and report schemas, dependency-lock/, examples/.udb.yml, tests/core.md, golden.md, support.py, test_core.py, docs/profile.md | a792f52, real isolated Pandoc and parser checks, six test groups | passed locally |
| M2 · UDB-06, 07, 09, 15 · src/udb/plan.py, bundle.py, cli.py, schemas/, tests/test_lifecycle.py, docs/lifecycle.md | b1c0c5f, six lifecycle groups with Git, CLI and temporary staging | passed locally |
| M3 · UDB-01, 10–15, 17–20 · action.yml, src/udb/automation.py and sync.py, integration updates to core, .github/workflows/, tests/test_sync.py, test_workflow.py, benchmark.py, examples/caller-workflow.yml | Action E, workflow W and central CI below. Local synthetic caller trial preserved source and had a zero-change repeat. API mutation tests used simulated responses. | implemented candidate, live gate blocked |
| M3 documentation · README.md, CHANGELOG.md, docs/configuration.md, security.md, onboarding.md, user-guide.md, operations.md, compatibility.md, test-evidence.md, implementation-report.md and updated ledger | Manual, CLI and recovery instructions reviewed against candidate. Live UI steps pending. | available |
| M4 · UDB-16 | No adapter or publishing dependencies added. A22–A26 not run. | gated by M3 |
| M5 · UDB-12, 14–20 | No production release or prior release migration. | gated by M3 and M4 |

The remote Git API returned matching blobs for action.yml at E `3191b5ad305547e9d2e63a46581cfdfc15e155ea` and .github/workflows/bridge.yml at W `c11ad3cf121d2761e11b8b9283901926441014ab`. The example pins W. These are pilot commit references. The central [Actions job](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48930032193/job/150489760391) at d1eaefca3a9cd82ce9c122f12653323850dff984 completed successfully. Its decoded log records **16 tests in 14.403 seconds, OK**. The job verified installation from the hash lock, image pull and regression on ubuntu-24.04. No cross-repository Actions run or automatic caller commit is counted from that job.

## Decisions and limits

- Use explicit source roots and fail closed on unsupported semantics. The profile documents warnings and the constrained CSL JSON mapping. Plugin materials were unavailable. No independent GitHub UI or complete plugin conformance claim.
- Read Git objects and exchange canonical JSON with base64 payloads instead of extracting archives. Trust the build digest separately. Use GitHub's expectedHeadOid commit mutation for atomic synchronization. A stale race stops with a diagnostic and requires a fresh dispatch. Automatic recomputation is deferred. The PR path uses a reserved branch and needs governance and bot-signature validation on a real caller. Inspect superseded or interrupted proposals manually.
- Local trust requires an independently verified manifest hash. Online verification requires a GitHub-signed Actions identity and matching trailer. Other write workflows must be trusted. The build checks history with read access and isolates conversion. The sync job inherits a scoped caller grant. The [security guide](security.md) details the boundary and one-day intermediate retention.
- Central and prospective caller Actions settings returned HTTP 403. Account quotas and actual charge amounts are unknown. Costs are bounded by event-driven execution, job and file limits, short retention and no optional toolchains. Cold runner throughput and larger workloads remain unmeasured.
- A prospective public caller was inspected read-only. Its existing deployment filters exclude the proposed empty docs/source and docs/published roots. The local trial used one synthetic source. No remote caller changes, policy changes, credentials, deployment or release. Live validation requires approval for the caller sync job's contents write grant. Test automatic creation, signed ownership, source identity, rendering and a fresh no-op run before extending scope.

## Capability status

| Capability | Verdict |
|---|---|
| Local Pandoc to GFM profile, inventory, staged verification and dry run | Locally and centrally regression-tested within [documented limits](compatibility.md) |
| Hosted central CI | Live verified |
| Live public caller, fork check, direct write, private caller, protected branch PR | Unverified. No production claim. |
| DOCX, HTML, EPUB, PDF, partial publishing recovery | Pending M4 |
| Production release and migration | Pending M5 |

Start with [onboarding](onboarding.md) and the [user manual](user-guide.md). For recovery, upgrade, rollback or disconnection use [operations](operations.md).
