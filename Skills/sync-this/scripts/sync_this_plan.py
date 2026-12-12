"""Read-only planner for the sync-this skill.

Given the current folder and the workspace names the user gave, it prints the
ordered sync plan as JSON: which workspaces run, in what order, whether each one
runs or skips its wiki step, whether its GitHub step carries the `no hub sync`
opt-out, and the single hub-pointer step at the end.

It changes nothing. It runs only read-only Git commands (`rev-parse`,
`config -f <file> -z --get-regexp`, `ls-files --stage -z`) with optional locks
off, never `git status`, and never writes a file.

The hub is found the same way stage-commit-push finds it: a repository whose
`.gitmodules` registers a path that is also a mode-160000 entry in its index.
`.gitmodules` is read with `-z`, so names and paths that contain spaces stay
whole (never split a `--get-regexp` line at its first space).

Exit codes: 0 an ok plan; 1 a stop plan (nothing may run); 2 an operational
error (JSON with an error message is still printed where possible).
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any


EXIT_OK = 0
EXIT_STOP = 1
EXIT_ERROR = 2

HUB_WORD = "hub"
GITHUB_COMMAND = "github-sync all"


class PlanError(Exception):
    """An operational failure: the plan cannot be trusted."""


class Stop(Exception):
    """A safe stop: the run must not start."""

    def __init__(self, reason: str, message: str, valid_names: list[str] | None = None) -> None:
        super().__init__(message)
        self.reason = reason
        self.message = message
        self.valid_names = valid_names or []


def git_env() -> dict[str, str]:
    env = os.environ.copy()
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["GIT_TERMINAL_PROMPT"] = "0"
    return env


def run_git(cwd: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    """Run one read-only git command in cwd."""
    try:
        return subprocess.run(
            ["git", *args],
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=git_env(),
            check=False,
        )
    except FileNotFoundError as exc:
        raise PlanError("git was not found on this machine") from exc
    except OSError as exc:
        raise PlanError(f"could not run git in {cwd}: {exc}") from exc


def canon(path: Path | str) -> str:
    """Comparable form of a path: real, absolute and case-normalised for the platform."""
    return os.path.normcase(os.path.realpath(str(path)))


def repo_top(folder: Path) -> Path | None:
    """Return the repository top that contains folder, or None when it is not in a repository."""
    if not folder.is_dir():
        return None
    result = run_git(folder, "rev-parse", "--show-toplevel")
    if result.returncode != 0:
        return None
    text = result.stdout.decode("utf-8", "replace").strip()
    return Path(text) if text else None


def is_repo_top(folder: Path) -> bool:
    top = repo_top(folder)
    return top is not None and canon(top) == canon(folder)


def gitmodules_paths(repo: Path) -> list[tuple[str, str]]:
    """Return (submodule name, registered path) pairs from repo/.gitmodules, read with -z."""
    if not (repo / ".gitmodules").is_file():
        return []
    result = run_git(repo, "config", "-f", ".gitmodules", "-z", "--get-regexp", r"^submodule\..*\.path$")
    if result.returncode == 1:
        return []  # no matching keys
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", "replace").strip()
        raise PlanError(f"could not read .gitmodules in {repo}: {detail}")
    pairs: list[tuple[str, str]] = []
    for record in result.stdout.split(b"\0"):
        if not record:
            continue
        key, sep, value = record.decode("utf-8", "replace").partition("\n")
        if not sep:
            continue
        prefix, suffix = "submodule.", ".path"
        if not (key.startswith(prefix) and key.endswith(suffix)):
            continue
        name = key[len(prefix):-len(suffix)]
        path = value.strip().replace("\\", "/").strip("/")
        if path:
            pairs.append((name, path))
    return pairs


def gitlink_paths(repo: Path) -> set[str]:
    """Return every mode-160000 path in repo's index."""
    result = run_git(repo, "ls-files", "--stage", "-z")
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", "replace").strip()
        raise PlanError(f"could not list tracked entries in {repo}: {detail}")
    links: set[str] = set()
    for record in result.stdout.split(b"\0"):
        if not record:
            continue
        meta, sep, path = record.decode("utf-8", "replace").partition("\t")
        if sep and meta.startswith("160000 "):
            links.add(path)
    return links


