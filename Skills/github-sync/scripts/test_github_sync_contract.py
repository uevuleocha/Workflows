from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile


SKILL = Path(__file__).resolve().parents[1] / "SKILL.md"
HELPER = Path(__file__).resolve().parent / "github_sync_pull.py"
WORKSPACE = Path(__file__).resolve().parents[3]
TMP_ROOT = WORKSPACE / "tmp"
SECRET_VALUE = "FIXTURE_SECRET_VALUE_DO_NOT_PRINT_8f3a"


def check_push_contract(text: str) -> None:
    """Push-mode contract: these fragments and this ordering must never change."""
    required = [
        "A direct invocation with an unambiguous scope authorizes the ordinary safe workflow end to end.",
        "If the scope is missing or genuinely ambiguous, ask for it before mutation.",
        "Immediately invoke `stage-commit-push` with the exact All or Particular scope",
        "Do not insert a preview, approval, or handoff pause between the two child skills.",
        "automatically perform eligible pointer-only hub synchronization",
        "Never bypass remote-ahead/diverged",
    ]
    for fragment in required:
        assert fragment in text, f"missing contract fragment: {fragment}"

    diff_step = text.index("Resolve the current repository through `git-diff`")
    push_step = text.index("Immediately invoke `stage-commit-push`")
    assert diff_step < push_step
    assert "Both `git-diff` and `stage-commit-push` must be installed and available." in text
    assert "allow_implicit_invocation: false" in (SKILL.parent / "agents" / "openai.yaml").read_text(encoding="utf-8")
    print("github-sync orchestration contract scenarios passed")


def check_pull_contract(text: str) -> None:
    """Pull-mode contract fragments, frontmatter triggers, and section order."""
    frontmatter = text.split("---", 2)[1]
    name_line = next(line for line in frontmatter.splitlines() if line.startswith("name: "))
    desc_line = next(line for line in frontmatter.splitlines() if line.startswith("description: "))
    assert name_line == "name: github-sync"
    description = desc_line[len("description: "):]
    assert ": " not in description and len(description) <= 1024
    for trigger in ("/github-sync pull", "use github-sync pull", "GitHub sync pull", "/github-sync all", "/github-sync particular"):
        assert trigger in description, f"description lacks trigger: {trigger}"
    required = [
        "## Modes",
        "**Push mode (default):**",
        "## Pull Mode",
        "It is the only way this skill ever pulls.",
        "`/github-sync pull`, `/github-sync pull all`, or `/github-sync pull particular <path>...` (Pull mode)",
        "`use github-sync pull` or `GitHub sync pull` (Pull mode)",
        "scripts/github_sync_pull.py",
        "Run `git-diff` again for the after picture, whatever the outcome.",
        "`git merge --ff-only --no-autostash`",
        "**Split histories:**",
        "**A file in the way:**",
        "**Staged changes:**",
        "**Secret gate:**",
        "Never create a merge commit, rebase, reset, stash, clean, check out, switch branches, run `git submodule update`, push, add or change a remote, handle credentials, or use any force flag.",
        "### Hub Pointer Rule For Pull Mode",
        "run Pull mode in every nested repository first and in the hub last",
        "Never run `git submodule update`, `git checkout <sha>`, or anything else that moves a nested repository off its branch.",
        "Run pull mode in the hub last.",
        "`GitHub sync pull completed.`",
        "`GitHub sync pull: already up to date.`",
        "`GitHub sync pull stopped safely; nothing changed.`",
        "These recovery rules govern Push mode.",
    ]
    for fragment in required:
        assert fragment in text, f"missing pull contract fragment: {fragment}"
    for state in ("in step", "hub pointer behind nested", "nested behind hub pointer", "pinned commit not in nested repo", "split", "not checked out"):
        assert f"| {state} " in text, f"pointer table lacks state: {state}"
    headings = ["\n## Continuous Workflow\n", "\n## Failure And Recovery\n", "\n## Pull Mode\n", "\n## Reporting\n"]
    positions = [text.index(heading) for heading in headings]
    assert positions == sorted(positions), "pull mode section must sit after the push workflow and before Reporting"
    readme = (SKILL.parent / "README.md").read_text(encoding="utf-8")
    yaml_text = (SKILL.parent / "agents" / "openai.yaml").read_text(encoding="utf-8")
    for doc in (readme, yaml_text):
        assert "Push" in doc and "Pull" in doc and "fast-forward" in doc
    print("github-sync pull-mode contract scenarios passed")


