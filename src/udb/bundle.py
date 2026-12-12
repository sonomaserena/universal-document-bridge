import base64
import json
import os
import tempfile

from . import PROFILE
from .common import LIMIT, MANIFEST, MIB, digest, encode, require, validate
from .convert import Converter
from .plan import fingerprint
from .report import report


def build(plan):
    snap = plan.snap
    converter = Converter(snap)
    files, entries = [], []
    size = 0
    for op in plan.ops:
        source, path = op["source"], op["path"]
        if op["action"] == "delete":
            continue
        if op["action"] == "retain":
            entry = plan.old[path].copy()
            if op["diagnostic"]:
                entry["status"] = "retained_orphan"
            else:
                converter.warnings.extend(dict(path=source, detail=w) for w in entry["warnings"])
            entries.append(entry)
            continue
        data = converter.render(source)
        size += len(data)
        require(size <= LIMIT, "RESOURCE_LIMIT", "Split generated files", path, 7)
        files.append(dict(path=path, data=base64.b64encode(data).decode(), digest=digest(data)))
        if op["action"] == "artifact":
            continue
        deps = sorted(converter.dependencies[source])
        warnings = sorted({w["detail"] for w in converter.warnings if w["path"] == source})
        entries.append(
            dict(
                source=source,
                target="gfm",
                path=path,
                source_digest=op["source_digest"],
                output_digest=digest(data),
                dependencies=deps,
                dependency_digest=fingerprint(snap, deps),
                status="active",
                profile_version=PROFILE,
                warnings=warnings,
            )
        )
    snap.verify_sources()
    summary = report(snap, converter)
    manifest = plan.manifest(entries)
    changed = manifest is not None and digest(encode(manifest)) != plan.data["expected_manifest"]
    for op in plan.ops:
        if op["diagnostic"]:
            summary["diagnostics"].append(
                dict(
                    path=op["path"],
                    severity="WARNING",
                    code=op["diagnostic"],
                    detail="Managed lifecycle change",
                    action="Review plan",
                )
            )
        changed |= op["action"] in ("create", "delete")
    summary["counts"].update(converted=len(converter.converted), diagnostics=len(summary["diagnostics"]))
    summary["status"] = "changed" if changed else ("warning" if summary["diagnostics"] else "clean")
    bundle = dict(schema_version=1, plan=plan.data, manifest=manifest, files=files, report=summary)
    verify(plan, bundle)
    return bundle


def verify(plan, bundle):
    validate("bundle", bundle, "PATH_UNSAFE", 3)
    validate("report", bundle["report"], "PATH_UNSAFE", 3)
    require(
        bundle["plan"] == plan.data and bundle["report"]["source_sha"] == plan.snap.sha,
        "STALE_HEAD",
        "Rebuild against current snapshot",
        "",
        5,
    )
    candidates = iter(bundle["files"])
    manifest = bundle["manifest"]
    if manifest is not None:
        validate("manifest", manifest, "MANIFEST_UNTRUSTED", 3)
    entries = {e["path"]: e for e in manifest["entries"]} if manifest else {}
    expected, changes = [], {}
    for op in plan.ops:
        path, action = op["path"], op["action"]
        if action == "delete":
            if op["expected"]:
                changes[path] = None
            continue
        if action == "retain":
            old = plan.old[path].copy()
            if op["diagnostic"]:
                old["status"] = "retained_orphan"
            expected.append(old)
            continue
        item = next(candidates, None)
        require(item and item["path"] == path, "PATH_UNSAFE", "Review bundle inventory")
        data = base64.b64decode(item["data"], validate=True)
        require(
            digest(data) == item["digest"] and len(data) <= 32 * MIB,
            "PATH_UNSAFE",
            "Review staged digest",
            path,
        )
        if action == "artifact":
            continue
        entry = entries.get(path)
        require(
            entry
            and entry["output_digest"] == digest(data)
            and entry["status"] == "active"
            and entry["source"] == op["source"]
            and entry["profile_version"] == PROFILE
            and entry["source_digest"] == op["source_digest"]
            and entry["dependency_digest"] == fingerprint(plan.snap, entry["dependencies"]),
            "MANIFEST_UNTRUSTED",
            "Review candidate fingerprints",
            path,
        )
        expected.append(entry)
        if digest(data) != op["expected"]:
            changes[path] = data
    require(
        next(candidates, None) is None and plan.manifest(expected) == manifest,
        "PATH_UNSAFE",
        "Unexpected bundle or manifest entries",
    )
    if manifest and digest(encode(manifest)) != plan.data["expected_manifest"]:
        changes[MANIFEST] = encode(manifest)
    plan.snap.verify_sources()
    return changes


def publish(path, data):
    # Atomic, exclusive publication even if another local build races us.
    with tempfile.NamedTemporaryFile(dir=path.parent) as temporary:
        temporary.write(data)
        temporary.flush()
        os.fsync(temporary.fileno())
        os.link(temporary.name, path)


def read_json(path, limit, expected=None):
    require(
        not path.is_symlink() and path.is_file() and path.stat().st_size <= limit,
        "PATH_UNSAFE",
        "Review staging file type and size",
    )
    raw = path.read_bytes()
    require(not expected or digest(raw) == expected, "PATH_UNSAFE", "Bundle digest mismatch")
    value = json.loads(raw)
    require(raw == encode(value), "PATH_UNSAFE", "Use canonical JSON without duplicates")
    return value


def load_bundle(folder, expected=None):
    require(
        not folder.is_symlink()
        and folder.is_dir()
        and list(folder.iterdir()) == [folder / "bundle.json"],
        "PATH_UNSAFE",
        "Review bundle members",
    )
    return read_json(folder / "bundle.json", 160 * MIB, expected)