def registered_submodules(repo: Path) -> list[dict[str, str]]:
    """Submodules that pass the stage-commit-push test: registered in .gitmodules and mode 160000."""
    pairs = gitmodules_paths(repo)
    if not pairs:
        return []
    links = gitlink_paths(repo)
    found: list[dict[str, str]] = []
    seen: set[str] = set()
    for name, path in pairs:
        if path in links and path not in seen:
            seen.add(path)
            found.append({"name": name, "path": path, "folder": path.rsplit("/", 1)[-1]})
    return found


def find_hub(current: Path) -> tuple[Path, str] | None:
    """Find the nearest ancestor repository that registers current (stage-commit-push test)."""
    current_canon = canon(current)
    for ancestor in current.parents:
        if not (ancestor / ".git").exists() or not (ancestor / ".gitmodules").is_file():
            continue
        if not is_repo_top(ancestor):
            continue
        try:
            rel = Path(os.path.relpath(current_canon, canon(ancestor))).as_posix()
        except ValueError:
            continue
        for module in registered_submodules(ancestor):
            if os.path.normcase(module["path"]) == os.path.normcase(rel):
                return ancestor, module["path"]
    return None


def fold(text: str) -> str:
    return text.strip().replace("\\", "/").strip("/").casefold()


def valid_name_list(modules: list[dict[str, str]]) -> list[str]:
    """Folder names of the registered workspaces (full path where a folder name repeats), plus hub."""
    counts: dict[str, int] = {}
    for module in modules:
        key = module["folder"].casefold()
        counts[key] = counts.get(key, 0) + 1
    names = [m["folder"] if counts[m["folder"].casefold()] == 1 else m["path"] for m in modules]
    return sorted(set(names), key=str.casefold) + [HUB_WORD]


def wiki_step(path: Path) -> dict[str, Any]:
    if (path / "wiki" / "wiki-schema.md").is_file():
        return {"action": "run", "mode": "workspace-full", "note": None}
    return {"action": "skip", "mode": None, "note": "no wiki/wiki-schema.md; wiki step skipped"}


def make_step(order: int, name: str, path: Path, relative: str | None, is_hub: bool, no_hub_sync: bool) -> dict[str, Any]:
    return {
        "order": order,
        "workspace": name,
        "path": str(path),
        "relative_path": relative,
        "is_hub": is_hub,
        "wiki": wiki_step(path),
        "github_sync": {"command": GITHUB_COMMAND, "no_hub_sync": no_hub_sync},
    }


def resolve_names(names: list[str], hub: Path, modules: list[dict[str, str]]) -> list[dict[str, str] | None]:
    """Map each given name to one registered submodule (or None for the hub). Duplicates collapse."""
    valid = valid_name_list(modules)
    hub_words = {HUB_WORD, hub.name.casefold()}
    chosen: list[dict[str, str] | None] = []
    seen: set[str] = set()
    for raw in names:
        wanted = fold(raw)
        matches: dict[str, dict[str, str] | None] = {}
        if wanted and wanted in hub_words:
            matches["."] = None
        for module in modules:
            if wanted and wanted in {module["name"].casefold(), module["folder"].casefold(), fold(module["path"])}:
                matches[module["path"]] = module
        if not matches:
            raise Stop(
                "unknown-name",
                f"Unknown workspace name '{raw}'. Valid names: {', '.join(valid)}. Nothing was changed.",
                valid,
            )
        if len(matches) > 1:
            options = ", ".join("hub" if key == "." else key for key in matches)
            raise Stop(
                "ambiguous-name",
                f"The name '{raw}' matches more than one workspace ({options}); name it by its full path. "
                f"Valid names: {', '.join(valid)}. Nothing was changed.",
                valid,
            )
        key, module = next(iter(matches.items()))
        if key not in seen:
            seen.add(key)
            chosen.append(module)
    return chosen


def order_nested(modules: list[dict[str, str]]) -> list[dict[str, str]]:
    """Keep the given order, except that a workspace inside another named one goes first."""
    ordered: list[dict[str, str]] = []
    for module in modules:
        position = len(ordered)
        for index, placed in enumerate(ordered):
            if module["path"].startswith(placed["path"] + "/"):
                position = index
                break
        ordered.insert(position, module)
    return ordered


def empty_result(names: list[str] | None) -> dict[str, Any]:
    return {
        "status": "ok",
        "mode": None,
        "current_repo": None,
        "hub": None,
        "requested_names": list(names) if names is not None else [],
        "steps": [],
        "final_pointer_step": None,
        "stop": None,
        "error": None,
        "changes_made": False,
    }


