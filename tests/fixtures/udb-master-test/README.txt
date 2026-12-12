UDB MASTER TEST FIXTURE — UDB-MASTER-001 v1.0.0

Purpose: a synthetic, feature-rich canonical Pandoc Markdown document for
Universal Document Bridge M4/M5 regression testing. All bibliographic data
and observations are fictional. The source and resources are intentional.

Files:
  UDB-Master-Test.md           Canonical author-created test source
  references.bib               Two local synthetic bibliography entries
  assets/bridge-diagram.png    Local diagram (no remote fetch required)
  expected-results.json        SHA-256 inventory, structure counts and QA status
  README.txt                   This note (not a conversion source)

Keep the Markdown, bibliography and image together with their relative paths.
Use this bundle in a dedicated central UDB test fixture directory. Do not add it
to a production auto-conversion directory without checking the configured
resource paths and loss policy. The fixture deliberately includes constructs
that a strict GFM profile may legitimately reject, including a multi-paragraph
grid table, definition list, semantic Div/Span and distinct image alt/caption.
A rejection with actionable loss diagnostics is a valid negative acceptance
result; it is not evidence of successful format conversion. Maintain separate
simple positive fixtures for guaranteed-supported conversion paths.

Local QA (Pandoc 3.1.11.1): source parsed without warnings, equivalent structural
Lua quality gate passed, and a standalone DOCX with citeproc generated. Its
ZIP/XML structures were checked (two tables, two note references, two math
objects, media, bibliography and opening/final sentinels); four pages were
rendered and visually reviewed. Canonical normalization parses but exact AST
round-trip fails: distinct figure caption/alt is serialized as raw HTML, and
citation fallback text changes spacing at the locator. The authored native
Markdown is intentionally retained rather than promoting the changed output.
This is a regression fixture, not a certified lossless normalized conversion.
The local DOCX check is not an end-to-end UDB acceptance test. PDF, EPUB, HTML
and GitHub workflow execution have not been performed in this task.

For testing: hash the source and both dependencies before and after; compare
metadata, headings, ordered list start, nested lists, task states, all table
cells, quotation/verse, definition terms, notes, citations and bibliography,
math, protected code, figure/caption/alt, hyperlinks and both sentinels.
Verify each target with its native validation method, report nonmaterial
presentation changes, and block material or unknown loss. Re-run with the
same pinned inputs and verify no redundant committed changes. Test missing
resources in a disposable copy; do not alter the canonical master fixture.
