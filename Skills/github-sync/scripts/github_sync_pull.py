"""Fast-forward-only pull helper for the github-sync skill's pull mode.

Runs in one repository. It fetches the branch's upstream remote, then moves the
local branch forward only when the local branch is strictly behind and nothing
the pull would touch is dirty. Every other situation stops safely with no change.

It never merges (no merge commits), rebases, resets, stashes, cleans, checks out,
switches, updates submodules, pushes, changes remotes, handles credentials, or
forces anything. Remote URLs are never printed; the remote is named only.

Exit codes: 0 fast-forwarded or already up to date; 2 stopped safely (nothing
changed); 1 unexpected error.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any


EXIT_OK = 0
EXIT_ERROR = 1
EXIT_STOPPED = 2

GIT_BASE = ["git", "--no-optional-locks", "-c", "submodule.recurse=false", "-c", "core.quotepath=false"]

STOP_MESSAGES = {
    "not-a-repo": "This folder is not inside a Git repository, so there is nothing to pull.",
    "detached-head": "This repository is not on a branch; pull mode never switches branches, so nothing was pulled.",
    "no-upstream": "This branch is not linked to a branch on a remote, so there is nothing to pull from.",
    "no-commits": "This branch has no commits yet, so pull mode will not touch it.",
    "operation-in-progress": "A merge, rebase or similar operation is already in progress here; finish or cancel it yourself, then pull again.",
    "fetch-failed": "Could not download the latest changes from the remote; nothing was changed.",
    "upstream-missing": "The linked remote branch could not be found after downloading; nothing was changed.",
    "local-ahead": "This copy has commits the remote does not have and there is nothing new to pull; use push mode to send them.",
    "split": "This copy and the remote have each gained different commits (the histories have split); pull mode will not combine them, so nothing was changed.",
    "staged-changes": "Some changes are staged (queued for a commit); commit or unstage them yourself, then pull again.",
    "secret-gate": "The incoming changes include a file that looks like a secret; pull mode stopped without opening it.",
    "file-in-the-way": "A local file that is changed, new or ignored would be overwritten by the pull; save or move it yourself, then pull again.",
    "not-fast-forward": "Git could not move this branch straight forward to the remote; nothing was changed.",
    "fast-forward-failed": "Git refused the fast-forward; nothing was changed.",
}

SECRET_EXACT = {".env", ".netrc", ".npmrc", ".pypirc"}
SECRET_ENV_ALLOWED = {".env.example", ".env.sample", ".env.template"}
SECRET_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".keystore")
SECRET_PREFIXES = ("id_rsa", "id_dsa", "id_ecdsa", "id_ed25519")

URL_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*://\S+")
SCP_PATTERN = re.compile(r"\b[\w.-]+@[\w.-]+:\S*")
MERGE_PR_PATTERN = re.compile(r"^Merge pull request #(\d+) from \S+")
SQUASH_PR_PATTERN = re.compile(r"\(#(\d+)\)\s*$")


class Stop(Exception):
    """A safe stop: nothing was changed."""

    def __init__(self, reason: str, paths: list[str] | None = None, detail: str = "") -> None:
        super().__init__(reason)
        self.reason = reason
        self.paths = paths or []
        self.detail = detail


def redact(text: str) -> str:
    """Hide any URL or scp-style remote address (and so any user:token@ part) in git output."""
    text = URL_PATTERN.sub("<remote address hidden>", text)
    return SCP_PATTERN.sub("<remote address hidden>", text)


def git_env() -> dict[str, str]:
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    return env


def run_git(repo: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    """Run one git command in repo with submodule recursion off and prompts disabled."""
    return subprocess.run(
        [*GIT_BASE, *args],
        cwd=repo,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=git_env(),
        check=False,
    )


def out(result: subprocess.CompletedProcess[bytes]) -> str:
    return result.stdout.decode("utf-8", "replace").strip()


def must(repo: Path, *args: str) -> str:
    """Run a read-only git command that is expected to succeed; raise a redacted error otherwise."""
    result = run_git(repo, *args)
    if result.returncode != 0:
        detail = redact(result.stderr.decode("utf-8", "replace").strip())
        raise RuntimeError(f"git {args[0]} failed: {detail}")
    return out(result)


def split_z(data: bytes) -> list[str]:
    return [item.decode("utf-8", "replace") for item in data.split(b"\0") if item]


def same_path(left: Path, right: Path) -> bool:
    return os.path.normcase(str(left.resolve())) == os.path.normcase(str(right.resolve()))


def ahead_behind(repo: Path, upstream_ref: str) -> dict[str, int] | None:
    result = run_git(repo, "rev-list", "--left-right", "--count", f"HEAD...{upstream_ref}")
    if result.returncode != 0:
        return None
    left, right = out(result).split()
    return {"ahead": int(left), "behind": int(right)}


def gitlinks(repo: Path, treeish: str) -> dict[str, str]:
    """Return {path: sha} for every mode-160000 entry in a tree."""
    result = run_git(repo, "ls-tree", "-r", "-z", treeish)
    links: dict[str, str] = {}
    if result.returncode != 0:
        return links
    for record in split_z(result.stdout):
        meta, _, path = record.partition("\t")
        parts = meta.split()
        if len(parts) == 3 and parts[0] == "160000":
            links[path] = parts[2]
    return links


def index_gitlinks(repo: Path) -> set[str]:
    result = run_git(repo, "ls-files", "-s", "-z")
    links: set[str] = set()
    for record in split_z(result.stdout):
        meta, _, path = record.partition("\t")
        if meta.startswith("160000 "):
            links.add(path)
    return links


def looks_secret(path: str) -> bool:
    name = path.rsplit("/", 1)[-1]
    lower = name.lower()
    if lower in SECRET_EXACT:
        return True
    if lower.startswith(".env.") and lower not in SECRET_ENV_ALLOWED:
        return True
    if lower.endswith(SECRET_SUFFIXES):
        return True
    if lower.startswith(SECRET_PREFIXES):
        return True
    if lower.startswith("credentials") and lower.endswith(".json"):
        return True
    return False


def dirty_paths(repo: Path) -> tuple[list[str], list[str]]:
    """Return (changed-or-untracked paths, ignored paths) from porcelain v1 -z, parsing R/C pairs."""
    result = run_git(repo, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignored")
    if result.returncode != 0:
        raise RuntimeError("git status failed: " + redact(result.stderr.decode("utf-8", "replace").strip()))
    fields = result.stdout.split(b"\0")
    changed: list[str] = []
    ignored: list[str] = []
    index = 0
    while index < len(fields):
        record = fields[index].decode("utf-8", "replace")
        index += 1
        if len(record) < 4:
            continue
        code, path = record[:2], record[3:]
        target = ignored if code == "!!" else changed
        target.append(path)
        if code[0] in "RC" or code[1] in "RC":
            if index < len(fields) and fields[index]:
                changed.append(fields[index].decode("utf-8", "replace"))
            index += 1
    return changed, ignored


def overlaps(incoming: str, local: str) -> bool:
    incoming = incoming.rstrip("/")
    local = local.rstrip("/")
    return incoming == local or incoming.startswith(local + "/") or local.startswith(incoming + "/")


def operation_in_progress(repo: Path) -> bool:
    markers = ["MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply"]
    for marker in markers:
        git_path = must(repo, "rev-parse", "--git-path", marker)
        candidate = Path(git_path)
        if not candidate.is_absolute():
            candidate = repo / candidate
        if candidate.exists():
            return True
    return False


def nested_state(nested: Path, pinned: str) -> dict[str, Any]:
    """Compare a hub's pinned SHA with a nested repository's local HEAD, read-only."""
    row: dict[str, Any] = {"pinned": pinned, "nested_head": None, "nested_branch": None}
    top = run_git(nested, "rev-parse", "--show-toplevel") if nested.is_dir() else None
    if top is None or top.returncode != 0 or not same_path(Path(out(top)), nested):
        row["state"] = "not checked out"
        return row
    head = out(run_git(nested, "rev-parse", "HEAD"))
    branch = run_git(nested, "symbolic-ref", "-q", "--short", "HEAD")
    row["nested_head"] = head
    row["nested_branch"] = out(branch) if branch.returncode == 0 else None
    if head == pinned:
        row["state"] = "in step"
    elif run_git(nested, "cat-file", "-e", f"{pinned}^{{commit}}").returncode != 0:
        row["state"] = "pinned commit not in nested repo"
    elif run_git(nested, "merge-base", "--is-ancestor", pinned, head).returncode == 0:
        row["state"] = "hub pointer behind nested"
    elif run_git(nested, "merge-base", "--is-ancestor", head, pinned).returncode == 0:
        row["state"] = "nested behind hub pointer"
    else:
        row["state"] = "split"
    return row


POINTER_ADVICE = {
    "in step": "Nothing to do.",
    "hub pointer behind nested": "The nested repo has newer commits than the hub records; push mode in the nested repo bumps the hub pointer.",
    "nested behind hub pointer": "Run pull mode in that nested repo; never check out the pinned commit.",
    "pinned commit not in nested repo": "Pull the nested repo first, then compare again.",
    "split": "The hub pointer and the nested repo have split; stop and decide by hand.",
    "not checked out": "The nested repo is not checked out here; nothing to compare.",
}


def pointer_table(repo: Path) -> list[dict[str, Any]]:
    rows = []
    for path, pinned in sorted(gitlinks(repo, "HEAD").items()):
        row = nested_state(repo / path, pinned)
        row["path"] = path
        rows.append(row)
    return rows


def parse_config_z(data: bytes) -> dict[str, str]:
    """Parse `git config -z` output (key, newline, value, NUL per entry) so spaces in keys or values survive."""
    entries: dict[str, str] = {}
    for entry in split_z(data):
        key, _, value = entry.partition("\n")
        entries[key] = value
    return entries


def registered_submodule_paths(repo: Path) -> set[str]:
    """Return every submodule path registered in repo's .gitmodules, whatever spaces its name or path holds."""
    registered = run_git(repo, "config", "-z", "-f", ".gitmodules", "--get-regexp", r"^submodule\..*\.path$")
    return set(parse_config_z(registered.stdout).values())


