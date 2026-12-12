import hashlib
import json
import re
import unicodedata
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[2]
MIB = 1024 * 1024
LIMIT = 100 * MIB
MANIFEST = ".udb/manifest.json"


class Failure(Exception):
    def __init__(self, code, detail, path="", exit_code=3):
        self.code = code
        self.detail = detail
        self.path = path
        self.exit_code = exit_code
        super().__init__(code, detail)


def require(condition, *error):
    if not condition:
        raise Failure(*error)


def encode(value):
    return (
        json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        + "\n"
    ).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate(name, value, code="CONFIG_INVALID", exit_code=2):
    schema = json.loads((ROOT / "schemas" / f"{name}-v1.schema.json").read_bytes())
    error = next(jsonschema.Draft202012Validator(schema).iter_errors(value), None)
    if error:
        field = ".".join(str(x) for x in error.path if str(x).isascii())[:120]
        raise Failure(code, "Review " + (field or name) + " against schema v1", "", exit_code)


def safe(path, pattern=False):
    require(
        isinstance(path, str)
        and 0 < len(path) <= 1024
        and unicodedata.normalize("NFC", path) == path
        and path.isprintable(),
        "PATH_UNSAFE",
        "Use printable NFC paths",
    )
    for part in path.split("/"):
        forbidden = '\\:%"<>|$' + ("" if pattern else "*?[]")
        require(
            part
            and not part.endswith((".", " "))
            and not part.startswith((" ", "-"))
            and not set(part).intersection(forbidden)
            and part.casefold()
            not in {".git", ".github", ".udb", ".gitmodules", ".gitattributes", "agents.md", ".udb.yml"}
            and not re.match(r"(?i)^(con|prn|aux|nul|com\d|lpt\d)(\.|$)", part),
            "PATH_UNSAFE",
            "Review path components and reserved names",
        )
    return path


def under(path, root):
    return path == root or path.startswith(root + "/")


def overlap(a, b):
    return under(a.casefold(), b.casefold()) or under(b.casefold(), a.casefold())
