# 0.1.0-rc.3 · unreleased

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
