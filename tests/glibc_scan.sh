#!/usr/bin/env bash
set -euo pipefail
mkdir -p "$RUNNER_TEMP/udb-security-scan"
PYTHONPATH=src python - <<'PY'
import json, os, subprocess
from pathlib import Path
from udb.image_patch import prepare_image, package_versions
from udb.runtime import IMAGE
from udb.publishing import PDF_IMAGE
result = {}
for label, base in (("core", IMAGE), ("latex", PDF_IMAGE)):
    image = prepare_image(base)
    tag = "udb-security-scan:" + label
    subprocess.run(["docker", "tag", image, tag], check=True)
    actual = subprocess.check_output(["docker", "image", "inspect", "--format", "{{.Id}}", tag], text=True).strip()
    assert actual == image
    result[label] = {"base": base, "image_id": image, "packages": package_versions(image)}
(Path(os.environ["RUNNER_TEMP"]) / "udb-security-scan" / "images.json").write_text(json.dumps(result, indent=2))
print(json.dumps(result, indent=2))
PY
curl --fail --location --silent --show-error --max-time 180 https://github.com/aquasecurity/trivy/releases/download/v0.77.0/trivy_0.77.0_Linux-64bit.tar.gz -o "$RUNNER_TEMP/trivy.tar.gz"
echo "c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6  $RUNNER_TEMP/trivy.tar.gz" | sha256sum -c -
tar -xzf "$RUNNER_TEMP/trivy.tar.gz" -C "$RUNNER_TEMP" trivy
"$RUNNER_TEMP/trivy" --version
"$RUNNER_TEMP/trivy" image --download-db-only --db-repository ghcr.io/aquasecurity/trivy-db:2 --timeout 5m
for kind in core latex; do
  "$RUNNER_TEMP/trivy" image --image-src docker --scanners vuln --skip-db-update --skip-java-db-update --offline-scan --timeout 4m --format json --output "$RUNNER_TEMP/udb-security-scan/$kind.json" "udb-security-scan:$kind"
done
python - <<'PY'
import collections, json, os
from pathlib import Path
root = Path(os.environ["RUNNER_TEMP"]) / "udb-security-scan"
for kind in ("core", "latex"):
    doc = json.loads((root / (kind + ".json")).read_bytes())
    findings = [v for row in doc.get("Results", []) for v in row.get("Vulnerabilities", [])]
    print(kind, json.dumps(dict(collections.Counter(v["Severity"] for v in findings))), flush=True)
    assert doc.get("Results"), "Scanner returned no results"
    assert not any(v["VulnerabilityID"] == "CVE-2026-136270" for v in findings), "Target advisory remains"
    print(kind, "CVE-2026-136270 absent", flush=True)
PY
