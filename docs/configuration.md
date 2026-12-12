# Configuration v1 and maintainer CLI

Use [the minimal example](../examples/.udb.yml) and the [strict schema](../schemas/config-v1.schema.json). For automated sync, pin the SHA-256 of the exact config bytes in both calls to the reusable workflow. Commit reviewed config and pin changes together. YAML max 64 KiB, no tags, anchors, duplicates, implicit dates or custom keys. Use true and false. The CLI reads HEAD, never infers the dialect, and ignores uncommitted edits.

| Key | Meaning |
|---|---|
| schema_version | Integer 1 |
| sources | One or more disjoint roots, each with dialect pandoc-markdown |
| include and exclude | POSIX globs relative to each root. Defaults **/*.md and **/*.markdown and no exclusions. Double star matches zero or more directories. Exclusions win. |
| resources | Tracked regular files in the source subtree or additional listed repository-relative directories. No remote media. |
| outputs.gfm | Supply destination. Enabled by default. Storage commit by default or artifact. A single root preserves relative paths and normalizes extension to .md. Multiple roots include the complete source path. |
| outputs.docx, html, epub, pdf | Opt-in on candidate engine; explicitly set enabled: true, distinct destination and storage: artifact. Do not enable on the existing M3 workflow pin. See [candidate publishing](publishing.md). |
| policies.synchronization | Required direct, pull_request or artifact_only. Check mode ignores writes. |
| deletion | retain by default. prune_verified requires explicit authorization. |
| on_loss | fail_material by default. fail_all also stops on presentation warnings. |
| manual_edits, remote_resources | Only block and deny_fetch respectively. |
| missing_links | fail by default or warn_external_only. Local links always checked. External hyperlinks never fetched. |
| artifact_retention_days | 1–30, default 7 for artifact exports. Platform caps apply. |

Use Linux x86-64 with CPython 3.12.14, Git and Docker. The checked-in wheel hashes target this platform. In the central checkout run the following with the caller path set to a separate committed repository.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r dependency-lock/requirements.txt
docker pull "$(cat dependency-lock/image)"
PYTHONPATH=src python -m unittest discover -s tests -v
stage=$(mktemp -d)
./udb doctor --repo "$caller"
./udb validate-config --repo "$caller" --config .udb.yml
./udb plan --repo "$caller" --out "$stage/plan.json"
./udb build --repo "$caller" --plan "$stage/plan.json" --out "$stage/staged" > "$stage/result.json"
checksum=$(python -c 'import json,sys; print(json.load(open(sys.argv[1]))["bundle_digest"])' "$stage/result.json")
./udb verify --repo "$caller" --bundle "$stage/staged" --bundle-digest "$checksum"
./udb reconcile --repo "$caller" --bundle "$stage/staged" --bundle-digest "$checksum" --dry-run
./udb check --repo "$caller"
```

After initial sync, pass the independently reviewed --trusted-manifest SHA-256 to plan, build, verify, reconcile and check. Use --require-clean only where changes must already be committed. See [lifecycle](lifecycle.md) for staging and recovery. No CLI command pushes. Exit 0 indicates successful processing, 2 configuration, 3 safety or ownership, 4 conversion or fidelity, 5 stale, 6 infrastructure, 7 resource budget. Plans and bundles contain paths and document data. Keep them in approved temporary storage.
