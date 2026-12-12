# Verified implementation report · 2026-12-12

**Current verdict.** 0.1.0 is released within the scope in the [release record](release-candidate.md#010--released-2026-12-12). [rc.3 evidence](#rc3-final-engineering-review) and earlier milestones are historical.

**Historical verdict.** The GFM engine and local lifecycle passed M0–M2. The M3 candidate is available on the central work branch. GitHub hosted regression passed. The initial public pilot hit an Actions PR-policy denial, then the retry succeeded and was merged. The founder-authorized direct-mode live pilot also passed, including signed managed writes to remote main and source preservation. See [current pilot evidence](pilot.md#resumption-and-standing-authorization--2026-12-12-utc). The public foundational integration is operational; full production readiness remains withheld.

## Repository and evidence

[sonomaserena/universal-document-bridge](https://github.com/sonomaserena/universal-document-bridge/tree/work) started clean on work at 8d14307c9d273416294d8e05903f805ddfbffe04, matching public main with only a README. No project license or earlier implementation. [Baseline and architecture](baseline.md) records observed governance, toolchain, permission gaps and plugin decisions. The attachment is preserved byte-for-byte at [specification.md](specification.md). The [ledger](traceability.md) joins stable IDs to paths and acceptance cases. See [test evidence](test-evidence.md) for exact commands, fixtures, timings, initial failures, corrections and skipped cases.

| Gate and changed paths | Observed evidence | Status |
|---|---|---|
| M0 · UDB-01, 20 · AGENTS.md, .gitignore, docs/specification.md, baseline.md, traceability.md | f618b47, checkout inspection and SHA-256 comparison | passed |
| M1 · UDB-02–05, 08, 13, 17 · udb, src/udb core, profiles/, config and report schemas, dependency-lock/, examples/.udb.yml, tests/core.md, golden.md, support.py, test_core.py, docs/profile.md | a792f52, real isolated Pandoc and parser checks, six test groups | passed locally |
| M2 · UDB-06, 07, 09, 15 · src/udb/plan.py, bundle.py, cli.py, schemas/, tests/test_lifecycle.py, docs/lifecycle.md | b1c0c5f, six lifecycle groups with Git, CLI and temporary staging | passed locally |
| M3 · UDB-01, 10–15, 17–20 · action.yml, src/udb/automation.py and sync.py, integration updates to core, .github/workflows/, tests/test_sync.py, test_workflow.py, benchmark.py, examples/caller-workflow.yml | Action E, workflow W and central CI below. Live public caller PR retry merged; read-only check and no-op repeat passed. Separate direct-mode automatic signed commit passed. Additional simulations cover conflicts and policy failures. | public foundational live gate passed; other modes pending |
| M3 documentation · README.md, CHANGELOG.md, docs/configuration.md, security.md, onboarding.md, user-guide.md, operations.md, compatibility.md, test-evidence.md, implementation-report.md and updated ledger | Manual, CLI and recovery instructions reviewed against candidate. Original pilot rendering verified by Codex; direct source/output raw content verified by continuation. | available |
| M4 · UDB-16 | All four artifact-only adapters generated candidates, GFM expected rejection/positive passed, EPUBCheck clean for three fixtures, representative visual/repeat/security evidence and reusable workflow implemented. [M4 evidence](publishing.md). | central qualification passed within tested scope; live and broader acceptance open |
| M5 · UDB-12, 14–20 | Live candidate rollback, migration, disconnection and reconnect passed; 30 rc.3 tests, all-five regression, hosted benchmark, A19 negative pairing and scoped manual restore passed. | partial; required compatibility and release gates remain |

The remote Git API returned matching blobs for action.yml at E `740c53616ded2d488e9bd2d2da1ec203c14c9770` and .github/workflows/bridge.yml at W `642005734e703f1e908ff1a64c900cd8b6069b59`. Both caller templates pin W. These are 0.1.0-rc.2 pilot references. The historical [M3 hosted regression](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48937199316) passed 17 tests in 13.037 seconds, including the paired PR template. The central [Actions job](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48930032193/job/150489760391) at d1eaefca3a9cd82ce9c122f12653323850dff984 completed successfully. Its decoded log records **16 tests in 14.403 seconds, OK**. The job verified installation from the hash lock, image pull and regression on ubuntu-24.04. Cross-repository evidence comes from the separate [Where Stars Hatch trial](pilot.md).

## Decisions and limits

- Use explicit source roots and fail closed on unsupported semantics. The profile documents warnings and the constrained CSL JSON mapping. Plugin materials were unavailable. No independent GitHub UI or complete plugin conformance claim.
- Read Git objects and exchange canonical JSON with base64 payloads instead of extracting archives. Trust the build digest separately. Use GitHub's expectedHeadOid commit mutation for atomic synchronization. A stale race stops with a diagnostic and requires a fresh dispatch. Automatic recomputation is deferred. The PR path uses a reserved branch and needs governance and bot-signature validation on a real caller. Inspect superseded or interrupted proposals manually.
- Local trust requires an independently verified manifest hash. Online verification requires a GitHub-signed Actions identity and matching trailer. Other write workflows must be trusted. The build checks history with read access and isolates conversion. The sync job inherits a scoped caller grant. The [security guide](security.md) details the boundary and one-day intermediate retention.
- Central and prospective caller Actions settings returned HTTP 403. Account quotas and actual charge amounts are unknown. Costs are bounded by event-driven execution, job and file limits, short retention and no optional toolchains. Cold runner throughput and larger workloads remain unmeasured.
- The owner initially authorized Where Stars Hatch as a PR-only pilot (historical); later explicitly authorized routine direct synchronization. See the dated resumption in pilot.md. Its maintainer setup added the caller workflow, config and synthetic source. A separate maintenance commit scoped the events and recorded the new ref under caller governance. Both input and output roots are bound to a reviewed config digest. UDB never approved or merged a PR itself. The resumed direct-mode integration did not change repository-wide permissions or trigger an unrelated deployment. Read the [pilot record](pilot.md) for paths, signatures, checks and unresolved policy requirements.

## Capability status

| Capability | Verdict |
|---|---|
| Local Pandoc to GFM profile, inventory, staged verification and dry run | Locally and centrally regression-tested within [documented limits](compatibility.md) |
| Hosted central CI | Live verified |
| Public caller PR conversion and signed branch | Live verified: initial denial, successful retry, merged PR #8 and no-op repeat. |
| Public caller direct synchronization | Live verified: automatic run 48939407539, signed two-path commit on main, unchanged source and no bot loop. |
| Real fork and protected branch PR | Unverified. Private direct caller and fresh no-op verified in disposable pilot; no full production claim. |
| DOCX, HTML, EPUB, PDF | Hosted candidate generation, representative native checks and source integrity passed. EPUBCheck clean; DOCX, HTML and EPUB byte-identical repeats; PDF text/render equivalent, bytes differ. Review-required candidates. |
| Optional publishing caller and partial recovery | Reusable read-only workflow, private live caller and controlled live upload failure/recovery passed. No actual service outage induced. |
| Production release and migration | Candidate pin migration/rollback and disconnection/reconnect live verified; full release gated. |

Start with [onboarding](onboarding.md) and the [user manual](user-guide.md). For recovery, upgrade, rollback or disconnection use [operations](operations.md).

## Current candidate checkpoint

Central core [23-test run](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48948728571) and [all-five publishing regression](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48948728605) passed at engine E 679e31d32caf83bf9d58ce0d799d0eee2b2e94aa. Candidate workflow W 702dab463888cb36a011fdfdbf951f77af326e7a and [paired caller example](examples/publishing/README.md) are on work only. The [publishing evidence](publishing.md#qualification-continuation--2026-12-12-utc) distinguishes expected safe GFM rejection from successful rich candidates, visual layout limitations, reproducibility results, simulated recovery and unperformed live checks. No production release or live upgrade performed.

For targeted continuation, failed attempts and unresolved gates, see the [engineering handoff and escalation log](engineering-handoff.md).

## Authorized private caller checkpoint

[Private caller run 48951193591](https://github.com/sonomaserena/udb-integration-test/actions/runs/48951193591) passed the pinned candidate's direct GFM sync and read-only optional publishing upload; source and unrelated files unchanged, signed two-path commit, no loop, all four artifact checksums verified. H-001 and private direct A19 pass within tested scope. A22 controlled upload-action failure/recovery passed; live protected/fork and migration/rollback/disconnect gates remain open. See [handoff ledger](engineering-handoff.md#private-live-caller--2026-12-12-utc).


### Controlled live A22 recovery passed — 2026-12-12 UTC

[Recovery run 48952022228](https://github.com/sonomaserena/udb-integration-test/actions/runs/48952022228) completed successfully after restoring the original pinned workflow. GFM build passed, transfer and synchronize skipped, optional publishing succeeded. Remote main remains bb229b8907a5e3b3f0690c3ef1a521cf0957921c, direct child of the successful signed pre-failure GFM commit 82cb7a8. The only restoration changes are original workflow restored and test-only workflow removed. Both source and generated GFM blobs, manifest blob 4beb0ccedf5ae63c354b3f2044cc9d176f0bb358, README and configuration unchanged. Downloaded artifact 16607218912 (75,380 bytes), verified source revision bb229b8, eight review_required entries and every output SHA-256 independently. No recursive bot push runs. A22 passes for a controlled actual upload-action error induced by a single-path alteration in a disposable local copy, with the original immutable workflow restored for recovery. Real service outage/quota rejection not induced or claimed; no cost/permission/visibility changes. First duplicate-name fault attempt did not fail and remains recorded. H-001/H-002 and fresh no-op are complete within tested scope. Private direct A19 verified; actual protected branch and real fork validation, candidate migration/rollback/disconnect (A27), broader fidelity and final M5 release remain open. Rulesets endpoint explicitly required paid plan or public visibility; neither was authorized. Do not modify Where Stars Hatch or publish a release implicitly.

## Latest qualification verdict

[M5 qualification record](m5-qualification.md) supersedes earlier pending lifecycle statements. 27/27 core tests, all five publishing expectations and all three EPUBCheck fixtures passed. Live candidate lifecycle passed. Full production readiness remains withheld for the explicit outstanding gates listed there. No release or production caller upgrade.

## rc.3 final engineering review

Started at remote work 504e2468c1f29829fbbb4dc0360bae5191273f8e. Clean local bootstrap 8d14307 fast-forwarded before edits. [Engine](https://github.com/sonomaserena/universal-document-bridge/commit/67673c8d1f3989dacd0eade9b96ffc9a00e2d83e) → [workflow](https://github.com/sonomaserena/universal-document-bridge/commit/ce5409066c06cd66bcaa88fba0e9eaa9e305f200) → [tested package](https://github.com/sonomaserena/universal-document-bridge/commit/2673614ddc1fa60727a149415aacb44951f1aa70). Subsequent record changes are documentation only.

- UDB-01–11, 13–17. Updated dependency-lock/image, publishing-lock/pdf-image, profiles/markdown.txt, src/udb/{__init__,publishing}.py, reusable workflows, publishing CI, tests and example pins. Core and PDF now use isolated Ubuntu Pandoc 3.14. Profile 2 plus engine version invalidates previous derived state. The golden and master fixture are unchanged. Earlier pins remain immutable. Generated media, hyperlink, navigation and accessibility checks are described in [publishing](publishing.md#rc3-evidence).
- UDB-12–15, 17–20. A19 tested under both visibility conditions. A27 live scoped restore and migration check passed. See [M5 evidence](m5-qualification.md#final-rc3-assessment--2026-12-12-utc) for live run links, performance, exact limitations and earlier evidence. CI ran PYTHONPATH=src python -m unittest discover -s tests -v (30/30), PYTHONPATH=src python tests/benchmark.py and tests/publishing_regression.py for gfm, docx, html, epub and pdf, plus Poppler and pinned EPUBCheck.
- [Security review](qualification-audit.md) found an EOL core image and critical findings at baseline. Updated images have no critical findings and one distinct high advisory. No matching locked Python advisories observed. Distribution rights, security disposition, quotas, release approval and new-pin write evidence remain open.

**Verdict.** Hold production. Recommend a scoped 0.1.0 direct GFM release only after the [promotion and adoption sequence](release-candidate.md). A16 and A18 remain blocked for full scope. No specific Claude Code or ChatGPT implementation dependency. Further qualification needs approved platform conditions and engineering verification. [Traceability](traceability.md) records acceptance limits.

## rc.3 exact-pin write qualification

Owner selected proprietary ownership and authorized disposable public direct GFM rehearsal. [Write 48958612412](https://github.com/sonomaserena/udb-integration-test/actions/runs/48958612412), [clean repeat 48958749415](https://github.com/sonomaserena/udb-integration-test/actions/runs/48958749415) and [rollback 48958808058](https://github.com/sonomaserena/udb-integration-test/actions/runs/48958808058) passed. Forward migration passed both jobs, signed bot ebd04823ad8d268178db0224832950405f9eb772 changed only manifest, restored exact rc.3 manifest blob and all six document blobs. Caller remains on exact rc.3 workflow. See [release candidate](release-candidate.md) for exact evidence and prepared scoped stable sequence. Release still withheld.

## Security patch qualification

Owner selected patch before release. [Security audit checkpoint](qualification-audit.md#patch-first-qualification-checkpoint--2026-12-12-utc) records patch source 81e363a, 33/33 hosted core tests, five passing target expectations, and three clean EPUBCheck cases. Independent scanner runs failed before any job started; no refreshed vulnerability count claimed. No new release pins, deployment or caller upgrades.
