# Universal Document Bridge user manual

## Quick start

Use these steps in a repository after its integration has been verified. Check the [current pilot status](implementation-report.md) first.

1. Ask Codex to connect the repository using [the onboarding request](onboarding.md#copy-ready-onboarding-request). Agree on the writing folder and the GitHub reading folder.
2. Save Pandoc Markdown in the writing folder. In GitHub, choose **Code → docs → source → Add file → Create new file** or edit an existing source. Commit using the repository's normal branch and review process.
3. After the change reaches the default branch, look in **Actions → Universal Document Bridge** for a run matching the commit. Open its summary. A successful direct sync creates the reading copy. If the repository requires a review, open **Pull requests** and look for **[UDB] Refresh managed GFM**.
4. Open **Code → docs → published** to read the result. For example, docs/source/guide.markdown produces docs/published/guide.md. GitHub keeps the two URLs separate. Bookmark the published path. Edit only the source.

These are the expected GitHub controls for the example layout. Live UI verification is tracked separately in the report.

## Where Stars Hatch: current configuration

Direct automatic conversion is enabled and live-verified. Put canonical Pandoc Markdown (.md or .markdown) in [docs/source/bridge/](https://github.com/sonomaserena/where-stars-hatch/tree/main/docs/source/bridge). GitHub reading copies appear under [docs/published/bridge/](https://github.com/sonomaserena/where-stars-hatch/tree/main/docs/published/bridge). Edit only the source. No conversion request or routine PR approval is needed. The original PR-mode start.markdown is historical pilot evidence; see the current [direct-sync reading copy](https://github.com/sonomaserena/where-stars-hatch/blob/main/docs/published/bridge/direct-sync.md). Existing files outside the designated source root are not automatically adopted.

## Everyday tasks

| I want to… | What to do |
|---|---|
| Add or edit a document | Commit the source. The workflow handles conversion once connected. |
| Rename or remove a document | Fix links in the same change. The old copy stays marked stale by default. Only approved pruning may remove unchanged managed copies. |
| Add a picture | Put a local PNG, JPEG or GIF in the source tree or an approved asset directory. Commit it with the document and use a relative link. |
| Understand a warning | Open the caller run summary and review the affected path. The profile explains how titles, citations and image descriptions appear. |
| Recover after failure | Treat the last reading copy as potentially out of date. Fix the source or ask Codex to review the diagnostic. Start a fresh run on the current default branch. |
| Get Word, HTML, EPUB or PDF | Artifact-only publishing candidates have passed central fixture tests. Keep them disabled on the existing live integration until a separately authorized caller pilot verifies the new workflow. |
| Update the Bridge | Ask for a reviewed pin update and comparison of generated changes. Follow the normal PR process. |

## Recovery

For a manual retry, choose **Actions → Universal Document Bridge → Run workflow**, select the default branch and choose **Run workflow**. Use this after fixing the cause. A rerun of an old commit can be stale. If the button is unavailable, ask a maintainer to check workflow access. Stop if ownership is unclear. See [operations](operations.md).

## Vocabulary

The **Bridge** is the shared conversion engine. A **caller workflow** is the small automation file in a connected repository. A **canonical source** is the file you edit. A **generated derivative** is its reading copy. The **profile** defines syntax and checks. The **manifest** is the tracked ownership record. A **managed output** is a derivative verified against that record. An **artifact** is a temporary run download. A **sync PR** proposes generated changes for review. A **validation warning** describes a known presentation difference. A **stale output** may reflect an older source or a removed document.
