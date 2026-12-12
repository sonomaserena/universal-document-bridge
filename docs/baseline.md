# M0 inspection and architecture decisions · 2026-12-12

A01 passed locally. git status -sb showed clean work at 8d14307c9d273416294d8e05903f805ddfbffe04. git ls-remote --symref origin HEAD and the branches API matched main. git ls-files -s showed only README.md (blob 28b7c0e2cbf1c6a3a3849148b628cb5add653bfa). No existing implementation, instructions, dependency files, workflows, license or caller config. Preserved attachment SHA-256 e05fe9e508f2bc26415cb58c505135e4c2ace816bca8c1bf98cb297841d0b8c2 verified with sha256sum.

GitHub metadata for sonomaserena/universal-document-bridge showed public, active, admin and push flags, auto-merge off. gh api repos/sonomaserena/universal-document-bridge/{branches,rulesets} showed main unprotected and an empty ruleset list. Actions permissions, permissions/workflow and permissions/access returned 403. Effective token, sharing, quota, costs and downstream behavior unknown. No policy change, onboarding or release. No critical local conflict.

| Capability | Preflight | Decision |
|---|---|---|
| Local core | Python 3.12.14, Docker 29.9.2, Debian 13 x86_64 | Use src/udb Python CLI, strict schemas/, profiles/, dependency-lock/, tests/ and examples/. |
| Conversion | Host Pandoc 3.1.11.1, corresponding image tag unavailable. Pulled pandoc/core:3.6.4 by verified registry digest. Isolated markdown to JSON returned Header Works. | Choose pinned 3.6.4, stdin only. Rootless cgroups showed inherited limits, so add observed data, CPU and process rlimits (512 MiB, 55s, 64), wall and stream limits. Observed uid 65534, only loopback, CapEff zero and NoNewPrivs 1. |
| Plugin reuse | No exported Gold Standard or GFM converter sources, licenses or tests in checkout, shared files or attachment set | Defer playbook, Lua, defaults, inspectors and GFM helpers. Independently implement AST checks, diagnostics and link mapping. No plugin conformance claim. |
| Lifecycle | No tracked state | Git object inventory, approved ownership evidence and deterministic staging at M2. |
| Automation | Public central, no authorized pilot | Plan action.yml at E then reusable .github/workflows/bridge.yml at W. Caller pins W. Direct, PR and both visibility classes pending. |
| Publishing | No validated adapters | M4 after M3. No optional dependencies in core. |

The design follows §§7–9. CLI and workflow share one engine. Git history is durable state. Any new distribution, license, external publication or caller write needs scoped review.