def plan(cwd: Path, names: list[str] | None, result: dict[str, Any]) -> dict[str, Any]:
    """Fill result with the plan. Raises Stop or PlanError; result keeps what was learned so far."""
    if not cwd.is_dir():
        raise PlanError(f"the folder to plan from does not exist: {cwd}")

    top = repo_top(cwd)
    if top is None:
        raise Stop("not-a-repo", "This folder is not inside a Git repository, so there is nothing to sync. Nothing was changed.")
    current = Path(os.path.realpath(str(top)))
    result["current_repo"] = str(current)

    hub_hit = find_hub(current)
    own_modules = [] if hub_hit else registered_submodules(current)
    if hub_hit:
        mode = "nested"
    elif own_modules:
        mode = "hub"
    else:
        mode = "standalone"
    result["mode"] = mode

    if mode != "hub":
        own = current.name.casefold()
        for raw in names or []:
            if fold(raw) != own:
                raise Stop(
                    "names-outside-hub",
                    f"Workspace names work only from the hub; '{raw}' was given in {current.name}. "
                    "Run sync-this with no names here, or run it from the hub. Nothing was changed.",
                    [current.name],
                )
        if mode == "nested":
            hub_path, rel = hub_hit  # type: ignore[misc]
            result["hub"] = str(hub_path)
            result["steps"] = [make_step(1, current.name, current, rel, False, False)]
            result["final_pointer_step"] = {
                "action": "automatic-in-github-sync",
                "hub": str(hub_path),
                "paths": [rel],
                "note": "Run in a single nested workspace, github-sync keeps its normal automatic hub-pointer sync.",
            }
        else:
            result["steps"] = [make_step(1, current.name, current, None, False, False)]
            result["final_pointer_step"] = {
                "action": "not-applicable",
                "paths": [],
                "note": "No hub registers this repository, so there is no hub pointer to update.",
            }
        return result

    hub = current
    result["hub"] = str(hub)
    if not names:
        result["steps"] = [make_step(1, hub.name, hub, ".", True, False)]
        result["final_pointer_step"] = {
            "action": "carried-by-hub-github-sync",
            "paths": [],
            "note": "Hub only: its own github-sync all commits any pointer already moved.",
        }
        return result

    chosen = resolve_names(names, hub, own_modules)
    nested = [module for module in chosen if module is not None]
    hub_named = any(module is None for module in chosen)
    valid = valid_name_list(own_modules)
    for module in nested:
        folder = hub / module["path"]
        if not is_repo_top(folder):
            raise Stop(
                "not-checked-out",
                f"The workspace '{module['folder']}' ({module['path']}) is not checked out here as its own repository. "
                "Nothing was changed.",
                valid,
            )

    steps: list[dict[str, Any]] = []
    for module in order_nested(nested):
        folder = Path(os.path.realpath(str(hub / module["path"])))
        steps.append(make_step(len(steps) + 1, module["folder"], folder, module["path"], False, True))
    paths = [step["relative_path"] for step in steps]
    if hub_named:
        steps.append(make_step(len(steps) + 1, hub.name, hub, ".", True, False))
        final = {
            "action": "carried-by-hub-github-sync",
            "paths": paths,
            "note": "The hub runs last; its own github-sync all carries the pointer updates.",
        }
    else:
        final = {
            "action": "pointer-only-commit",
            "via": "stage-commit-push particular",
            "paths": paths,
            "note": "One pointer-only hub commit and push with exactly these paths; if no pointer moved, nothing to commit.",
        }
    result["steps"] = steps
    result["final_pointer_step"] = final
    return result


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(description="Print the read-only sync-this plan as JSON.")
    parser.add_argument("--cwd", default=os.getcwd(), help="folder to plan from (default: current folder)")
    parser.add_argument("--names", nargs="+", default=None, help="workspace names; each argument is one name")
    args = parser.parse_args(argv)

    output = empty_result(args.names)
    try:
        plan(Path(args.cwd), args.names, output)
        code = EXIT_OK
    except Stop as stop:
        output.update(status="stop", steps=[], final_pointer_step=None)
        output["stop"] = {"reason": stop.reason, "message": stop.message, "valid_names": stop.valid_names}
        code = EXIT_STOP
    except PlanError as exc:
        output.update(status="error", steps=[], final_pointer_step=None, error=str(exc))
        code = EXIT_ERROR
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
