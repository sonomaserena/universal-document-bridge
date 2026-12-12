# Connect a repository

Use this as the pilot procedure. Production rollout depends on the [evidence report](implementation-report.md).

1. Inspect current main, governance, branches, pending changes, access, Actions policies, spending limits, required checks and downstream triggers. Review the audience for artifacts. Public callers require an accessible public distribution. Check private sharing separately. Collect an inventory of explicit Pandoc Markdown roots and existing derivatives. Stay outside authored and deployment paths.
2. Start in an empty directory pair such as docs/source and docs/published. Use [the example](../examples/.udb.yml). The default retain policy keeps verified orphaned files. Never select the whole repository. For manual outputs, record old paths, hashes, mappings, differences and provenance. Obtain explicit adoption authority or use a fresh root.
3. Verify central workflow `c11ad3cf121d2761e11b8b9283901926441014ab` and engine `3191b5ad305547e9d2e63a46581cfdfc15e155ea` by full SHA. These are pilot candidates. Read [security](security.md). Test a synthetic source in an isolated local snapshot using [the CLI](configuration.md). Check every planned path and source hash.
4. Adapt [caller workflow](../examples/caller-workflow.yml) to the default branch. Install it as .github/workflows/udb.yml with .udb.yml in the caller root only within approved scope. For read-only trials use mode check, sync_strategy artifact_only and contents read for every call. For trusted direct sync authorize contents write only on the sync job. For PR mode select pull_request in both files and add pull-requests write to that job. Verify label, check and merge policy first. Keep the same concurrency group per caller branch.
5. Observe the automatic run in the caller. Inspect the exact commit or PR, manifest SHA-256 and source hash. Open the GFM page and test rendering and links. Dispatch a fresh run on the default branch. Confirm zero conversions and no further commit. Test changes and recovery in approved scope. Preserve run URLs, versions and any skipped cases. Check the permission summary in Set up job. If unavailable, leave that mode pending.

## Copy-ready onboarding request

```text
Connect this repository to my Universal Document Bridge (UDB), maintained at
https://github.com/sonomaserena/universal-document-bridge.

Use the current verified UDB release documentation and master engineering
specification. Inspect this repository's governing instructions, worktree,
default branch, visibility, existing workflows, branch rules, document layout,
Markdown dialects, existing outputs, access and available permissions first.
Do not assume all .md files are Pandoc sources or modify existing authored
README, AGENTS, or governance files implicitly.

Identify canonical Pandoc source roots and safe, nonoverlapping derivative
locations. Prefer existing conventions or a new empty managed output directory.
Use only a verified immutable UDB workflow release and the minimum local
configuration. Do not copy or rebuild the conversion engine. Verify visibility
compatibility and that central distribution can actually be fetched.

Prepare a read-only initial inventory and reconciliation plan. Use GFM committed
outputs as the normal objective. Use trusted direct synchronization only if
permitted; otherwise propose governed PR mode, or report artifact-only/check-only
as a limited fallback. Preserve all source bytes. Keep optional publishing formats
disabled unless requested or already approved. Never adopt, overwrite or delete
unmanaged documents. Identify the exact managed-output deletion policy; obtain
approval before enabling pruning if not previously authorized for this repo.

Within my authorized repository-write scope, add the minimal config and pinned
caller workflow, validate configuration and tests, and follow this repository's
branch/PR governance. Do not change visibility, access policies, credentials,
billing settings, branch protections, external publishing or other repositories
without my separate approval. Stop only the affected operation when blocked;
complete safe independent work and provide the smallest actionable decision.

Verify an actual authorized workflow run when possible, including source hashes,
GFM output, correct ownership, permissions and a no-op repeat. If live validation
or writes are unavailable, report the precise blocker and leave the integration
status pending rather than claiming success.

Report the repository and release pin, changed files, canonical source/output
locations, sync strategy, test/run evidence, outstanding limitations, and a short
plain-language explanation of what I do next. Routine future source commits
should require no manual conversion requests.
```
