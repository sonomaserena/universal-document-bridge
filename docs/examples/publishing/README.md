# Optional publishing candidate caller

**For review and a separately authorized pilot only.** Do not install in existing callers until their upgrade and configuration have been approved and tested. The current Where Stars Hatch integration intentionally remains on the proven M3 release pin.

The paired files target a main branch with direct GFM synchronization. Copy the configuration to .udb.yml and the example workflow to .github/workflows/udb.yml only after reviewing the caller's source roots, branch governance, and artifact audience. Review exact config SHA-256 after any edit; update all three pins together. A public caller must use the accessible public engine distribution. Preserve existing authored files and source bytes.

The GFM job must complete before this example invokes the separate read-only optional publishing job against the same triggering revision. If GFM rejects a rich source, this combined workflow stops; the separately authorized artifact-only publishing workflow can instead be called independently with GFM disabled in its config. Rich candidates are not approved publication-ready derivatives.

If optional artifact upload or conversion fails after successful GFM synchronization, the run is partial and the previous Git commit remains intact. Fix the issue and dispatch current main; core reconciliation is idempotent. Earlier candidates passed private publishing, controlled upload failure and recovery, and candidate migration. rc.3 has a read-only caller check. Protected branches remain unverified. No production release claim.
