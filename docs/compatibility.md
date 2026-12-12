# Candidate compatibility

| Capability | Evidence and limits |
|---|---|
| Debian 13 x86-64, CPython 3.12.14, Docker 29.9.2 | Locally tested with pinned Linux wheels and Pandoc 3.6.4. Requires /var/run/docker.sock. No native Windows or macOS test. |
| GFM profile 1 | Local target reparse and golden comparison. GitHub rendered the pilot headings, internal link, task states and footnotes. Wider UI parity pending. See [profile](profile.md). |
| State and interfaces | Schema v1 only. No prior released version. Manifest trust requires independent evidence. |
| Hosted runner | ubuntu-24.04, setup-python v6, checkout v6, upload-artifact v7, download-artifact v8 pinned by commit. Requires GitHub.com artifact support. |
| Public and private callers | Central distribution is public. Live compatibility depends on caller policy. Private caller and protected branch unverified. Public callers cannot use a private central workflow. |
| Synchronization | GraphQL created signed bot commits in both live PR and direct modes. Initial PR policy denial was followed by a successful retry and merged PR; direct-mode push passed. No automatic PR approval or merge by UDB. Squash or rebased bot history can block subsequent ownership validation. |
| Optional formats | DOCX, HTML, EPUB and PDF hosted artifact candidates generated. EPUBCheck passed; representative visual/native and repeat checks documented. Optional live publishing caller unverified; binary commits disabled. |
| Licensing | Central project license undecided. No plugin code copied. Pandoc upstream GPL, Docker Hub pandoc/core. PyYAML and jsonschema families use permissive upstream licenses. Review the full image, Python metadata and advisories before release. |

The hosted runner, Git, Docker and gh CLI are platform components outside the converter lock. The CLI does not self-install dependencies. There is no verified billing allowance or guaranteed free usage. Candidate execution evidence is in [the report](implementation-report.md).

## Candidate private caller qualification

Private unprotected direct GFM and optional artifact publishing verified; controlled upload error and no-op recovery passed. Protected branch and real fork gates remain unverified. See [handoff ledger](engineering-handoff.md).
