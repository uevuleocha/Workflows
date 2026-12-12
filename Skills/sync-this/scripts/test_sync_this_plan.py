"""Disposable-repository tests for sync-this's read-only planner.

Builds a throwaway hub with registered nested repositories (some with spaces in
their names) under the workspace tmp/ folder, runs scripts/sync_this_plan.py
against it in every required scenario, and proves from a full before/after hash
of the fixture that the planner changed nothing. No network, no remotes, no
pushes, no real accounts. The fixture is removed afterward.

Run: python -B -X utf8 scripts/test_sync_this_plan.py
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from typing import Any


SKILL_DIR = Path(__file__).resolve().parents[1]
PLANNER = SKILL_DIR / "scripts" / "sync_this_plan.py"
WORKSPACE = Path(__file__).resolve().parents[3]
TMP_ROOT = WORKSPACE / "tmp"

HUB_NAME = "Uzzys Universe"
WORKFLOWS = "MilkyWay/Tools/Workflows"
ECOSYSTEM = "MilkyWay/Trading/Uzzy Ecosystem"
HAVEN = "MilkyWay/Family/Console Haven"
NOTES_A = "MilkyWay/Family/Notes"
NOTES_B = "MilkyWay/Mastery/Notes"
UTILITIES = "MilkyWay/Tools/Utilities"  # registered, then deinitialised: not checked out
DECOY = "MilkyWay/Decoy/Stray"  # has its own .git, never registered


# ---------------------------------------------------------------- fixture


def remove_tree(path: Path) -> None:
    def make_writable(func, target, _info):  # type: ignore[no-untyped-def]
        os.chmod(target, stat.S_IWRITE)
        func(target)

    if not path.exists():
        return
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=make_writable)
    else:
        shutil.rmtree(path, onerror=make_writable)


class Fixture:
    def __init__(self, root: Path) -> None:
        self.root = root
        config = root / "isolated-gitconfig"
        config.write_text("[init]\n\tdefaultBranch = main\n[protocol \"file\"]\n\tallow = always\n", encoding="utf-8")
        self.env = os.environ.copy()
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
            self.env.pop(key, None)
        self.env.update(
            {
                "GIT_CONFIG_GLOBAL": str(config),
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_TERMINAL_PROMPT": "0",
                "GIT_CEILING_DIRECTORIES": str(root.parent.resolve()),
                "GIT_AUTHOR_NAME": "Sync Fixture",
                "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
                "GIT_COMMITTER_NAME": "Sync Fixture",
                "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            }
        )
        self.hub = root / HUB_NAME

    def git(self, repo: Path, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=self.env)
        if result.returncode != 0:
            raise AssertionError(f"git {' '.join(args)} failed in {repo}: {result.stderr.decode(errors='replace')}")
        return result.stdout.decode("utf-8", "replace")

    def make_repo(self, path: Path, wiki: bool) -> Path:
        path.mkdir(parents=True)
        self.git(path, "init", "-q")
        (path / "README.md").write_text(f"# {path.name}\n", encoding="utf-8")
        if wiki:
            (path / "wiki").mkdir()
            (path / "wiki" / "wiki-schema.md").write_text("# Fake wiki schema\n", encoding="utf-8")
        self.git(path, "add", "-A")
        self.git(path, "commit", "-q", "-m", "Initial fake commit")
        return path

    def build(self) -> None:
        sources = self.root / "sources"
        specs = [
            (WORKFLOWS, True),
            (ECOSYSTEM, True),
            (HAVEN, False),
            (NOTES_A, False),
            (NOTES_B, True),
            (UTILITIES, False),
        ]
        self.make_repo(self.hub, wiki=True)
        for index, (rel, wiki) in enumerate(specs):
            source = self.make_repo(sources / f"{index}) {rel.rsplit('/', 1)[-1]}", wiki)
            self.git(self.hub, "-c", "protocol.file.allow=always", "submodule", "add", "-q", str(source), rel)
        self.git(self.hub, "commit", "-q", "-m", "Register fake workspaces")
        self.git(self.hub, "submodule", "deinit", "-q", "-f", UTILITIES)
        self.make_repo(self.hub / DECOY, wiki=True)
        self.standalone = self.make_repo(self.root / "Standalone Repo", wiki=False)
        self.plain = self.root / "plain-folder"
        self.plain.mkdir()


def snapshot(root: Path) -> dict[str, str]:
    """Hash every file and directory path and every file's bytes under root, .git directories included."""
    state: dict[str, str] = {}
    for folder, dirs, files in os.walk(root):
        dirs.sort()
        rel_folder = Path(folder).relative_to(root).as_posix()
        state[f"dir:{rel_folder}"] = ""
        for name in sorted(files):
            full = Path(folder) / name
            state[f"file:{(Path(rel_folder) / name).as_posix()}"] = hashlib.sha256(full.read_bytes()).hexdigest()
    return state