def find_hub(root: Path) -> dict[str, Any] | None:
    """Find an ancestor repository that registers root as a submodule (same test as stage-commit-push)."""
    for ancestor in root.parents:
        if not (ancestor / ".git").exists():
            continue
        top = run_git(ancestor, "rev-parse", "--show-toplevel")
        if top.returncode != 0 or not same_path(Path(out(top)), ancestor):
            continue
        rel = root.relative_to(ancestor).as_posix()
        if not (ancestor / ".gitmodules").is_file():
            continue
        if rel not in registered_submodule_paths(ancestor):
            continue
        entry = gitlinks(ancestor, "HEAD")
        if rel not in entry:
            continue
        row = nested_state(root, entry[rel])
        row["hub"] = str(ancestor)
        row["pointer_path"] = rel
        return row
    return None


def pr_titles(repo: Path, old: str, new: str) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
    raw = run_git(repo, "log", "--format=%H%x00%h%x00%s%x00%b%x1e", f"{old}..{new}").stdout
    commits: list[dict[str, str]] = []
    titles: list[dict[str, Any]] = []
    for chunk in raw.decode("utf-8", "replace").split("\x1e"):
        chunk = chunk.strip("\n")
        if not chunk:
            continue
        parts = chunk.split("\x00")
        if len(parts) < 4:
            continue
        _full, short, subject, body = parts[0], parts[1], parts[2], parts[3]
        commits.append({"sha": short, "subject": subject})
        merge = MERGE_PR_PATTERN.match(subject)
        squash = SQUASH_PR_PATTERN.search(subject)
        if merge:
            first = next((line.strip() for line in body.splitlines() if line.strip()), subject)
            titles.append({"number": int(merge.group(1)), "title": first})
        elif squash:
            titles.append({"number": int(squash.group(1)), "title": subject})
    return commits, titles


