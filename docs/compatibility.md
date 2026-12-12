# Candidate compatibility

| Capability | Evidence and limits |
|---|---|
| Debian 13 x86-64, CPython 3.12.14, Docker 29.9.2 | Historical local evidence with Pandoc 3.6.4. rc.3 uses hosted Linux qualification with Pandoc 3.14. Requires /var/run/docker.sock. No native Windows or macOS test. |
| GFM profile 2 (rc.3) | Local target reparse and golden comparison. GitHub rendered the pilot headings, internal link, task states and footnotes. Wider UI parity pending. See [profile](profile.md). |
| State and interfaces | Schema v1 only. No prior released version. Manifest trust requires independent evidence. |
| Hosted runner | ubuntu-24.04, setup-python v6, checkout v6, upload-artifact v7, download-artifact v8 pinned by commit. Requires GitHub.com artifact support. |
| Public and private callers | Central distribution is public. The negative visibility probe and positive control are recorded in [M5](m5-qualification.md). Live compatibility depends on caller policy. Private unprotected direct caller verified; protected branch and real fork unverified. Public callers cannot use a private central workflow. |
| Synchronization | GraphQL created signed bot commits in both live PR and direct modes. Initial PR policy denial was followed by a successful retry and merged PR; direct-mode push passed. No automatic PR approval or merge by UDB. Squash or rebased bot history can block subsequent ownership validation. |
| Optional formats | DOCX, HTML, EPUB and PDF hosted artifact candidates generated. EPUBCheck passed; representative visual/native and repeat checks documented. Private optional artifact caller verified; binary commits disabled. |
| Licensing | Central project license undecided. No plugin code copied. Pandoc upstream GPL, Docker Hub pandoc/core. PyYAML and jsonschema families use permissive upstream licenses. See [audit and residual findings](qualification-audit.md) before promotion. |

The hosted runner, Git, Docker and gh CLI are platform components outside the converter lock. The CLI does not self-install dependencies. There is no verified billing allowance or guaranteed free usage. Candidate execution evidence is in [the report](implementation-report.md).

## Candidate private caller qualification

Private unprotected direct GFM and optional artifact publishing verified; controlled upload error and no-op recovery passed. Protected branch and real fork gates remain unverified. See [handoff ledger](engineering-handoff.md).

Candidate-to-candidate schema-v1 rollback, upgrade, disconnection and reconnection passed. See [M5 qualification](m5-qualification.md) for remaining gates, including unsupported/unverified cases and release limits.