def run_plan(fixture: Fixture, cwd: Path | str, names: list[str] | None = None) -> tuple[int, dict[str, Any]]:
    """Run the planner as a subprocess and prove it changed nothing in the fixture."""
    before = snapshot(fixture.root)
    command = [sys.executable, "-B", "-X", "utf8", str(PLANNER), "--cwd", str(cwd)]
    if names is not None:
        command += ["--names", *names]
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=fixture.env)
    after = snapshot(fixture.root)
    assert before == after, f"planner changed the fixture for names={names!r}"
    try:
        data = json.loads(result.stdout.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise AssertionError(f"planner printed no JSON: {result.stdout!r} {result.stderr!r}") from exc
    assert data["changes_made"] is False
    return result.returncode, data


def ok_plan(fixture: Fixture, cwd: Path, names: list[str] | None = None) -> dict[str, Any]:
    code, data = run_plan(fixture, cwd, names)
    assert code == 0 and data["status"] == "ok", f"expected ok plan, got {code}: {json.dumps(data, indent=2)}"
    assert data["stop"] is None
    assert isinstance(data["final_pointer_step"], dict), "exactly one final pointer step is required"
    assert [step["order"] for step in data["steps"]] == list(range(1, len(data["steps"]) + 1))
    hub_positions = [i for i, step in enumerate(data["steps"]) if step["is_hub"]]
    assert len(hub_positions) <= 1
    if hub_positions:
        assert hub_positions[0] == len(data["steps"]) - 1, "the hub must always run last"
    for step in data["steps"]:
        assert step["github_sync"]["command"] == "github-sync all"
    return data


def stop_plan(fixture: Fixture, cwd: Path, names: list[str] | None, reason: str) -> dict[str, Any]:
    code, data = run_plan(fixture, cwd, names)
    assert code == 1 and data["status"] == "stop", f"expected stop, got {code}: {json.dumps(data, indent=2)}"
    assert data["stop"]["reason"] == reason, data["stop"]
    assert data["steps"] == [] and data["final_pointer_step"] is None
    return data


def rels(data: dict[str, Any]) -> list[str | None]:
    return [step["relative_path"] for step in data["steps"]]


# ---------------------------------------------------------------- scenarios


def scenario_hub_no_names(fx: Fixture) -> None:
    for cwd in (fx.hub, fx.hub / "MilkyWay"):
        data = ok_plan(fx, cwd)
        assert data["mode"] == "hub"
        assert len(data["steps"]) == 1 and data["steps"][0]["is_hub"] and rels(data) == ["."]
        assert data["steps"][0]["workspace"] == HUB_NAME
        assert data["steps"][0]["github_sync"]["no_hub_sync"] is False
        assert data["final_pointer_step"]["action"] == "carried-by-hub-github-sync"
    print("hub with no names: hub only, one pointer step")


def scenario_one_from_hub(fx: Fixture) -> None:
    data = ok_plan(fx, fx.hub, ["Workflows"])
    assert rels(data) == [WORKFLOWS]
    assert data["steps"][0]["github_sync"]["no_hub_sync"] is True
    final = data["final_pointer_step"]
    assert final["action"] == "pointer-only-commit" and final["via"] == "stage-commit-push particular"
    assert final["paths"] == [WORKFLOWS]
    print("one workspace from the hub: no hub sync, one pointer-only commit with its exact path")


def scenario_several_hub_first(fx: Fixture) -> None:
    data = ok_plan(fx, fx.hub, ["hub", "Workflows", "Uzzy Ecosystem"])
    assert rels(data) == [WORKFLOWS, ECOSYSTEM, "."]
    assert [s["github_sync"]["no_hub_sync"] for s in data["steps"]] == [True, True, False]
    final = data["final_pointer_step"]
    assert final["action"] == "carried-by-hub-github-sync" and final["paths"] == [WORKFLOWS, ECOSYSTEM]
    # The hub named by its own folder name (with a space, any case) also runs last.
    data = ok_plan(fx, fx.hub, ["UZZYS UNIVERSE", "console haven"])
    assert rels(data) == [HAVEN, "."]
    assert data["final_pointer_step"]["paths"] == [HAVEN]
    print("several with the hub named first: hub still last, every nested run no hub sync, one pointer step")


def scenario_several_without_hub(fx: Fixture) -> None:
    data = ok_plan(fx, fx.hub, ["Console Haven", "Workflows", "uzzy ecosystem"])
    assert rels(data) == [HAVEN, WORKFLOWS, ECOSYSTEM], "given order must be kept"
    assert all(step["github_sync"]["no_hub_sync"] for step in data["steps"])
    assert not any(step["is_hub"] for step in data["steps"])
    final = data["final_pointer_step"]
    assert final["action"] == "pointer-only-commit" and final["paths"] == [HAVEN, WORKFLOWS, ECOSYSTEM]
    print("several without the hub: one pointer-only commit at the end with every path")


def scenario_inside_nested(fx: Fixture) -> None:
    nested = fx.hub / ECOSYSTEM
    for names in (None, ["uzzy ecosystem"]):
        data = ok_plan(fx, nested, names)
        assert data["mode"] == "nested"
        assert len(data["steps"]) == 1 and data["steps"][0]["workspace"] == "Uzzy Ecosystem"
        assert data["steps"][0]["github_sync"]["no_hub_sync"] is False
        final = data["final_pointer_step"]
        assert final["action"] == "automatic-in-github-sync" and final["paths"] == [ECOSYSTEM]
        assert os.path.normcase(os.path.realpath(final["hub"])) == os.path.normcase(os.path.realpath(fx.hub))
    print("inside a nested workspace: that workspace only, automatic hub-pointer sync kept")


def scenario_names_with_spaces(fx: Fixture) -> None:
    data = ok_plan(fx, fx.hub, ["uzzy ecosystem", "CONSOLE HAVEN"])
    assert [s["workspace"] for s in data["steps"]] == ["Uzzy Ecosystem", "Console Haven"]
    assert rels(data) == [ECOSYSTEM, HAVEN]
    assert data["requested_names"] == ["uzzy ecosystem", "CONSOLE HAVEN"]
    assert Path(data["steps"][0]["path"]).name == "Uzzy Ecosystem"
    # Full registered path (either slash) and duplicates collapse to one step.
    data = ok_plan(fx, fx.hub, ["milkyway/trading/uzzy ecosystem", "MilkyWay\\Trading\\Uzzy Ecosystem", "Uzzy Ecosystem"])
    assert rels(data) == [ECOSYSTEM]
    print("names with spaces in any case map correctly and keep the space")


def scenario_unknown_name(fx: Fixture) -> None:
    for name in ("Nope", "Stray"):  # Stray is an unregistered decoy repository
        data = stop_plan(fx, fx.hub, ["Workflows", name], "unknown-name")
        valid = data["stop"]["valid_names"]
        for expected in ("Workflows", "Uzzy Ecosystem", "Console Haven", "hub", NOTES_A, NOTES_B):
            assert expected in valid, f"valid names lack {expected}: {valid}"
        assert "Stray" not in valid
        assert "Uzzy Ecosystem" in data["stop"]["message"]
    print("unknown name: stop before any change, valid names listed")


def scenario_ambiguous_name(fx: Fixture) -> None:
    data = stop_plan(fx, fx.hub, ["notes"], "ambiguous-name")
    assert NOTES_A in data["stop"]["message"] and NOTES_B in data["stop"]["message"]
    data = ok_plan(fx, fx.hub, [NOTES_B])
    assert rels(data) == [NOTES_B]
    print("ambiguous name: stop before any change; the full path resolves it")


def scenario_no_wiki(fx: Fixture) -> None:
    data = ok_plan(fx, fx.hub, ["Console Haven", "Workflows"])
    haven, workflows = data["steps"]
    assert haven["wiki"]["action"] == "skip" and "wiki-schema.md" in haven["wiki"]["note"]
    assert haven["github_sync"]["command"] == "github-sync all"
    assert workflows["wiki"]["action"] == "run" and workflows["wiki"]["mode"] == "workspace-full"
    print("workspace without wiki schema: wiki skipped with a note, GitHub step kept")


def scenario_names_outside_hub(fx: Fixture) -> None:
    stop_plan(fx, fx.hub / ECOSYSTEM, ["Workflows"], "names-outside-hub")
    stop_plan(fx, fx.hub / ECOSYSTEM, ["hub"], "names-outside-hub")
    stop_plan(fx, fx.standalone, ["Workflows"], "names-outside-hub")
    print("names given outside the hub: stop before any change")


def scenario_standalone(fx: Fixture) -> None:
    data = ok_plan(fx, fx.standalone)
    assert data["mode"] == "standalone" and data["hub"] is None
    assert len(data["steps"]) == 1 and data["steps"][0]["relative_path"] is None
    assert data["steps"][0]["github_sync"]["no_hub_sync"] is False
    assert data["final_pointer_step"]["action"] == "not-applicable"
    print("standalone repository: that repository only, pointer step not applicable")


def scenario_not_checked_out(fx: Fixture) -> None:
    data = stop_plan(fx, fx.hub, ["Workflows", "Utilities"], "not-checked-out")
    assert "Utilities" in data["stop"]["message"]
    print("named workspace not checked out: stop before any change")


def scenario_not_a_repo_and_error(fx: Fixture) -> None:
    stop_plan(fx, fx.plain, None, "not-a-repo")
    code, data = run_plan(fx, fx.root / "missing-folder")
    assert code == 2 and data["status"] == "error" and data["error"]
    print("not a repository stops; a missing folder is an operational error (exit 2)")


# ---------------------------------------------------------------- static checks


MACHINE_PATH = re.compile(r"[A-Za-z]:\\|/Users/|/home/")


def check_no_machine_paths() -> None:
    files = [PLANNER, SKILL_DIR / "SKILL.md", SKILL_DIR / "README.md", SKILL_DIR / "agents" / "openai.yaml"]
    for path in files:
        text = path.read_text(encoding="utf-8")
        hit = MACHINE_PATH.search(text)
        assert hit is None, f"machine path in {path.name}: {hit.group(0)!r}"
    print("no hard-coded machine paths in the skill files")


def check_skill_contract() -> None:
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    frontmatter = text.split("---", 2)[1]
    lines = frontmatter.strip().splitlines()
    assert "name: sync-this" in lines
    description = next(line for line in lines if line.startswith("description: "))[len("description: "):]
    assert ": " not in description and len(description) <= 1024
    for trigger in ("/sync-this", "use sync-this", "sync this"):
        assert trigger in description, f"description lacks trigger: {trigger}"
    for fragment in (
        "## Markdown Table Alignment",
        "**All Markdown tables must be visually pipe-aligned.**",
        "no hub sync",
        "hub always",
        "scripts/sync_this_plan.py",
        "stage-commit-push",
        "wiki/wiki-schema.md",
        "-z",
    ):
        assert fragment in text, f"SKILL.md lacks: {fragment}"
    readme = (SKILL_DIR / "README.md").read_text(encoding="utf-8")
    for related in ("`wiki-sync`", "`github-sync`", "`stage-commit-push`"):
        assert related in readme, f"README.md lacks related skill {related}"
    yaml_text = (SKILL_DIR / "agents" / "openai.yaml").read_text(encoding="utf-8")
    assert "$sync-this" in yaml_text and "allow_implicit_invocation: false" in yaml_text
    print("SKILL.md, README.md and openai.yaml contract checks passed")


# ---------------------------------------------------------------- main


def main() -> int:
    check_no_machine_paths()
    check_skill_contract()
    TMP_ROOT.mkdir(exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix="sync-this-fixture-", dir=TMP_ROOT))
    try:
        fixture = Fixture(root)
        fixture.build()
        for scenario in (
            scenario_hub_no_names,
            scenario_one_from_hub,
            scenario_several_hub_first,
            scenario_several_without_hub,
            scenario_inside_nested,
            scenario_names_with_spaces,
            scenario_unknown_name,
            scenario_ambiguous_name,
            scenario_no_wiki,
            scenario_names_outside_hub,
            scenario_standalone,
            scenario_not_checked_out,
            scenario_not_a_repo_and_error,
        ):
            scenario(fixture)
    finally:
        remove_tree(root)
    assert not root.exists(), "fixture was not removed"
    print("all sync-this plan scenarios passed")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