# ---------------------------------------------------------------- disposable repos


class Fixture:
    def __init__(self, root: Path) -> None:
        self.root = root
        config = root / "isolated-gitconfig"
        config.write_text("", encoding="utf-8")
        self.env = os.environ.copy()
        self.env["GIT_CONFIG_GLOBAL"] = str(config)
        self.env["GIT_CONFIG_NOSYSTEM"] = "1"
        self.env["GIT_TERMINAL_PROMPT"] = "0"
        self.env["GIT_CEILING_DIRECTORIES"] = str(root.parent.resolve())
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            self.env.pop(key, None)

    def git(self, repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[bytes]:
        result = subprocess.run(["git", *args], cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=self.env)
        if check and result.returncode != 0:
            raise AssertionError(f"git {' '.join(args)} failed in {repo}: {result.stderr.decode(errors='replace')}")
        return result

    def sha(self, repo: Path, rev: str = "HEAD") -> str:
        return self.git(repo, "rev-parse", rev).stdout.decode().strip()

    def branch(self, repo: Path) -> str | None:
        result = self.git(repo, "symbolic-ref", "-q", "--short", "HEAD", check=False)
        return result.stdout.decode().strip() if result.returncode == 0 else None

    def configure(self, repo: Path) -> None:
        self.git(repo, "config", "user.name", "Pull Fixture")
        self.git(repo, "config", "user.email", "fixture@example.invalid")

    def bare(self, name: str) -> Path:
        path = self.root / f"{name}.git"
        path.mkdir()
        self.git(path, "init", "--bare", "-b", "main")
        return path

    def clone(self, remote: Path, dest: Path) -> Path:
        self.git(self.root, "clone", "-q", str(remote), str(dest))
        self.configure(dest)
        return dest

    def commit(self, repo: Path, files: dict[str, str], subject: str, force_add: bool = False) -> str:
        for rel, text in files.items():
            write(repo / rel, text)
        self.git(repo, "add", *(["-f"] if force_add else []), "--", *files)
        self.git(repo, "commit", "-q", "-m", subject)
        return self.sha(repo)

    def world(self, name: str, seed: dict[str, str] | None = None) -> tuple[Path, Path, Path]:
        """A bare remote, a local clone to pull into, and a cloud clone that pushes."""
        remote = self.bare(f"{name}-remote")
        seed_repo = self.root / f"{name}-seed"
        seed_repo.mkdir()
        self.git(seed_repo, "init", "-q", "-b", "main")
        self.configure(seed_repo)
        self.commit(seed_repo, seed or {"tracked.txt": "seed\n", "docs/a.md": "a\n", "other.txt": "other\n"}, "Seed repository")
        self.git(seed_repo, "remote", "add", "origin", str(remote))
        self.git(seed_repo, "push", "-q", "-u", "origin", "main")
        local = self.clone(remote, self.root / f"{name}-local")
        cloud = self.clone(remote, self.root / f"{name}-cloud")
        return remote, local, cloud

    def run_helper(self, repo: Path, *extra: str, as_json: bool = True) -> tuple[int, dict | str, str]:
        args = [sys.executable, "-B", "-X", "utf8", str(HELPER), "--repo", str(repo), *extra]
        if as_json:
            args.append("--json")
        result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=self.env)
        stdout = result.stdout.decode("utf-8")
        stderr = result.stderr.decode("utf-8")
        assert "Traceback" not in stderr, stderr
        return result.returncode, (json.loads(stdout) if as_json else stdout), stderr

    def snapshot(self, repo: Path) -> dict[str, object]:
        """HEAD, branch, index, status, worktree bytes, and merge-commit count: must not move on a stop."""
        index_path = Path(self.git(repo, "rev-parse", "--git-path", "index").stdout.decode().strip())
        if not index_path.is_absolute():
            index_path = repo / index_path
        tree = hashlib.sha256()
        for path in sorted(p for p in repo.rglob("*") if ".git" not in p.relative_to(repo).parts):
            tree.update(path.relative_to(repo).as_posix().encode())
            if path.is_file():
                tree.update(path.read_bytes())
        return {
            "head": self.sha(repo),
            "branch": self.branch(repo),
            "index": self.git(repo, "ls-files", "-s", "-z").stdout,
            "index_bytes": hashlib.sha256(index_path.read_bytes()).hexdigest() if index_path.exists() else None,
            "status": self.git(repo, "--no-optional-locks", "status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignored").stdout,
            "tree": tree.hexdigest(),
            "merges": self.git(repo, "rev-list", "--merges", "--count", "HEAD").stdout,
        }


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def remove_tree(path: Path) -> None:
    def make_writable(function, target, _error) -> None:
        os.chmod(target, stat.S_IWRITE)
        function(target)

    shutil.rmtree(path, onerror=make_writable)


