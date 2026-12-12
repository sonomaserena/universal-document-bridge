# Dependency and security review · 2026-12-12 UTC

Scope is engine `67673c8d1f3989dacd0eade9b96ffc9a00e2d83e` and workflows `ce5409066c06cd66bcaa88fba0e9eaa9e305f200`. This is a maintainer review. No project license has been assigned. Hold distribution until the owner approves rights and terms. Do not bundle upstream software, fonts, fixtures or outputs for redistribution on the strength of this review.

## Image inventory

Trivy 0.77.0 linux/amd64, [release](https://github.com/aquasecurity/trivy/releases/tag/v0.77.0) tar SHA-256 c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6 matched GitHub's asset digest. Used ghcr.io/aquasecurity/trivy-db:2 updated 2026-12-12T07:06:32Z. Reproduce with `trivy image --scanners vuln,license --offline-scan --skip-java-db-update --db-repository ghcr.io/aquasecurity/trivy-db:2 --format json IMAGE` against the exact amd64 references. Current feeds will change. Counts are affected package/advisory pairs. [All rc.3 findings](container-findings.csv) include installed and available fixed versions. Blank means no fixed version reported.

| Image | OS | Critical | High | Medium | Low |
|---|---|---:|---:|---:|---:|
| 504e246 core 3.6.4 | Alpine 3.21.5, flagged EOL | 3 | 56 | 71 | 38 |
| 504e246 latex 3.7 | Ubuntu 24.04 | 0 | 19 | 463 | 114 |
| Evaluated core 3.14 default df62c5d5 | Alpine 3.24.4 | 0 | 14 | 17 | 13 |
| rc.3 core 3.14 | Ubuntu 24.04 | 0 | 2 | 135 | 15 |
| rc.3 latex 3.14 | Ubuntu 24.04 | 0 | 2 | 155 | 25 |

Selected the matched Ubuntu pair to remove the EOL base, critical findings and high libxml2, BusyBox and OpenSSL findings. The Ubuntu core has more medium findings. Both images report **CVE-2026-136270** on libc-bin and libc6 2.39-0ubuntu8.9, fixed in 2.39-0ubuntu8.13 per feed. This advisory requires environment control and privileged setuid execution. The runners pass fixed converter arguments and environment, UID 65534, no new privileges and no capabilities. Caller-supplied environment and privileged execution are outside the profile. Residual risk remains. Require a patched, retested pin or explicit scoped risk disposition before promotion. Recheck lower findings, particularly document and image libraries, on refresh. Existing SHA callers retain their older images until separately upgraded.

- Core amd64 `pandoc/core@sha256:a0f02c16878f88fd30a9b71cf0b2cb9ad4d6937f13e2c69c7bf5d9eb8a81d4d0`, [lock](../dependency-lock/image).
- PDF amd64 `pandoc/latex@sha256:e31eec4f97f012b655d17f1e41e273c249a4f8a2dafe09cb26bf3df506d0e08c`, [lock](../publishing-lock/pdf-image).
- Scans covered 146 and 171 OS packages respectively. No language-specific files detected. This does not clear compiled Haskell dependencies, TeX Live, fonts, Action JavaScript bundles or EPUBCheck's bundled JARs. Upstream [Pandoc 3.14](https://github.com/jgm/pandoc/blob/3.14/pandoc.cabal) declares GPL-2.0-or-later. Pandoc advisory GHSA-xj5q-fv23-575g ends at 3.1.3. Container metadata includes GPL, LGPL, BSD, MIT, Apache, font terms and custom labels. Check notices, source obligations and font embedding rights separately before redistribution.

## Other dependencies

- Python 3.12.14, Linux x86-64. Installed [seven exact hashes](../dependency-lock/requirements.txt) with pip --only-binary=:all: --require-hashes. Lock SHA-256 12104344a40842bb64b6cda1005fe5e7d2c2bacb7756e894ef91911aa41ea292. Wheel metadata gives MIT for attrs, jsonschema, jsonschema-specifications, PyYAML, referencing and rpds-py, PSF-2.0 for typing-extensions. GitHub global advisories GET /advisories?ecosystem=pip with affects set to the seven locked name@version pairs returned zero. Positive control PyYAML 5.1 returned two. Repo alerts returned HTTP 403 “Dependabot alerts are disabled for this repository.”
- Verified action SHAs against GitHub tags and licenses at pinned commits. checkout 6.1.0, setup-python 6.3.0, upload-artifact 7.0.2 and download-artifact 8.0.2 all MIT. GitHub actions advisory query for these four returned GHSA-cxww-7g56-2vh6 for download-artifact 4.0.0 to before 4.1.3, outside the pin.
- [EPUBCheck 5.4.0](../publishing-lock/epubcheck.txt) is CI only, BSD-3-Clause. No matches on its GitHub security-advisories endpoint or Maven org.w3c:epubcheck@5.4.0. CI checks the official ZIP digest. Poppler utilities 24.02.0-1ubuntu9.11 inspect synthetic PDFs on Ubuntu CI only. Hosted image, Java, Git, Docker, gh and OS dependencies still require platform maintenance. Repeat advisory checks before release.

## Trust boundary

The reusable check blocks foreign PR heads before checkout and repeats the check in Python. Conversion receives no token. The write job depends on a trusted caller grant, default branch, event, same-run transfer ID, digest, snapshot, ownership checks and expected head. Protect caller workflow changes and all write-capable automation. A signed bot identity cannot distinguish workflows. Review errors and rerun only at the latest approved head. Untrusted forks and governed writes remain outside qualification. See [security](security.md) and [M5](m5-qualification.md).

## Ownership decision follow-up

The owner elected proprietary project ownership with third-party compliance on 2026-12-12. See [ownership record](ownership-and-licensing.md). Existing public repository terms still apply. Do not treat this as final third-party clearance or residual security risk acceptance. No new redistribution authorized.

### Residual advisory verification

Canonical's [USN-9730-1](https://ubuntu.com/security/notices/USN-9730-1), published 2026-12-08, confirms CVE-2026-136270 is local privilege escalation involving glibc's handling of OUTPUT_CHARSET in AT_SECURE programs and lists Ubuntu 24.04 libc6 2.39-0ubuntu8.13 as corrected. Existing rc.3 images remain at 2.39-0ubuntu8.9 per the recorded scan. Public Docker Hub tag metadata endpoints could not be retrieved in the current review, so a patched official image digest has not been verified. Do not claim the CVE fixed; no owner acceptance of residual risk. Prefer patched upstream image and retest. Alternative is explicit scoped risk disposition for trusted-source-only unprotected direct GFM after reviewing enforced non-root/no-new-privileges/no-capability/network isolation and recording expiry/recheck criteria. No custom image distribution, package upgrade at conversion runtime, or unapproved risk acceptance.
