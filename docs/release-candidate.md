# Release record

## 0.1.0 · released 2026-12-12

Owner authorized completion and release on 2026-12-12 after the patch-first gate. Qualified and integrated on main. The `v0.1.0` tag and [release page](https://github.com/sonomaserena/universal-document-bridge/releases/tag/v0.1.0) were published by the owner on 2026-12-12 from the prepared [notes](release-notes-0.1.0.md), tag at `0538bf0`; this session could not create tags or releases.

| Pin | Value |
|---|---|
| Engine and action E | `32d13a910c55c00fca81f82e8fe9d089296e1d9f` |
| Reusable workflows W | `2ee0a9ba1f7792a44cf346b0c849933c274b14da` |
| Caller templates and release checks | `d1db165a0067c7ee7a212f64e67e8344ba890d5e` |
| Runtime | Pandoc 3.14 Ubuntu bases unchanged by digest, patched on the runner with libc6/libc-bin 2.39-0ubuntu8.13 from [glibc-patch.json](../dependency-lock/glibc-patch.json) |
| Interfaces | CPython 3.12.14, GitHub.com ubuntu-24.04 x86-64, GFM profile 2, config/plan/bundle/report/manifest v1 |

**Evidence on these exact pins.** [Core 33/33](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48960703461). [Five targets and three clean EPUBCheck fixtures](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48960703447). [Independent scan](https://github.com/sonomaserena/universal-document-bridge/actions/runs/48960566185): CVE-2026-136270 absent, core 0 critical, 0 high, 113 medium, 15 low; PDF 0 critical, 0 high, 133 medium, 25 low. Live public rehearsal in the disposable caller: [upgrade](https://github.com/sonomaserena/udb-integration-test/actions/runs/48960950125) produced signed manifest-only `115a1b8` (engine 0.1.0, sources and outputs unchanged); [clean repeat](https://github.com/sonomaserena/udb-integration-test/actions/runs/48961091652) skipped transfer and synchronization with main unchanged; [rollback to rc.3](https://github.com/sonomaserena/udb-integration-test/actions/runs/48961174946) produced signed manifest-only `525020f` restoring rc.3 manifest digest 1c1a2187…; [forward migration](https://github.com/sonomaserena/udb-integration-test/actions/runs/48961287636) produced signed manifest-only `3a0ff81`, byte-identical in manifest and every document to the first stable write.

**Scope.** Founder-operated, public, unprotected default branches; direct GFM; trusted push and dispatch triggers only, no pull_request triggers; reviewed config SHA-256; standard hosted ubuntu-24.04 runner. **Excluded:** private-repository writes, protected branches, external forks and PR mode on these pins. Optional rich publishing is artifact-only and review-required.

**Upgrade.** Set both `uses` references to W, keep `config_sha256`, run once: expect one signed manifest-only commit, then a clean repeat. **Rollback.** Restore the previous W and config together; the next run writes a signed manifest-only commit. Where Stars Hatch was upgraded on 2026-12-12 and then aligned to this scope by removing its pull-request check (see the [handoff ledger](engineering-handoff.md#where-stars-hatch-upgraded-to-010--2026-12-12-utc)); other callers keep their pins until separately upgraded.

**Not certified.** The scan covers OS packages only, not compiled Haskell dependencies, TeX Live, fonts, Action bundles or EPUBCheck's JARs. Medium and low OS findings remain. Runner-local patching needs the locked Ubuntu packages to stay downloadable; if they disappear, conversion fails closed. Proprietary ownership with third-party compliance; no images or binaries are redistributed.

## 0.1.0-rc.3 · superseded by 0.1.0

Use the reviewed source tree and immutable GitHub workflow distribution. No new binary distribution. Review [M5](m5-qualification.md#final-rc3-assessment--2026-12-12-utc), [audit](qualification-audit.md) and [changes](../CHANGELOG.md) first.

| Pin | Value |
|---|---|
| Engine and action E | `67673c8d1f3989dacd0eade9b96ffc9a00e2d83e` |
| Reusable workflows W | `ce5409066c06cd66bcaa88fba0e9eaa9e305f200` |
| Tested source and matching caller templates | `2673614ddc1fa60727a149415aacb44951f1aa70` |
| Interfaces | CPython 3.12.14, GitHub.com ubuntu-24.04 x86-64, Pandoc 3.14, GFM profile 2, config/plan/bundle/report/manifest v1 |
| Lock inventory | [Python](../dependency-lock/requirements.txt), [core](../dependency-lock/image), [PDF](../publishing-lock/pdf-image), [EPUBCheck](../publishing-lock/epubcheck.txt), [extension snapshots](../profiles) |

The workflow commit must follow the engine commit. Use the paired templates from the tested source or later reviewed docs commit. W embeds E. E and W can contain older examples because they predate the paired template commit. The toolchain and profile changes invalidate old active entries. Expect one reviewed regeneration, possibly a manifest-only commit, followed by a clean repeat. No schema migration or automatic caller rollout.

## Promotion sequence

1. Hold at rc.3. Resolve the [mandatory scope gates](m5-qualification.md#final-rc3-assessment--2026-12-12-utc) and secure authorization for a disposable write rehearsal. Preserve previous full W, config bytes and signed manifest history. Use a synthetic source on an approved unprotected default branch. Verify the signed update contains only managed files, then a fresh clean run, rollback to the previous compatible W/config and forward reconciliation. Confirm unchanged canonical hashes. Repeat per claimed visibility or exclude it.
2. Obtain owner review of evidence, license terms, exceptions and exact proposed scope. With release authority, submit the reviewed work to main through required checks and review. Preserve E and W in reachable history. Verify the merged tree matches the qualified source, templates and locks. Tag the approved commit `v0.1.0-rc.3` as a prerelease only if authorized and include E/W, checks, exclusions and rollback instructions. No stable tag on an rc engine.
3. For a stable scoped 0.1.0, set VERSION to 0.1.0, regenerate E, pin both workflows to E, commit W, update all templates and release checks to W. Repeat advisory review, final regressions and live pin rehearsal. Obtain stable release approval for those exact SHAs, merge through review, verify the resulting tree, tag v0.1.0 and publish the approved notes. Full v1.0.0 requires all §28 gates.

## Adoption after separate caller approval

Follow [onboarding](onboarding.md). Review the caller's actual branch, triggers, artifact audience, cost, ownership and allowed roots. Use [direct configuration](../examples/.udb.yml) and [workflow](../examples/caller-workflow.yml). Set both uses references to the approved W, adapt the branch and paths, and bind all config_sha256 values to `sha256sum .udb.yml`. First run mode check with artifact_only and contents read. Inspect every planned path and hash. If approved, enable sync on trusted default-branch events alone with contents write only there. Require a signed atomic change, unchanged source and clean repeat. Restore saved config and W together on failure. Follow [ownership recovery](operations.md#manual-ownership-recovery) if history was altered. No production caller changes in this pass.

## Owner decision

[Proprietary ownership decision](ownership-and-licensing.md) recorded. No open-source grant; third-party compliance remains mandatory. Authorization covers final disposable rehearsal and preparation, not stable publication, adoption, or acceptance of residual advisory risk.

### rc.3 exact-pin public write and repeat

[Run 48958612412](https://github.com/sonomaserena/udb-integration-test/actions/runs/48958612412) passed build and direct synchronization using W ce5409066c06cd66bcaa88fba0e9eaa9e305f200 and E 67673c8d1f3989dacd0eade9b96ffc9a00e2d83e. Reviewed GFM-only config SHA-256 ce7a39cfcc7abe0b8a8cc3f737159f8a8bfd0d2718a832e370ce347aa19d5dc4; public unprotected main, trusted push/dispatch only, no PR trigger. Verified bot commit ccc9ef3c1b4bb78212d7fccfa7ad3e219ed8c9e8 signed, parent 427816e38a1dab9bfb16b7c5a4a8898f124e23e2, only .udb/manifest.json and docs/published/rc3-rehearsal.md changed. All three source blobs and old derivative blobs unchanged; new source/output blob 66735508e7133f2f57405791a5cdc96e919c6e61 identical. Manifest v1 engine 0.1.0-rc.3, profile gfm-2, SHA-256 1c1a21874053c16561aba2b2708992024918c8de3a2e6472b61a31d921db42fd. Zero bot push runs. [Repeat 48958749415](https://github.com/sonomaserena/udb-integration-test/actions/runs/48958749415) on workflow-comment-only commit 1944b8f8234e8933494867725cc40058f4d97879 passed build, skipped both transfer and synchronize; exact head unchanged. Rollback to prior GFM-only pin W 642005734e703f1e908ff1a64c900cd8b6069b59 initiated at 6df58053e6695261d48c0b7b3e6b9c1c65ebb505; [run 48958808058](https://github.com/sonomaserena/udb-integration-test/actions/runs/48958808058), build passed and synchronization still pending when recorded. No rollback outcome claimed. Caller rulesets empty, branch unprotected; Actions administration endpoints unavailable. No private rc.3 write evidence, protected/fork cases or production caller changes. Costs/allowance not independently verified.

### rc.3 rollback and forward reconciliation rehearsal

[Rollback 48958808058](https://github.com/sonomaserena/udb-integration-test/actions/runs/48958808058) passed both jobs. Verified GitHub-signed bot commit 9c22acaa0d10bce769cffb6a204720fde2069c88, parent 6df58053e6695261d48c0b7b3e6b9c1c65ebb505, changed only .udb/manifest.json. Manifest digest 1bdda30419d5ed154c9ddb31ee33997a81b33120801341f3353b6cd4450d1d1d. All three canonical and generated GFM blobs unchanged. Forward migration restored exact rc.3 workflow blob at 16b4cdeab2efcb5b482b0f96855b680dcd9fcc72; [run 48958973908](https://github.com/sonomaserena/udb-integration-test/actions/runs/48958973908). Forward migration passed both jobs, signed bot ebd04823ad8d268178db0224832950405f9eb772 changed only manifest, restored exact rc.3 manifest blob and all six document blobs. Caller remains on exact rc.3 workflow.

## Scoped stable 0.1.0 preparation — owner review required

Proposed scope: founder-operated, explicitly approved public unprotected default branches, direct GFM only, trusted push/dispatch triggers only, no pull_request or pull_request_target triggers, reviewed exact config SHA-256, standard hosted ubuntu-24.04 runner, one-day transfer artifact, deletion retain. Optional rich publishing remains review-required and is not in the initial stable scope. Private rc.3 write, protected branches and external forks are excluded. Existing public/private rc.2 evidence cannot be attributed to newer pins.

- Ownership: founder selected proprietary terms with third-party compliance; see [ownership record](ownership-and-licensing.md). No upstream redistribution; preserve notices and confirm rights before actual release.
- Residual security: Ubuntu USN-9730-1 confirms patched libc6 2.39-0ubuntu8.13; official patched image digest not yet verified. Prefer patched pins with targeted regression. If owner explicitly accepts a time-limited scoped exception, record exact advisory, affected digest, enforced controls, trusted input restriction, review/expiry and revocation criteria. No acceptance implied by proprietary choice or rehearsal authorization.
- Cost: [GitHub billing documentation](https://docs.github.com/en/actions/concepts/billing-and-usage) and [runner documentation](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job) confirm standard runners in public repositories do not consume paid compute minutes. Retain standard runners and existing short-lived transfer artifacts. Account storage, quotas, budgets and actual charges not accessible; no paid settings changes. Private caller pricing must be separately checked.
- Packaging: after security disposition, set VERSION to 0.1.0, commit immutable E, update both reusable workflows to E and commit W, update all template pins, rerun required core and publishing regressions and public direct write/no-op/rollback/forward rehearsal with exact stable pins. Do not label rc.3 as stable. Prepare notes with tested scope and exclusion list. Final owner approval required before merge/tag/release or Where Stars Hatch adoption.
- No new architecture, paid services, visibility changes, permission bypass, destructive cleanup or production caller upgrades authorized.

## Patch-first security follow-up

Founder selected patch before release. See [security qualification checkpoint](qualification-audit.md#patch-first-qualification-checkpoint--2026-12-12-utc). Patched source commit 81e363a passed 33/33 core and all five publishing expectations. Existing rc.3 W/E references above remain historical unpatched runtime pins; do not adopt them as the patched candidate. Independent scanner startup blocked; obtain actual scan evidence, then prepare stable E/W and final exact-pin live qualification. Release withheld.