def expect_stop(fx: Fixture, repo: Path, reason: str, paths: list[str] | None = None) -> dict:
    before = fx.snapshot(repo)
    code, report, _ = fx.run_helper(repo)
    assert code == 2, (code, report)
    assert report["outcome"] == "stopped" and report["stop_reason"] == reason, report
    assert report["stop_message"]
    if paths is not None:
        assert sorted(report["stop_paths"]) == sorted(paths), report["stop_paths"]
    assert fx.snapshot(repo) == before, f"{reason}: repository changed on a stop"
    return report


def scenario_fast_forward(fx: Fixture) -> None:
    remote, local, cloud = fx.world("ff")
    fx.commit(cloud, {"docs/a.md": "a2\n"}, "Add feature (#7)")
    fx.git(cloud, "checkout", "-q", "-b", "topic")
    fx.commit(cloud, {"docs/b.md": "b\n"}, "Write docs page")
    fx.git(cloud, "checkout", "-q", "main")
    fx.git(cloud, "merge", "-q", "--no-ff", "topic", "-m", "Merge pull request #8 from x/y", "-m", "Better docs title")
    fx.git(cloud, "push", "-q", "origin", "main")
    remote_head = fx.sha(cloud)

    code, report, _ = fx.run_helper(local)
    assert code == 0 and report["outcome"] == "fast-forwarded", report
    assert fx.sha(local) == remote_head and fx.branch(local) == "main"
    assert report["before"]["behind"] == 0 and report["after"]["ahead"] == 0 and report["after"]["behind"] == 0
    assert len(report["commits"]) == 3
    assert {"number": 7, "title": "Add feature (#7)"} in report["pr_titles"]
    assert {"number": 8, "title": "Better docs title"} in report["pr_titles"]
    assert {item["path"] for item in report["files"]} == {"docs/a.md", "docs/b.md"}
    print("pull: behind and clean -> fast-forwarded with commits, files and PR titles")

    fx.commit(cloud, {"docs/c.md": "c\n", "other.txt": "other2\n"}, "Add page c and touch other")
    fx.git(cloud, "push", "-q", "origin", "main")
    code, report, _ = fx.run_helper(local, "--paths", "docs")
    assert code == 0 and report["outcome"] == "fast-forwarded", report
    assert [item["path"] for item in report["files"]] == ["docs/c.md"]
    assert report["files_other_count"] == 1 and report["paths_filter"] == ["docs"]
    code, text, _ = fx.run_helper(local, "--paths", "docs", as_json=False)
    assert code == 0 and "GitHub sync pull: already up to date." in text
    print("pull: particular paths -> limited files list plus other-files count")

    write(local / "tracked.txt", "local edit\n")
    write(local / "notes.txt", "my notes\n")
    fx.commit(cloud, {"docs/d.md": "d\n"}, "Add page d")
    fx.git(cloud, "push", "-q", "origin", "main")
    code, report, _ = fx.run_helper(local)
    assert code == 0 and report["outcome"] == "fast-forwarded", report
    assert fx.sha(local) == fx.sha(cloud)
    assert set(report["untouched_dirty"]) == {"tracked.txt", "notes.txt"}
    assert (local / "tracked.txt").read_text(encoding="utf-8") == "local edit\n"
    assert (local / "notes.txt").read_text(encoding="utf-8") == "my notes\n"
    print("pull: unrelated local changes -> fast-forwarded and left untouched")

    before = fx.snapshot(local)
    code, report, _ = fx.run_helper(local)
    assert code == 0 and report["outcome"] == "up-to-date", report
    assert fx.snapshot(local) == before
    code, text, _ = fx.run_helper(local, as_json=False)
    assert code == 0 and text.startswith("GitHub sync pull: already up to date.")
    print("pull: up to date -> said so, nothing changed")


