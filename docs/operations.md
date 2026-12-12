# Operations and recovery

For a failed run preserve the source and last successful commit. The copy may be stale. Read the caller summary, source SHA and diagnostic, correct the cause, then dispatch the current approved branch. Do not blindly repeat security or fidelity errors.

| Code | Recovery |
|---|---|
| CONFIG_INVALID, SOURCE_DIALECT_UNDECLARED | Review the field against schema v1. Declare a separate Pandoc root or exclude mixed files. Dialect validation currently returns CONFIG_INVALID. |
| PATH_UNSAFE | Inspect normalized paths, symlinks, file types, remote images and staging membership. |
| OUTPUT_COLLISION | Pick an empty root. Never infer ownership from equal content. |
| OUTPUT_EDITED | Compare changes with the original. Port wanted edits into the source. Review recovery of the last owned bytes before restoration. |
| OUTPUT_MISSING | Verify the planned restoration from an eligible source. |
| RETAINED_ORPHAN, PRUNE_VERIFIED | Review old mappings and policy. Do not delete manually authored neighbors. |
| MANIFEST_UNTRUSTED | Inspect Git history, signing identity and recorded SHA-256. Authorize reconstruction only after a path-by-path audit. |
| LOSS_MATERIAL, PRESENTATION | Review the profile and source structure. Ask for editorial assistance if intent is ambiguous. |
| LINK_UNRESOLVED | Commit the missing asset, repair the link or correct a heading fragment. |
| STALE_HEAD | Start a new dispatch for current HEAD. Concurrent updates cannot be force-pushed. |
| ACCESS_DENIED | Check sharing, token grant, signed history and protection. Review an interrupted reserved PR branch. Never bypass rules. |
| RESOURCE_LIMIT | Split a large batch, remove oversized inputs or request a reviewed budget change. |
| TOOLCHAIN_UNAVAILABLE | Verify locked dependencies, CLI access, Docker socket and image. |
| PUBLISH_PARTIAL | Optional artifact failure can occur after successful GFM sync. Preserve the signed GFM commit, correct upload/conversion cause, rerun current approved head. |

## Upgrade

Use SemVer for engine releases and track schema versions independently. No preceding production schema exists. Block unknown versions. Review the changelog, advisory and license status, golden changes, deployment triggers, artifact retention and the engine-to-workflow mapping. Update both caller references together. Run check mode and inspect the proposed manifest and links. Merge through existing review. Pin updates are explicit. No central scan or automatic rollout.

Copy this instruction into the selected caller session.

> Inspect this repository's governance and current Bridge pin. Verify the proposed immutable workflow and engine, check schema compatibility, prepare the smallest pin update, compare a dry run and source hashes, and follow repository review rules. Report the exact evidence and any permission or migration decision. Keep the prior pin and manifest available for rollback.

## Rollback and disconnection

Disable the caller workflow through normal review. Check intervening changes. Prefer restoring the prior compatible workflow pin and matching configuration together, allowing the trusted engine to reconcile current canonical sources and sign the refreshed manifest. This procedure was live verified between the two schema-v1 candidates. If content must be reverted, review intervening changes and revert only the managed output and manifest as a unit under explicit authority. A manually changed manifest is deliberately untrusted; do not bypass history checks. Stop for an audited ownership recovery before resuming; see the scoped live procedure below. Never reset or force-push. For disconnection, remove the caller workflow and retain generated files and manifest as historical copies. Reconnect only after reviewing ownership and versions. If cleanup is requested, preview exact unchanged verified paths and obtain separate deletion authority. Do not revoke shared access globally.

See [M5 qualification](m5-qualification.md) for observed pin rollback and migration, disconnection, stale output behavior and successful reconnection. No prior production release exists. Keep the exact config digest and all workflow pins together; optional formats must be disabled in configuration when reverting to the older GFM-only engine.

## Manual ownership recovery

For schema v1, prefer signed reconciliation after restoring compatible pins. A manual revert of both manifest and derivative leaves untrusted history, even when bytes match. Stop writes and retain the diagnostic. The [tested recovery](https://github.com/sonomaserena/udb-integration-test/actions/runs/48956402046) used a one-shot audited procedure on a disposable branch. No general override exists.

1. Independently verify the last known good GitHub-signed Actions commit, workflow run, manifest trailer SHA-256, parent, tree, approved roots and each source, dependency and output hash. Inspect intervening commits and the complete diff. Stop on unrelated changes, edits, uncertain ownership, schema mismatch or missing evidence.
2. Only with explicit recovery authority and normal branch governance, bind the exact approved branch and reverted head, known-good SHA, paths and expected hashes. Restore only the reviewed manifest and affected managed bytes from that signed revision in one GitHub Actions commit using expectedHeadOid. The last line must be UDB-Manifest followed by a colon, space and the verified SHA-256. No caller code, free-form inputs, forced updates, blanket adoption or inferred trust. If protection prevents that workflow, keep writes stopped.
3. Verify GitHub signature, changed path inventory, source identity, complete tree and manifest history independently. Run check first. Reconcile current canonical inputs only via approved normal synchronization. Verify no further commit on repeat. See [the exact recovery record](engineering-handoff.md#m5-final-pass--2026-12-12-utc).
