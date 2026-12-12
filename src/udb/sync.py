"""GitHub publication. No checkout mutation, shell, filters, or converter invocation."""

import base64
import json
import subprocess
from urllib.parse import quote, urlencode

from .common import MANIFEST, Failure, digest, encode, require

MUTATION = """
mutation($input: CreateCommitOnBranchInput!) {
  createCommitOnBranch(input: $input) { commit { oid } }
}
"""


def api(endpoint, body=None):
    args = ["gh", "api", endpoint]
    if body is not None:
        args.extend(["--method", "POST", "--input", "-"])
    result = subprocess.run(
        args, input=encode(body) if body is not None else b"", capture_output=True, timeout=45
    )
    if result.returncode:
        if b"not permitted to create" in result.stderr or b"not permitted to create" in result.stdout:
            raise Failure("ACCESS_DENIED", "GitHub Actions cannot open pull requests under caller policy")
        operation = "commit" if endpoint == "graphql" else endpoint.split("?")[0].split("/")[3]
        raise Failure("ACCESS_DENIED", f"Check {operation} access, branch rules and current head", "", 6)
    return json.loads(result.stdout)


def trusted_manifest(snap, repo):
    query = urlencode(dict(path=MANIFEST, sha=snap.sha, per_page=1))
    history = api(f"repos/{repo}/commits?{query}")
    if MANIFEST not in snap.tree:
        require(not history, "MANIFEST_UNTRUSTED", "Review deleted manifest")
        return None
    actual = digest(snap.read(MANIFEST))
    require(
        history and signed(history[0], actual),
        "MANIFEST_UNTRUSTED",
        "Review history. Expected a GitHub-signed Actions commit and matching digest",
    )
    return actual


def signed(commit, checksum):
    info = commit["commit"]
    return (
        (commit.get("author") or {}).get("login") == "github-actions[bot]"
        and info["verification"]["verified"]
        and info["message"].splitlines()[-1:] == ["UDB-Manifest: " + checksum]
    )


def guard(event, ref, default, mode, strategy, configured):
    require(
        mode in ("check", "sync") and strategy in ("artifact_only", "direct", "pull_request"),
        "CONFIG_INVALID",
        "Select a supported mode and strategy",
        "",
        2,
    )
    if mode == "sync":
        require(
            event in ("push", "workflow_dispatch")
            and ref == "refs/heads/" + default
            and strategy == configured,
            "ACCESS_DENIED",
            "Review trusted branch and synchronization policy",
        )
    else:
        require(
            event in ("pull_request", "push", "workflow_dispatch") and strategy == "artifact_only",
            "ACCESS_DENIED",
            "Use a read-only check",
        )


def publish(repo, default, strategy, plan, changes):
    base = plan.snap.sha
    prefix = f"repos/{repo}"

    def current():
        head = api(f"{prefix}/branches/{quote(default, safe='')}")["commit"]["sha"]
        require(head == base, "STALE_HEAD", "Dispatch against latest default branch", "", 5)

    current()
    if not changes:
        return "clean"
    require(strategy in ("direct", "pull_request"), "ACCESS_DENIED", "Review sync strategy")
    branch = default
    additions, deletions = [], []
    for path, data in sorted(changes.items()):
        if data is None:
            deletions.append({"path": path})
        else:
            additions.append({"path": path, "contents": base64.b64encode(data).decode()})
    checksum = digest(changes[MANIFEST]) if MANIFEST in changes else plan.data["expected_manifest"]
    plan_id = digest(encode(plan.data))
    if strategy == "pull_request":
        branch = f"udb/sync-{base[:12]}-{plan_id[:12]}"
        query = urlencode(dict(head=repo.split("/")[0] + ":" + branch, base=default, state="all"))
        existing = api(f"{prefix}/pulls?{query}")
        if existing:
            pr = existing[0]
            commit = api(prefix + "/commits/" + pr["head"]["sha"])
            require(
                pr["state"] == "open"
                and signed(commit, checksum)
                and commit["parents"][0]["sha"] == base
                and plan_id in commit["commit"]["message"],
                "ACCESS_DENIED",
                "Review reserved PR branch",
            )
            return "changed"
        refs = api(f"{prefix}/git/matching-refs/heads/{branch}")
        require(not refs, "ACCESS_DENIED", "Review existing reserved branch before retry")
        api(f"{prefix}/git/refs", {"ref": "refs/heads/" + branch, "sha": base})
        current()
    payload = dict(
        branch=dict(repositoryNameWithOwner=repo, branchName=branch),
        expectedHeadOid=base,
        fileChanges=dict(additions=additions, deletions=deletions),
        message=dict(
            headline="Refresh managed GFM", body=f"UDB-Plan: {plan_id}\nUDB-Manifest: {checksum}"
        ),
    )
    try:
        response = api("graphql", dict(query=MUTATION, variables={"input": payload}))
        require(
            response.get("data", {}).get("createCommitOnBranch"), "ACCESS_DENIED", "Review commit policy"
        )
    except Failure:
        current()
        raise
    if strategy == "pull_request":
        current()
        pr = api(
            f"{prefix}/pulls",
            dict(
                head=branch,
                base=default,
                title="[UDB] Refresh managed GFM",
                body=f"Source {base}. Plan {plan_id}. Review required checks and superseded UDB proposals.",
            ),
        )
        api(f"{prefix}/issues/{pr['number']}/labels", {"labels": ["documentation"]})
    return "changed"