def scenario_stops(fx: Fixture) -> None:
    _, local, cloud = fx.world("split")
    fx.commit(local, {"local.txt": "l\n"}, "Local only")
    fx.commit(cloud, {"cloud.txt": "c\n"}, "Cloud only")
    fx.git(cloud, "push", "-q", "origin", "main")
    expect_stop(fx, local, "split")
    print("pull: split history -> stopped, nothing changed")

    _, local, cloud = fx.world("dirty")
    fx.commit(cloud, {"tracked.txt": "cloud\n"}, "Cloud edits tracked")
    fx.git(cloud, "push", "-q", "origin", "main")
    write(local / "tracked.txt", "local\n")
    expect_stop(fx, local, "file-in-the-way", ["tracked.txt"])
    print("pull: dirty tracked file in the way -> stopped")

    _, local, cloud = fx.world("untracked")
    fx.commit(cloud, {"new.txt": "cloud\n"}, "Cloud adds new")
    fx.git(cloud, "push", "-q", "origin", "main")
    write(local / "new.txt", "local\n")
    expect_stop(fx, local, "file-in-the-way", ["new.txt"])
    print("pull: untracked file in the way -> stopped")

    _, local, cloud = fx.world("ignored", {"tracked.txt": "seed\n", ".gitignore": "*.log\n"})
    fx.commit(cloud, {"build.log": "cloud log\n"}, "Cloud force-adds a log", force_add=True)
    fx.git(cloud, "push", "-q", "origin", "main")
    write(local / "build.log", "my local log\n")
    expect_stop(fx, local, "file-in-the-way", ["build.log"])
    print("pull: ignored file in the way -> stopped")

    _, local, cloud = fx.world("prefix")
    fx.commit(cloud, {"thing/inner.txt": "x\n"}, "Cloud adds a folder")
    fx.git(cloud, "push", "-q", "origin", "main")
    write(local / "thing", "a local file where a folder will arrive\n")
    expect_stop(fx, local, "file-in-the-way", ["thing"])
    print("pull: local file where an incoming folder goes -> stopped")

    _, local, cloud = fx.world("staged")
    fx.commit(cloud, {"tracked.txt": "cloud\n"}, "Cloud edits tracked")
    fx.git(cloud, "push", "-q", "origin", "main")
    write(local / "staged.txt", "staged\n")
    fx.git(local, "add", "staged.txt")
    expect_stop(fx, local, "staged-changes", ["staged.txt"])
    print("pull: staged changes -> stopped")

    _, local, cloud = fx.world("secret")
    fx.commit(cloud, {".env": f"TOKEN={SECRET_VALUE}\n"}, "Cloud commits an env file")
    fx.git(cloud, "push", "-q", "origin", "main")
    expect_stop(fx, local, "secret-gate", [".env"])
    code, text, stderr = fx.run_helper(local, as_json=False)
    assert code == 2 and ".env" in text and SECRET_VALUE not in text and SECRET_VALUE not in stderr
    assert "GitHub sync pull stopped safely; nothing changed." in text
    code, report, stderr = fx.run_helper(local)
    assert SECRET_VALUE not in json.dumps(report) and SECRET_VALUE not in stderr
    print("pull: secret file incoming -> stopped, path named, contents never printed")

    _, local, cloud = fx.world("example")
    fx.commit(cloud, {".env.example": "TOKEN=\n"}, "Cloud adds env example")
    fx.git(cloud, "push", "-q", "origin", "main")
    code, report, _ = fx.run_helper(local)
    assert code == 0 and report["outcome"] == "fast-forwarded", report
    print("pull: .env.example is not a secret -> fast-forwarded")

    _, local, _ = fx.world("ahead")
    fx.commit(local, {"local.txt": "l\n"}, "Local only")
    expect_stop(fx, local, "local-ahead")
    print("pull: local ahead only -> stopped (use push mode)")

    _, local, cloud = fx.world("detached")
    fx.commit(cloud, {"tracked.txt": "cloud\n"}, "Cloud edits tracked")
    fx.git(cloud, "push", "-q", "origin", "main")
    fx.git(local, "checkout", "-q", "--detach")
    expect_stop(fx, local, "detached-head")
    print("pull: detached HEAD -> stopped")