def files_arrived(repo: Path, old: str, new: str) -> list[dict[str, str]]:
    fields = split_z(run_git(repo, "-c", "diff.renames=false", "diff", "--name-status", "-z", old, new).stdout)
    return [{"status": fields[i], "path": fields[i + 1]} for i in range(0, len(fields) - 1, 2)]


def normalise_filters(root: Path, paths: list[str]) -> list[str]:
    cleaned = []
    for raw in paths:
        candidate = Path(raw)
        if candidate.is_absolute():
            try:
                raw = candidate.resolve().relative_to(root).as_posix()
            except ValueError:
                raw = candidate.as_posix()
        raw = raw.replace("\\", "/")
        while raw.startswith("./"):
            raw = raw[2:]
        cleaned.append(raw.rstrip("/"))
    return [item for item in cleaned if item]


def pull(repo_arg: Path, path_filters: list[str]) -> dict[str, Any]:
    report: dict[str, Any] = {
        "outcome": None,
        "repo": None,
        "branch": None,
        "upstream": None,
        "remote": None,
        "before": None,
        "after": None,
        "commits": [],
        "files": [],
        "files_other_count": 0,
        "paths_filter": [],
        "pr_titles": [],
        "stop_reason": None,
        "stop_message": None,
        "stop_paths": [],
        "untouched_dirty": [],
        "pointers": [],
        "hub": None,
    }
    try:
        top = run_git(repo_arg, "rev-parse", "--show-toplevel") if repo_arg.is_dir() else None
        if top is None or top.returncode != 0:
            raise Stop("not-a-repo")
        root = Path(out(top)).resolve()
        report["repo"] = str(root)

        branch = run_git(root, "symbolic-ref", "-q", "--short", "HEAD")
        if branch.returncode != 0:
            raise Stop("detached-head")
        branch_name = out(branch)
        report["branch"] = branch_name

        if run_git(root, "rev-parse", "--verify", "-q", "HEAD^{commit}").returncode != 0:
            raise Stop("no-commits")

        remote = out(run_git(root, "config", "--get", f"branch.{branch_name}.remote"))
        upstream_full = run_git(root, "rev-parse", "--symbolic-full-name", "@{upstream}")
        if not remote or remote == "." or upstream_full.returncode != 0 or not out(upstream_full):
            raise Stop("no-upstream")
        upstream_ref = out(upstream_full)
        report["remote"] = remote
        report["upstream"] = out(run_git(root, "rev-parse", "--abbrev-ref", "@{upstream}")) or upstream_ref

        if operation_in_progress(root):
            raise Stop("operation-in-progress")

        old_head = must(root, "rev-parse", "HEAD")
        report["before"] = {"sha": old_head, **(ahead_behind(root, upstream_ref) or {"ahead": None, "behind": None})}

        fetched = run_git(root, "fetch", "--no-recurse-submodules", "--no-prune", remote)
        if fetched.returncode != 0:
            raise Stop("fetch-failed", detail=redact(fetched.stderr.decode("utf-8", "replace").strip()))

        upstream_sha_result = run_git(root, "rev-parse", "--verify", "-q", f"{upstream_ref}^{{commit}}")
        if upstream_sha_result.returncode != 0:
            raise Stop("upstream-missing")
        upstream_sha = out(upstream_sha_result)
        counts = ahead_behind(root, upstream_ref)
        if counts is None:
            raise RuntimeError("could not count commits against the upstream")
        report["after"] = {"sha": old_head, **counts}

        if counts["ahead"] == 0 and counts["behind"] == 0:
            report["outcome"] = "up-to-date"
            report["pointers"] = pointer_table(root)
            report["hub"] = find_hub(root)
            return report
        if counts["ahead"] > 0 and counts["behind"] == 0:
            raise Stop("local-ahead")
        if counts["ahead"] > 0 and counts["behind"] > 0:
            raise Stop("split")

        staged = split_z(run_git(root, "diff", "--cached", "--name-only", "-z").stdout)
        if staged:
            raise Stop("staged-changes", paths=staged)

        links = set(gitlinks(root, "HEAD")) | set(gitlinks(root, upstream_sha)) | index_gitlinks(root)
        incoming_all = split_z(run_git(root, "-c", "diff.renames=false", "diff", "--name-only", "-z", old_head, upstream_sha).stdout)

        secrets = [path for path in incoming_all if looks_secret(path)]
        if secrets:
            raise Stop("secret-gate", paths=secrets)

        incoming = [path for path in incoming_all if path not in links]
        changed, ignored = dirty_paths(root)
        changed = [path for path in changed if path.rstrip("/") not in links]
        ignored = [path for path in ignored if path.rstrip("/") not in links]
        in_the_way = sorted({local for local in changed + ignored for path in incoming if overlaps(path, local)})
        if in_the_way:
            raise Stop("file-in-the-way", paths=in_the_way)
        report["untouched_dirty"] = sorted(set(changed))

        if run_git(root, "merge-base", "--is-ancestor", "HEAD", upstream_sha).returncode != 0:
            raise Stop("not-fast-forward")
        forwarded = run_git(root, "merge", "--ff-only", "--no-stat", "--no-autostash", upstream_sha)
        if forwarded.returncode != 0:
            raise Stop("fast-forward-failed", detail=redact(forwarded.stderr.decode("utf-8", "replace").strip()))

        new_head = must(root, "rev-parse", "HEAD")
        now_branch = out(run_git(root, "symbolic-ref", "-q", "--short", "HEAD"))
        if new_head != upstream_sha or now_branch != branch_name:
            raise RuntimeError("after the fast-forward the branch or commit is not what was expected; inspect by hand")

        report["outcome"] = "fast-forwarded"
        report["after"] = {"sha": new_head, **(ahead_behind(root, upstream_ref) or {"ahead": None, "behind": None})}
        report["commits"], report["pr_titles"] = pr_titles(root, old_head, new_head)
        files = files_arrived(root, old_head, new_head)
        filters = normalise_filters(root, path_filters)
        report["paths_filter"] = filters
        if filters:
            shown = [item for item in files if any(item["path"] == f or item["path"].startswith(f + "/") for f in filters)]
            report["files"] = shown
            report["files_other_count"] = len(files) - len(shown)
        else:
            report["files"] = files
        report["pointers"] = pointer_table(root)
        report["hub"] = find_hub(root)
        return report
    except Stop as stop:
        report["outcome"] = "stopped"
        report["stop_reason"] = stop.reason
        report["stop_message"] = STOP_MESSAGES[stop.reason] + (f" Git said: {stop.detail}" if stop.detail else "")
        report["stop_paths"] = stop.paths
        return report


