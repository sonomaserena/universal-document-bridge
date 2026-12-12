First stable release of Universal Document Bridge, scoped to founder-operated public repositories that sync Pandoc Markdown to GitHub-readable Markdown.

## Pins

| | SHA |
|---|---|
| Reusable workflow (use this) | `2ee0a9ba1f7792a44cf346b0c849933c274b14da` |
| Engine and action | `32d13a910c55c00fca81f82e8fe9d089296e1d9f` |
| Caller templates | `d1db165a0067c7ee7a212f64e67e8344ba890d5e` |

```yaml
uses: sonomaserena/universal-document-bridge/.github/workflows/bridge.yml@2ee0a9ba1f7792a44cf346b0c849933c274b14da
```

## What's new since rc.3

- **Patched glibc.** The corrected Ubuntu 2.39-0ubuntu8.13 libc6/libc-bin pair is fetched by locked SHA-256 and applied on the runner to the unchanged Pandoc 3.14 Ubuntu bases. Wrong checksums or missing packages fail closed, and conversion never falls back to the unpatched image. No image is published.
- **Independent scan.** Trivy 0.77.0 on both patched images: CVE-2026-136270 absent, 0 critical and 0 high in each (core 113 medium, 15 low; PDF 133 medium, 25 low).

## Evidence on these exact pins

Core regression 33/33; all five publishing targets with three clean EPUBCheck fixtures; live public rehearsal of upgrade, clean repeat, rollback to rc.3 and forward migration, each write a GitHub-signed manifest-only commit with sources unchanged. Links in the [release record](https://github.com/sonomaserena/universal-document-bridge/blob/16f74d23ad4aa7e4a5aef3bee70eee8d4722dc62/docs/release-candidate.md#010--released-2026-12-12).

## Scope

Public, unprotected default branches; direct GFM; trusted push and dispatch triggers only, no pull_request triggers; reviewed config SHA-256; standard hosted ubuntu-24.04 runner.

**Excluded:** private-repository writes, protected branches, external forks and PR mode. Optional DOCX, HTML, EPUB and PDF publishing is artifact-only and needs review.

## Upgrade and rollback

Point both `uses` lines at the workflow SHA above and keep `config_sha256`. Expect one signed manifest-only commit, then clean repeats. To roll back, restore the previous workflow SHA and config together; the next run writes a signed manifest-only commit. Existing callers keep their pins until you upgrade them.

## Known limits

The scan covers OS packages only, not compiled Haskell dependencies, TeX Live, fonts, Action bundles or EPUBCheck's JARs. Medium and low OS findings remain. Runner-local patching needs the locked Ubuntu packages to stay downloadable; if they vanish, conversion fails closed. Proprietary ownership with third-party license compliance.
