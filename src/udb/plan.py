from . import PROFILE, VERSION
from .common import (
    MANIFEST,
    MIB,
    ROOT,
    Failure,
    digest,
    encode,
    require,
    safe,
    under,
    validate,
)


def toolchain():
    files = [
        *sorted((ROOT / "dependency-lock").glob("*")),
        *sorted((ROOT / "profiles").glob("*")),
        *sorted((ROOT / "src/udb").glob("*.py")),
    ]
    return digest(encode([VERSION, PROFILE, *[digest(p.read_bytes()) for p in files]]))


def provenance(snap, trusted):
    import json

    if MANIFEST not in snap.tree:
        require(not trusted, "MANIFEST_UNTRUSTED", "Review missing manifest")
        return {}, None
    raw = snap.read(MANIFEST, 8 * MIB)
    require(
        trusted == digest(raw) and snap.tree[MANIFEST][0] == b"100644",
        "MANIFEST_UNTRUSTED",
        "Supply independently reviewed manifest SHA-256",
        MANIFEST,
    )
    try:
        previous = json.loads(raw)
    except (ValueError, RecursionError):
        raise Failure("MANIFEST_UNTRUSTED", "Review manifest syntax", MANIFEST)
    validate("manifest", previous, "MANIFEST_UNTRUSTED", 3)
    require(raw == encode(previous), "MANIFEST_UNTRUSTED", "Review noncanonical manifest", MANIFEST)
    entries = {}
    for entry in previous["entries"]:
        path = safe(entry["path"])
        safe(entry["source"])
        for dependency in entry["dependencies"]:
            safe(dependency)
        require(
            path.endswith(".md")
            and path.casefold() not in entries
            and path != snap.name
            and all(not under(path.casefold(), rule["root"].casefold()) for rule in snap.cfg["sources"]),
            "MANIFEST_UNTRUSTED",
            "Review ownership boundaries",
            path,
        )
        snap.check_destination(path)
        if path in snap.tree:
            require(
                digest(snap.read(path, 32 * MIB)) == entry["output_digest"],
                "OUTPUT_EDITED",
                "Review derivative changes in Git",
                path,
            )
        entries[path.casefold()] = entry
    return {v["path"]: v for v in entries.values()}, previous


def fingerprint(snap, paths):
    return digest(
        encode(
            [
                (p, digest(snap.read(p)) if p in snap.tree else None, snap.mapping.get(p))
                for p in sorted(paths)
            ]
        )
    )


class Plan:
    def __init__(self, snap, trusted=None, repository="local"):
        self.snap = snap
        self.old, previous = provenance(snap, trusted)
        self.meta = dict(
            schema_version=1,
            config_digest=digest(encode(snap.cfg)),
            toolchain_digest=toolchain(),
            engine_version=VERSION,
        )
        current = previous and all(previous[k] == v for k, v in self.meta.items())
        self.ops = []
        self.artifact = snap.output["storage"] == "artifact"
        self.active = {} if self.artifact else {v: k for k, v in snap.mapping.items()}
        for path in snap.tree:
            folded = path.casefold()
            require(
                (not folded.startswith(".udb/") or path.startswith(".udb/"))
                and folded != ".udb"
                and not folded.startswith(MANIFEST + "/")
                and (folded != MANIFEST or path == MANIFEST),
                "PATH_UNSAFE",
                "Review manifest path aliases",
            )
        for source, path in sorted(snap.mapping.items()):
            entry = self.old.get(path)
            exists = path in snap.tree
            require(not exists or entry, "OUTPUT_COLLISION", "Select an empty destination", path)
            src = digest(snap.read(source))
            deps = fingerprint(snap, entry["dependencies"]) if entry else None
            diagnostic = ""
            if self.artifact:
                action = "artifact"
            elif not exists:
                action = "create"
                if entry:
                    diagnostic = "OUTPUT_MISSING"
            elif (
                current
                and entry["source"] == source
                and entry["status"] == "active"
                and entry["profile_version"] == PROFILE
                and src == entry["source_digest"]
                and deps == entry["dependency_digest"]
            ):
                action = "retain"
            else:
                action = "replace"
            self.ops.append(
                dict(
                    action=action,
                    source=source,
                    path=path,
                    source_digest=src,
                    dependency_digest=deps,
                    diagnostic=diagnostic,
                    expected=entry["output_digest"] if exists and entry else None,
                )
            )
        for path, entry in sorted(self.old.items()):
            if path in self.active:
                continue
            prune = snap.cfg["policies"]["deletion"] == "prune_verified"
            if prune:
                require(
                    under(path, snap.output["destination"]),
                    "PATH_UNSAFE",
                    "Review old root before pruning",
                    path,
                )
            self.ops.append(
                dict(
                    action="delete" if prune else "retain",
                    path=path,
                    diagnostic="PRUNE_VERIFIED" if prune else "RETAINED_ORPHAN",
                    source=entry["source"],
                    source_digest=entry["source_digest"],
                    dependency_digest=entry["dependency_digest"],
                    expected=entry["output_digest"] if path in snap.tree else None,
                )
            )
        self.data = dict(
            **self.meta,
            repository=repository,
            base_sha=snap.sha,
            expected_manifest=trusted,
            operations=self.ops,
        )
        validate("plan", self.data)

    def manifest(self, entries):
        if not entries and not self.old and MANIFEST not in self.snap.tree:
            return None
        value = dict(**self.meta, entries=sorted(entries, key=lambda e: e["path"]))
        validate("manifest", value)
        require(len(encode(value)) <= 8 * MIB, "RESOURCE_LIMIT", "Split ownership inventory", "", 7)
        return value