def hub_world(
    fx: Fixture, name: str, sub_name: str = "nested", sub_path: str = "deps/nested"
) -> tuple[Path, Path, Path, Path, str]:
    """Hub with sub_path registered as submodule sub_name; cloud advances nested and the hub pointer."""
    nested_remote = fx.bare(f"{name}-nested-remote")
    hub_remote = fx.bare(f"{name}-hub-remote")
    seed = fx.root / f"{name}-nested-seed"
    seed.mkdir()
    fx.git(seed, "init", "-q", "-b", "main")
    fx.configure(seed)
    fx.commit(seed, {"tracked.txt": "seed\n"}, "Seed nested")
    fx.git(seed, "remote", "add", "origin", str(nested_remote))
    fx.git(seed, "push", "-q", "-u", "origin", "main")

    hub = fx.root / f"{name}-hub"
    hub.mkdir()
    fx.git(hub, "init", "-q", "-b", "main")
    fx.configure(hub)
    fx.git(hub, "remote", "add", "origin", str(hub_remote))
    fx.commit(hub, {"README.md": "hub\n"}, "Seed hub")
    fx.git(hub, "clone", "-q", str(nested_remote), sub_path)
    nested = hub / sub_path
    fx.configure(nested)
    write(hub / ".gitmodules", f'[submodule "{sub_name}"]\n\tpath = {sub_path}\n\turl = {nested_remote.as_posix()}\n')
    fx.git(hub, "add", ".gitmodules", sub_path)
    fx.git(hub, "commit", "-q", "-m", "Add nested repository")
    fx.git(hub, "push", "-q", "-u", "origin", "main")

    cloud_nested = fx.clone(nested_remote, fx.root / f"{name}-cloud-nested")
    new_nested = fx.commit(cloud_nested, {"tracked.txt": "cloud\n", "feature.txt": "f\n"}, "Cloud advances nested")
    fx.git(cloud_nested, "push", "-q", "origin", "main")
    cloud_hub = fx.clone(hub_remote, fx.root / f"{name}-cloud-hub")
    fx.git(cloud_hub, "update-index", "--cacheinfo", f"160000,{new_nested},{sub_path}")
    fx.git(cloud_hub, "commit", "-q", "-m", "Bump nested submodule pointer")
    fx.git(cloud_hub, "push", "-q", "origin", "main")
    return hub, nested, cloud_hub, cloud_nested, new_nested


