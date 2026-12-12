from . import VERSION
from .common import validate


def report(snap=None, converter=None, error=None):
    files, checks, diagnostics = [], [], []
    status = "clean"
    if snap:
        checks.extend(["schema", "tracked inventory"])
    if converter:
        checks.append("source hashes")
        if converter.converted:
            checks.extend(["isolated Pandoc", "ordered AST parity", "links and assets"])
        for path in snap.mapping:
            state = "validated" if path in converter.converted else "verified hash"
            files.append(dict(path=path, target="gfm", status=state))
        for warning in converter.warnings:
            diagnostics.append(
                dict(
                    **warning,
                    code="PRESENTATION",
                    severity="WARNING",
                    action="Review the target profile mapping",
                )
            )
            status = "warning"
    if error:
        status = {3: "blocked", 5: "stale", 6: "blocked"}.get(error.exit_code, "failed")
        diagnostics.append(
            dict(
                path=error.path,
                severity="ERROR",
                code=error.code,
                detail=error.detail,
                action="Review diagnostics and rerun current HEAD. Last outputs may be stale.",
            )
        )
    result = dict(
        schema_version=1,
        status=status,
        engine_version=VERSION,
        source_sha=snap.sha if snap else "",
        files=files,
        checks=checks,
        diagnostics=diagnostics,
        counts=dict(files=len(files), diagnostics=len(diagnostics)),
    )
    validate("report", result)
    return result