def short(sha: str | None) -> str:
    return sha[:7] if sha else "--"


def counts_text(state: dict[str, Any] | None) -> str:
    if not state or state.get("ahead") is None:
        return "unknown"
    return f"ahead {state['ahead']}, behind {state['behind']}"


def render(report: dict[str, Any]) -> str:
    lines: list[str] = []
    outcome = report["outcome"]
    if outcome == "fast-forwarded":
        lines.append("GitHub sync pull completed.")
    elif outcome == "up-to-date":
        lines.append("GitHub sync pull: already up to date.")
    elif outcome == "stopped":
        lines.append("GitHub sync pull stopped safely; nothing changed.")
    else:
        lines.append("GitHub sync pull hit an unexpected error.")
    lines.append(f"Repository: {report['repo'] or '--'}")
    lines.append(f"Branch: {report['branch'] or '--'} -> {report['upstream'] or '--'}")
    lines.append(f"Before: {short((report['before'] or {}).get('sha'))} ({counts_text(report['before'])}, last known)")
    if report["after"]:
        lines.append(f"After:  {short(report['after'].get('sha'))} ({counts_text(report['after'])})")
    if outcome == "stopped":
        lines.append(f"Reason: {report['stop_message']}")
        for path in report["stop_paths"]:
            lines.append(f"  - {path}")
    if report["commits"]:
        lines.append(f"Commits arrived ({len(report['commits'])}):")
        lines.extend(f"  - {item['sha']} {item['subject']}" for item in report["commits"])
    if report["pr_titles"]:
        lines.append("Pull requests:")
        lines.extend(f"  - #{item['number']} {item['title']}" for item in report["pr_titles"])
    if outcome == "fast-forwarded":
        label = "Files arrived"
        if report["paths_filter"]:
            label += " (limited to: " + ", ".join(report["paths_filter"]) + ")"
        lines.append(f"{label} ({len(report['files'])}):")
        lines.extend(f"  - {item['status']} {item['path']}" for item in report["files"])
        if report["paths_filter"]:
            lines.append(
                f"{report['files_other_count']} other file(s) also arrived, because a fast-forward always moves the whole branch."
            )
        if report["untouched_dirty"]:
            lines.append("Local changes left untouched:")
            shown = report["untouched_dirty"][:20]
            lines.extend(f"  - {path}" for path in shown)
            if len(report["untouched_dirty"]) > len(shown):
                lines.append(f"  ... and {len(report['untouched_dirty']) - len(shown)} more")
    if report["pointers"]:
        lines.append("Submodule pointers (hub pinned vs nested local HEAD):")
        rows = [("Nested path", "Pinned", "Nested HEAD", "Branch", "State")]
        for row in report["pointers"]:
            rows.append((row["path"], short(row["pinned"]), short(row["nested_head"]), row["nested_branch"] or "--", row["state"]))
        widths = [max(len(r[i]) for r in rows) for i in range(5)]
        fmt = lambda r: "| " + " | ".join(r[i].ljust(widths[i]) for i in range(5)) + " |"  # noqa: E731
        lines.append(fmt(rows[0]))
        lines.append("| " + " | ".join("-" * w for w in widths) + " |")
        lines.extend(fmt(r) for r in rows[1:])
        for row in report["pointers"]:
            if row["state"] != "in step":
                lines.append(f"  {row['path']}: {POINTER_ADVICE[row['state']]}")
    if report["hub"]:
        hub = report["hub"]
        lines.append(f"Hub: {hub['hub']} records {hub['pointer_path']} at {short(hub['pinned'])}; this repo is now at {short(hub['nested_head'])} ({hub['state']}).")
        lines.append("Run pull mode in the hub last. Pull mode never moves a nested repo off its branch.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Fast-forward-only pull for github-sync pull mode.")
    parser.add_argument("--repo", default=".", help="repository path (default: current directory)")
    parser.add_argument("--paths", nargs="*", default=[], help="limit the files-arrived list to these paths")
    parser.add_argument("--json", action="store_true", help="print one JSON object instead of the plain report")
    args = parser.parse_args(argv)
    try:
        report = pull(Path(args.repo), args.paths)
    except Exception as error:  # noqa: BLE001 - report any unexpected failure plainly
        message = redact(str(error))
        if args.json:
            print(json.dumps({"outcome": "error", "error": message}, ensure_ascii=False))
        else:
            print(f"GitHub sync pull hit an unexpected error: {message}")
        return EXIT_ERROR
    print(json.dumps(report, ensure_ascii=False, indent=2) if args.json else render(report))
    return EXIT_STOPPED if report["outcome"] == "stopped" else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