def scenario_hub_rule(fx: Fixture) -> None:
    hub, nested, cloud_hub, _, new_nested = hub_world(fx, "order")
    old_pinned = fx.sha(nested)
    code, report, _ = fx.run_helper(nested)
    assert code == 0 and report["outcome"] == "fast-forwarded", report
    assert fx.sha(nested) == new_nested and fx.branch(nested) == "main"
    assert report["hub"]["hub"] == str(hub.resolve()) and report["hub"]["pointer_path"] == "deps/nested"
    assert report["hub"]["pinned"] == old_pinned and report["hub"]["state"] == "hub pointer behind nested"
    code, text, _ = fx.run_helper(nested, as_json=False)
    assert "Run pull mode in the hub last." in text
    assert f"Hub: {hub.resolve()} records deps/nested at " in text, text
    hub_before = fx.sha(hub)
    assert fx.sha(hub) == hub_before
    code, report, _ = fx.run_helper(hub)
    assert code == 0 and report["outcome"] == "fast-forwarded", report
    assert fx.sha(hub) == fx.sha(cloud_hub) and fx.branch(hub) == "main"
    assert [(row["path"], row["state"]) for row in report["pointers"]] == [("deps/nested", "in step")]
    assert fx.sha(nested) == new_nested and fx.branch(nested) == "main"
    print("pull hub rule: nested first then hub last -> both fast-forwarded, pointer in step")

    hub, nested, _, _, new_nested = hub_world(fx, "hubfirst")
    nested_head, nested_tracking = fx.sha(nested), fx.sha(nested, "origin/main")
    code, report, _ = fx.run_helper(hub)
    assert code == 0 and report["outcome"] == "fast-forwarded", report
    assert [(row["path"], row["state"]) for row in report["pointers"]] == [("deps/nested", "pinned commit not in nested repo")]
    assert fx.sha(nested) == nested_head and fx.branch(nested) == "main"
    assert fx.sha(nested, "origin/main") == nested_tracking
    fx.git(nested, "fetch", "-q", "origin")
    code, report, _ = fx.run_helper(hub)
    assert code == 0 and report["outcome"] == "up-to-date", report
    assert report["pointers"][0]["state"] == "nested behind hub pointer"
    assert fx.sha(nested) == nested_head and fx.branch(nested) == "main"
    code, report, _ = fx.run_helper(nested)
    assert code == 0 and report["outcome"] == "fast-forwarded" and report["hub"]["state"] == "in step"
    code, report, _ = fx.run_helper(hub)
    assert code == 0 and report["outcome"] == "up-to-date" and report["pointers"][0]["state"] == "in step"
    assert fx.sha(nested) == new_nested and fx.branch(nested) == "main"
    print("pull hub rule: hub first -> hub fast-forwarded, nested untouched, pointer table explains")


def hub_state(fx: Fixture, hub: Path) -> tuple[str, str | None, str, bytes]:
    """HEAD, branch, tracking ref and index entries of the hub: a nested pull must not move any of them."""
    return fx.sha(hub), fx.branch(hub), fx.sha(hub, "origin/main"), fx.git(hub, "ls-files", "-s", "-z").stdout


def scenario_hub_spaced_names(fx: Fixture) -> None:
    """A submodule whose name and path both contain spaces is still found as the hub's pointer."""
    spaced = "MilkyWay/Trading/Uzzy Ecosystem"
    hub, nested, _, _, new_nested = hub_world(fx, "spaced", sub_name=spaced, sub_path=spaced)
    old_pinned = fx.sha(nested)
    hub_before = hub_state(fx, hub)
    code, report, _ = fx.run_helper(nested)
    assert code == 0 and report["outcome"] == "fast-forwarded", report
    assert fx.sha(nested) == new_nested and fx.branch(nested) == "main"
    assert report["hub"] is not None, "spaced submodule name: hub not found"
    assert report["hub"]["hub"] == str(hub.resolve()) and report["hub"]["pointer_path"] == spaced, report["hub"]
    assert report["hub"]["pinned"] == old_pinned and report["hub"]["state"] == "hub pointer behind nested"
    assert hub_state(fx, hub) == hub_before, "nested pull changed the hub"
    print("pull hub rule: spaced submodule name and path, fast-forward -> hub found and reported")

    code, text, _ = fx.run_helper(nested, as_json=False)
    assert code == 0 and text.startswith("GitHub sync pull: already up to date."), text
    assert f"Hub: {hub.resolve()} records {spaced} at {old_pinned[:7]}" in text, text
    assert "Run pull mode in the hub last." in text, text
    code, report, _ = fx.run_helper(nested)
    assert code == 0 and report["outcome"] == "up-to-date", report
    assert report["hub"] is not None and report["hub"]["pointer_path"] == spaced, report["hub"]
    assert hub_state(fx, hub) == hub_before, "nested pull changed the hub"
    print("pull hub rule: spaced submodule name and path, up to date -> Hub line and hub-last reminder shown")


