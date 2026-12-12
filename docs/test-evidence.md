# Acceptance evidence · 2026-12-12

Use the [requirement ledger](traceability.md) for UDB IDs and [§21](specification.md#21-testing-architecture-and-acceptance-matrix) for expected outcomes. Tests below refer to the synthetic fixtures in tests/ and temporary Git repositories. Local versions were Python 3.12.14, Pandoc 3.6.4 and Docker 29.9.2. The candidate pins are in [the changelog](../CHANGELOG.md). Results are scoped to the indicated checks.

## Commands and observed runs

- M0 inspection is recorded in [baseline](baseline.md). The input and preserved file matched SHA-256.
- M1 ran `PYTHONPATH=src python3 -m unittest discover -s tests -v` at the core checkpoint. Six tests passed in 31.786 seconds. The first fixture incorrectly used escaped text for PNG bytes and a source-relative golden image URL. A real PNG and the correct derivative-relative URL fixed the fixtures. Doctor, validate-config, build and check were also exercised on a disposable committed guide.
- M2 ran `PYTHONPATH=src python3 -m unittest discover -s tests -v -p test_lifecycle.py`. Six tests passed in 57.374 seconds. The staged CLI test includes plan, build, verify and reconcile --dry-run.
- M3 ran `PYTHONPATH=src python3 -m unittest discover -s tests -v`. Fifteen tests passed in 97.406 seconds with real container calls and simulated GitHub responses. `PYTHONPATH=src python3 -m unittest discover -s tests -v -p test_workflow.py` then passed the additional workflow test in 0.012 seconds.
- `actionlint -no-color .github/workflows/bridge.yml .github/workflows/ci.yml examples/caller-workflow.yml` passed with v1.7.12 after correcting a YAML scalar in CI. `ruff check --isolated --select F,I src tests` passed at E. `git diff --check` passed on the working changes.
- `PYTHONPATH=src python3 tests/benchmark.py` measured one document (337 input bytes, 1,904 bundle bytes, 3.86 s) and ten documents (45,337 input bytes, 69,463 bundle bytes, 37.31 s). These measure warm local core processing, excluding package acquisition, GitHub scheduling and upload. The image list reported 248 MB disk usage.
- Hosted central regression at d1eaefca3a9cd82ce9c122f12653323850dff984 is tracked in the [implementation report](implementation-report.md). No separate caller execution is implied.

The updated [public pilot record](pilot.md) supplements the earlier synthetic tests. The [central CI run](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48937199316) at 0284d7e passed all 17 tests in 13.037 seconds. The additional test verifies both caller policies and their exact configuration pins.

## Cases

| Case | Fixture and observed result | Status |
|---|---|---|
| A01 | Actual clean checkout, remote and governance inspected. README was the sole baseline path. | passed |
| A02 | Core selection excluded README and draft. Invalid keys, tags and duplicates rejected. | passed |
| A03 | Core golden retained nested task, emphasis, first and final paragraphs. Source SHA-256 equal. | passed |
| A04 | Math, note and code matched. Canary absent. Definition list and incompatible ID blocked. | passed locally |
| A05 | Table and resolved key preserved. Spanning table and unresolved key blocked. | passed locally |
| A06 | Two real conversions equal golden. Two full candidate encodings equal including manifest. | passed |
| A07 | PNG and mapped .markdown link resolved including duplicate anchor. Renamed target invalidated old link. | passed locally |
| A08 | Broken fragment and missing image blocked. External URL preserved. | passed locally |
| A09 | Identical and different unmanaged destinations both blocked. | passed |
| A10 | Edited output and untrusted manifest blocked. Manual bytes preserved. | passed |
| A11 | Synthetic rename retained orphan then approved fixture prune removed only verified paths. | passed |
| A12 | Missed deletion, disabled GFM and CSL JSON edit detected. Unrelated target skipped. Publishing templates deferred. | passed for core |
| A13 | Invalid version, overlap, case collision and traversal rejected. | passed |
| A14 | Same HEAD after repeat, zero conversions. Version change replanned both sources. | passed locally |
| A15 | Initial PR branch verified; later PR retry merged with no-op repeat. Founder-authorized direct-mode push run 48939407539 created only the manifest and direct-sync.md derivative on main, signed by GitHub; source blob unchanged, no bot push run. | live public direct passed |
| A16 | Event guard rejected fork, wrong dispatch and PR writes. Read-only template checked. | passed locally, live not run |
| A17 | Stale head, failed conversion, extra payload, restoration and safe fresh run checked. API race simulated. Mismatched live main check rejected. | passed locally, live not run |
| A18 | Initial live Actions PR denied; retry run 48938043456 opened PR #8 and read-only check passed. Protected-branch overlay untested. | public PR passed; protected branch pending |
| A19 | Public caller resolved pinned W and E on GitHub. Private and invalid visibility trials outstanding. | public resolution passed |
| A20 | Traversal, symlink, script, external image, duplicate and extra payload, wrong digest and other run name rejected. Container lacked network interface eth, host secret, inherited canary and Docker socket. | passed locally |
| A21 | Oversized input blocked. Expired deadline exercised termination. Canary unchanged. | passed locally |
| A22 | Partial publishing recovery depends on optional publishing. | not run |
| A23 | DOCX | not run |
| A24 | HTML | not run |
| A25 | EPUB | not run |
| A26 | PDF | not run |
| A27 | Parsed actual W pin, committed example workflow in a disposable repo, used git revert --no-edit on that fixture commit and compared source blob and clean status. Previous production release and live upgrade unavailable. | passed local onboarding portion, remainder not run |
| A28 | Gate statuses, security, measured resource use and unavailable billing and live evidence recorded. | passed for current report |

## Disposable caller trial

A local partial clone at 3df9cd125c771e1fa0c3615a6c7b76d6cbc0e8b6 used a synthetic docs/source/start.md and the example config. Ran `GIT_NO_LAZY_FETCH=1 python3 /workspace/work/pilot_check.py` in the implementation workspace. This temporary harness used git read-tree, hash-object, update-index and write-tree --missing-ok to preserve unrelated paths. A first write-tree attempted to fetch unrelated blobs and was stopped. The successful run used the CLI plan, build, verify and check --require-clean sequence in [configuration](configuration.md). Only .udb/manifest.json and docs/published/start.md changed between local source and result. Source blob identity matched. Build took 5.58 seconds, bundle 1,808 bytes, verify 0.13 seconds, clean repeat 0.14 seconds and zero conversions. Local disposable commits 9ffbb50a07afba83953c5715abbce3c85dba5c82 and d7a329d6dffdecb1fd58edbf51f4403f13b35a20 are not remote run identifiers.

## Resumed public pilot evidence

See [dated continuation](pilot.md#resumption-and-standing-authorization--2026-12-12-utc) for the successful PR retry, no-op and direct-mode live run, verified GitHub commit metadata, scope diff, and source blob identities. Central regression remains the observed 17-test run; no redundant full suite was run for the documentation/configuration-only continuation. Fresh direct-mode dispatch, live fork, private caller and protected-branch validation remain pending.

## M4 qualification continuation

See [publishing evidence](publishing.md#qualification-continuation--2026-12-12-utc) for current A22–A26 status. Core run 48948728571 passed 23 tests, and M4 run 48948728605 passed five target expectations and three EPUBCheck checks. A22 simulated target recovery passed; real live upload-failure/recovery remains not run. A23–A26 have representative native, content, repeat and layout/conformance evidence with documented limitations. A27 live migration/rollback/disconnect and remaining M5 gates are not run. This does not retroactively change earlier historical results.


### Controlled live A22 recovery passed — 2026-12-12 UTC

[Recovery run 48952022228](https://github.com/sonomaserena/udb-integration-test/actions/runs/48952022228) completed successfully after restoring the original pinned workflow. GFM build passed, transfer and synchronize skipped, optional publishing succeeded. Remote main remains bb229b8907a5e3b3f0690c3ef1a521cf0957921c, direct child of the successful signed pre-failure GFM commit 82cb7a8. The only restoration changes are original workflow restored and test-only workflow removed. Both source and generated GFM blobs, manifest blob 4beb0ccedf5ae63c354b3f2044cc9d176f0bb358, README and configuration unchanged. Downloaded artifact 16607218912 (75,380 bytes), verified source revision bb229b8, eight review_required entries and every output SHA-256 independently. No recursive bot push runs. A22 passes for a controlled actual upload-action error induced by a single-path alteration in a disposable local copy, with the original immutable workflow restored for recovery. Real service outage/quota rejection not induced or claimed; no cost/permission/visibility changes. First duplicate-name fault attempt did not fail and remains recorded. H-001/H-002 and fresh no-op are complete within tested scope. Private direct A19 verified; actual protected branch and real fork validation, candidate migration/rollback/disconnect (A27), broader fidelity and final M5 release remain open. Rulesets endpoint explicitly required paid plan or public visibility; neither was authorized. Do not modify Where Stars Hatch or publish a release implicitly.

## Latest M5 qualification evidence

[Current M5 record](m5-qualification.md) supersedes earlier pending A19/A22/A27 entries: private direct and optional publishing verified; controlled A22 upload-action failure/recovery passed; candidate pin rollback, migration, disconnect/edit/reconnect verified. A27 manual manifest reconstruction and prior production release migration unverified. A16 actual fork, A18 protected branch and A19 invalid visibility pairing remain not run. Final core run 48953107889: 27 tests passed in 18.083s, warm benchmark 0.49s (1 document) / 5.05s (10 documents). Publishing run 48953107874: all five expectations and three clean EPUBCheck fixtures. A28 records limits and withheld release verdict. Earlier results remain historical.
