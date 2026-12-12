# Where Stars Hatch · M3 evidence

## Scope and preflight

On 2026-12-12 the owner authorized a PR-only public pilot. Initial remote main was 3df9cd125c771e1fa0c3615a6c7b76d6cbc0e8b6. Read the current AGENTS.md, deployment workflows and branch register. Full-history checks with `python3 governance/check.py` passed for the 35 existing non-main refs. Main reported unprotected and the repository ruleset API returned an empty array. The workflow-permissions API returned 403. The two existing deployment workflows monitor paths outside the pilot.

[Onboarding commit](https://github.com/sonomaserena/where-stars-hatch/commit/3e3d59642dade209dda1cb79dc6445a6ee3b6bda) added only .udb.yml, .github/workflows/udb.yml and docs/source/bridge/start.markdown. Maintainer setup followed the repository's main-branch convention. The automation strategy is pull_request, scoped to docs/source/bridge/**/*.markdown with retention. Only docs/published/bridge/*.md and .udb/manifest.json were planned. The config SHA-256 pinned independently in both jobs was 7cf9df8732560baad52c180170b5e630b5a2242fa52790da52dca406e8f4676e. GitHub confirmed the workflow reference `642005734e703f1e908ff1a64c900cd8b6069b59` and the hosted log showed action `740c53616ded2d488e9bd2d2da1ec203c14c9770`. Remote action and workflow blob IDs matched local Git objects. The [central regression](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48936745781) passed 16 tests in 12.881 seconds.

## Initial attempt

[Run 48936815367](https://github.com/sonomaserena/where-stars-hatch/actions/runs/48936815367) started on the onboarding push. From start to completion it took 88 seconds. Conversion with contents read succeeded. Artifact 16601230435 was 2,580 bytes and its SHA-256 matched the independently generated local bundle. The synchronization job had contents write and pull-requests write. It verified the artifact and generated a [signed bot commit](https://github.com/sonomaserena/where-stars-hatch/commit/7f43ec6275c980b38598c469badcb820ac2795f0) on `udb/sync-3e3d59642dad-4632c6d9899c`. The subsequent PR creation failed with ACCESS_DENIED. GitHub's Actions policy refused the operation even with those job grants. The run is a failure. The branch is review evidence. It was neither merged nor deleted.

| Item | Observed SHA-256 |
|---|---|
| Source before and after | c24eb8d246d9f9fad4fe2be8530d4e5cf40ea5eed76fcd028a15285bf7a140c6 |
| Reading copy | 64838b14ab609dbc96354700d9c55bbb550a72849e8247f606cf7e5de7ac6561 |
| Manifest | 41d28a49b71f8aa68d68cddfd8a0d18023bc5229be1e4bc06cad2118a5629fa8 |
| Bundle | 69a1502b3212ebd9f4a57ef94b85df8676d3ec4c4848f6ae9b2ccba599862b36 |

## Follow-up and retry boundary

The [maintainer follow-up](https://github.com/sonomaserena/where-stars-hatch/commit/8225593ed9854a179f71fbd3cd465a8773737ded) recorded the retained branch in the caller's required governance register and scoped push and PR events to the pilot. PR checks also cover the caller workflow. The generated commit itself touched only the two approved paths. Both deployment workflows remained byte-identical. Actionlint passed. The GitHub run query for the follow-up returned zero runs. `python3 governance/check.py --verify 8225593ed9854a179f71fbd3cd465a8773737ded` confirmed all 36 non-main heads, the register, instruction pointers and remote ancestry.

This pilot uses path filters because the game repository has unrelated deployment activity and a finite, self-contained input set. A fresh workflow dispatch on main performs a complete reconciliation after a workflow-only update or if GitHub omits a path-filtered event. Review the filters alongside any future resource changes. A fresh local plan after the maintainer follow-up still proposed exactly the two generated paths, with the same canonical hash. Preserve the failed run's evidence branch. Wait for the owner's PR permission confirmation before dispatching a fresh attempt on current main.

## Observed checks

- `git diff --name-only 3e3d596 7f43ec6` returned exactly .udb/manifest.json and docs/published/bridge/start.md. Both matched the preview. GitHub reported valid signature, author github-actions[bot], correct parent and plan/manifest trailers. GitHub HTML rendering of the generated file included the two headings, matching anchor, three checkboxes and footnotes.
- `gh api repos/sonomaserena/where-stars-hatch/actions/runs?head_sha=SHA` returned only UDB on the source push and zero runs on the initial bot commit. No deployment trigger matched. This only tests workflow routing. No game, Studio or deployment code was run for the pilot.
- A read-only call to the actual publish head guard using the generated tip as the expected default head and an empty change set returned STALE_HEAD against GitHub. No write was attempted. The concurrent race is tested separately in tests/test_sync.py.
- `python3 /workspace/work/verify_live.py 7f43ec6275c980b38598c469badcb820ac2795f0` and `python3 /workspace/work/lifecycle_live.py 7f43ec6275c980b38598c469badcb820ac2795f0` used temporary local verification scripts. With the verified manifest and Git objects, check --require-clean reported zero conversions, zero changes and stable HEAD. Renaming the source in a disposable snapshot planned only the new derivative and manifest. Removing it retained the old output with RETAINED_ORPHAN and a manifest-only change. Editing that derivative blocked with OUTPUT_EDITED and preserved the edited bytes. No live source was renamed or deleted.
- A public caller can fetch this public distribution. Private callers, real fork submissions, live protected branches and direct mode were outside the authorized pilot. The central suite covers synthetic fork denial, stale base, path controls, ownership and resource limits. See [case evidence](test-evidence.md).