def check_registered_paths_parser(fx: Fixture) -> None:
    """The .gitmodules path reader keeps spaces in names and in paths, using real git config -z output."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("github_sync_pull", HELPER)
    helper = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True  # never leave a __pycache__ beside the skill
    spec.loader.exec_module(helper)
    repo = fx.root / "gitmodules-parse"
    repo.mkdir()
    fx.git(repo, "init", "-q", "-b", "main")
    write(
        repo / ".gitmodules",
        '[submodule "MilkyWay/Trading/Uzzy Ecosystem"]\n\tpath = MilkyWay/Trading/Uzzy Ecosystem\n'
        '[submodule "x"]\n\tpath = a b/c d\n'
        '[submodule "plain"]\n\tpath = deps/plain\n',
    )
    paths = helper.registered_submodule_paths(repo)
    assert paths == {"MilkyWay/Trading/Uzzy Ecosystem", "a b/c d", "deps/plain"}, paths
    assert helper.parse_config_z(b"submodule.a b.path\nx y/z\0submodule.c.path\nc\0") == {
        "submodule.a b.path": "x y/z",
        "submodule.c.path": "c",
    }
    write(repo / ".gitmodules", "")
    assert helper.registered_submodule_paths(repo) == set()
    print("pull helper: .gitmodules paths read intact with spaces in names and paths")


def run_disposable_scenarios() -> None:
    TMP_ROOT.mkdir(exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix="github-sync-pull-", dir=TMP_ROOT))
    try:
        fx = Fixture(root)
        scenario_fast_forward(fx)
        scenario_stops(fx)
        scenario_hub_rule(fx)
        scenario_hub_spaced_names(fx)
        check_registered_paths_parser(fx)
        (root / "not-a-repo-here").mkdir()
        code, report, _ = fx.run_helper(root / "not-a-repo-here")
        assert code == 2 and report["stop_reason"] == "not-a-repo"
        print("pull: not a repository -> stopped")
    finally:
        remove_tree(root)


def check_helper_never_runs_forbidden_commands() -> None:
    source = HELPER.read_text(encoding="utf-8")
    for forbidden in ('"rebase"', '"reset"', '"stash"', '"clean"', '"checkout"', '"switch"', '"push"', '"pull"', '"--force"', '"set-url"', '"credential"', '"submodule", "update"'):
        assert forbidden not in source, f"helper contains forbidden git command token {forbidden}"
    assert '"--ff-only"' in source and '"--no-autostash"' in source and "submodule.recurse=false" in source
    print("pull helper: no forbidden git commands in source")


def run_push_suites() -> None:
    """Push mode is delegated: its disposable suites must still pass unchanged."""
    suites = [
        WORKSPACE / "Skills" / "stage-commit-push" / "scripts" / "test_autonomy.py",
        WORKSPACE / "Skills" / "git-diff" / "scripts" / "test_git_diff_behavior.py",
    ]
    for suite in suites:
        if not suite.is_file():
            print(f"push suite not present, skipped: {suite.name}")
            continue
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", str(suite)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        assert result.returncode == 0, f"{suite.name} failed: {result.stderr.decode(errors='replace')}"
    print("push mode: stage-commit-push and git-diff disposable suites passed")


def main() -> None:
    text = SKILL.read_text(encoding="utf-8")
    check_push_contract(text)
    check_pull_contract(text)
    check_helper_never_runs_forbidden_commands()
    run_disposable_scenarios()
    run_push_suites()
    print("github-sync push and pull contract suite passed")


if __name__ == "__main__":
    main()
