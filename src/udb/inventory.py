import fnmatch
import functools
import subprocess
import unicodedata
from pathlib import Path, PurePosixPath

from . import config
from .common import LIMIT, MIB, digest, require, safe, under


def git(repo, *args, data=None, env=None):
    flags = [
        "-c",
        "core.hooksPath=/dev/null",
        "-c",
        "core.fsmonitor=false",
        "--no-replace-objects",
        "-C",
        str(repo),
    ]
    result = subprocess.run(["git", *flags, *args], input=data, capture_output=True, timeout=45, env=env)
    require(result.returncode == 0, "TOOLCHAIN_UNAVAILABLE", "Check Git snapshot and access", "", 6)
    return result.stdout


def matches(path, pattern):
    parts, globs = path.split("/"), pattern.split("/")

    @functools.cache
    def match(i, j):
        if j == len(globs):
            return i == len(parts)
        if globs[j] == "**":
            return match(i, j + 1) or (i < len(parts) and match(i + 1, j))
        return i < len(parts) and fnmatch.fnmatchcase(parts[i], globs[j]) and match(i + 1, j + 1)

    return match(0, 0)


class Snapshot:
    def __init__(self, repo, name=".udb.yml", publishing=False):
        self.repo = Path(repo).resolve()
        self.name = name if name == ".udb.yml" else safe(name)
        require(
            not git(self.repo, "rev-parse", "--show-prefix").strip(),
            "PATH_UNSAFE",
            "Select repository root",
        )
        self.sha = git(self.repo, "rev-parse", "HEAD^{commit}").decode().strip()
        self.tree = {}
        self.aliases = {}
        self.cache = {}
        self.total = 0
        for row in git(self.repo, "ls-tree", "-rz", self.sha).split(b"\0")[:-1]:
            info, raw = row.split(b"\t", 1)
            mode, _, oid = info.split()
            path = raw.decode()
            self.tree[path] = (mode, oid.decode())
            self.aliases.setdefault(unicodedata.normalize("NFC", path).casefold(), []).append(path)
        require(name in self.tree, "CONFIG_INVALID", "Commit configuration first", name, 2)
        self.cfg = config.load(self.read(name, 65536), name)
        self.output = self.cfg["outputs"]["gfm"]
        self.mapping = {}
        self.resources = {}
        if self.output["enabled"] or publishing:
            self.discover(check_gfm=self.output["enabled"])

    def read(self, path, limit=10 * MIB):
        require(path in self.tree, "LINK_UNRESOLVED", "Commit missing file", path, 4)
        mode, oid = self.tree[path]
        require(
            mode in (b"100644", b"100755") and self.aliases[path.casefold()] == [path],
            "PATH_UNSAFE",
            "Use unique tracked regular files",
            path,
        )
        size = (
            len(self.cache[path]) if path in self.cache else int(git(self.repo, "cat-file", "-s", oid))
        )
        require(size <= limit, "RESOURCE_LIMIT", "Reduce file size", path, 7)
        if path not in self.cache:
            self.total += size
            require(
                self.total <= LIMIT and len(self.cache) < 4096,
                "RESOURCE_LIMIT",
                "Split inputs below 100 MiB and 4096 files",
                path,
                7,
            )
            self.cache[path] = git(self.repo, "cat-file", "blob", oid)
        return self.cache[path]

    def discover(self, check_gfm=True):
        destinations = set()
        for rule in self.cfg["sources"]:
            root = rule["root"]
            for path in sorted(self.tree):
                if not under(unicodedata.normalize("NFC", path).casefold(), root.casefold()):
                    continue
                safe(path)
                require(
                    path.startswith(root + "/") and self.tree[path][0].startswith(b"100"),
                    "PATH_UNSAFE",
                    "Check root spelling, submodules and symlinks",
                    path,
                )
                rel = path[len(root) + 1 :]
                if any(matches(rel, g) for g in rule["exclude"]):
                    continue
                if not any(matches(rel, g) for g in rule["include"]):
                    continue
                prefix = path if len(self.cfg["sources"]) > 1 else rel
                dest = safe(
                    self.output["destination"] + "/" + str(PurePosixPath(prefix).with_suffix(".md"))
                )
                require(
                    dest.casefold() not in destinations,
                    "OUTPUT_COLLISION",
                    "Select unique derivative paths",
                    dest,
                )
                destinations.add(dest.casefold())
                self.mapping[path] = dest
                self.resources[path] = [root, *rule["resources"]]
                self.read(path)
        if check_gfm:
            for dest in self.mapping.values():
                self.check_destination(dest, destinations)

    def check_destination(self, dest, destinations=()):
        safe(dest)
        parents = [str(p).casefold() for p in PurePosixPath(dest).parents]
        key = dest.casefold()
        require(
            not any(p in self.aliases or p in destinations for p in parents)
            and self.aliases.get(key, [dest]) == [dest]
            and not any(p.startswith(key + "/") for p in self.aliases),
            "OUTPUT_COLLISION",
            "Review file and directory conflicts",
            dest,
        )
        if dest in self.tree:
            require(self.tree[dest][0] == b"100644", "PATH_UNSAFE", "Review output type", dest)

    def verify_sources(self):
        for path in self.mapping:
            oid = self.tree[path][1]
            require(
                digest(git(self.repo, "cat-file", "blob", oid)) == digest(self.cache[path]),
                "STALE_HEAD",
                "Rebuild current revision",
                path,
                5,
            )
        require(
            git(self.repo, "rev-parse", "HEAD").decode().strip() == self.sha,
            "STALE_HEAD",
            "Rebuild current revision",
            "",
            5,
        )
