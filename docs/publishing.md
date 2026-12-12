# M4 publishing adapter candidate

Status: implementation candidate on work; no new caller pin or production release. Current Where Stars Hatch integration remains on its existing verified GFM pin.

The master fixture is [UDB-MASTER-001 v1.0.0](../tests/fixtures/udb-master-test/README.txt), copied byte-for-byte from the founder's ZIP. The expected-results inventory is immutable. Test its hashes before and after every run. A strict GFM material-loss rejection is expected on this rich source; separately verify supported positive Markdown.

## Interface

Enable desired optional targets in the existing v1 config, using disjoint destinations and storage: artifact. The new candidate command is:

    ./udb publish --repo /path/to/committed/caller --out /tmp/new-unique-folder
    ./udb publish --repo /path/to/committed/caller --out /tmp/new-unique-folder --target docx

This reads only tracked inputs. Generated candidates and report.json are staged outside the caller; this is not a Git write command. Targets are independent, and a failure reports partial status without deleting another candidate. GFM continues through the existing plan/build/sync interface. Optional targets must be invoked separately; the reusable caller publishing workflow and A22 end-to-end upload/recovery are still outstanding. Do not enable optional formats on a live caller yet.

DOCX, HTML and EPUB use the already pinned core image. PDF uses a separate proposed immutable official pandoc/latex Ubuntu image pin from the Docker Hub 3.7-ubuntu layer listing (https://hub.docker.com/layers/pandoc/latex/3.7-ubuntu/images/sha256-14f15d9780676d2e2e6798da02b6c16d6a168e4f1f45e0bcf3808a21785d720c); pull, tool/font availability and Pandoc AST compatibility must be observed. No fallback to unpinned tags. PDF profile uses XeLaTeX, no shell escape, and a fixed font request. The isolated writer receives vetted JSON AST and tracked local image/bibliography bytes in an isolated read-only staging directory; no caller checkout, credentials, network, filters or arbitrary commands. Raw HTML/TeX, unknown metadata and unsafe URLs/attributes are blocked; only same-document links and external safe hyperlinks are supported initially. This is intentionally a bounded profile.

Native checks cover selected package structures; rich output is labeled review_required, never certified based on package checks alone. The master regression compares source hashes, structural counts and selected sentinels/literals; the PDF native text check depends on available pdftotext. Full semantic parity, accessibility, complex table and figure mapping review, EPUBCheck, PDF visual inspection, reproducible normalized repeat, public/private caller workflow, and optional binary commit ownership remain open. Automatic binary commits are disabled until deterministic equivalence and ownership are proven. No source/manifest or live caller changes are authorized by running this test.

## Regression workflow

The separate read-only M4 workflow executes the five fixture targets independently. GFM must pass the positive case and safely reject the complex source with an actionable material-loss diagnostic. The four rich targets generate candidates or report blocking errors. A failed target must not mask successful independent targets. Review each artifact/report and distinguish expected rejection, generation, native structure checks, and full acceptance. Do not mark A22–A26 complete until all remaining acceptance criteria are met.
