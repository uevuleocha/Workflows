---
name: github-sync
description: Push mode autonomously runs git-diff and then stage-commit-push in one continuous pass using a user-supplied All or Particular scope, preserving both skills' safety gates and automatic hub-pointer synchronization. Pull mode fetches and fast-forwards the current repository only when it is strictly behind, stops safely on split history, a file in the way, staged changes, or a secret file, and reports ahead and behind before and after. Use for /github-sync all, /github-sync particular with named paths, /github-sync pull, use github-sync, use github-sync pull, GitHub sync all, GitHub sync particular, GitHub sync pull, and clear equivalents asking to inspect, stage, commit, and push the current repository end to end or to pull it up to date.
---

# GitHub Sync

Inspect the current repository, then stage, commit, push, and when applicable synchronize its parent hub pointer in one continuous safe workflow.

## Project Contract

Obey the active workspace contract and runtime permission model. This skill coordinates `git-diff` and `stage-commit-push`; it never weakens or replaces either dependency's safety rules.

## Modes

- **Push mode (default):** everything this skill does without the word `pull` - `git-diff`, then `stage-commit-push`, hub-pointer synchronization, and every safety gate - with an `all` or `particular <path>...` scope. Every section below that does not name Pull mode describes Push mode.
- **Pull mode:** `/github-sync pull` and its equivalents. It fetches the current repository's remote and fast-forwards only when the local branch is strictly behind, stopping safely on everything else. See `## Pull Mode`.

## Invocation

Begin for:

- `/github-sync all`
- `/github-sync particular <path>...`
- `use github-sync all`
- `GitHub sync all`
- `GitHub sync particular <path>...`
- `/github-sync pull`, `/github-sync pull all`, or `/github-sync pull particular <path>...` (Pull mode)
- `use github-sync pull` or `GitHub sync pull` (Pull mode)
- clear equivalents that explicitly request the complete inspect, stage, commit, and push workflow

A direct invocation with an unambiguous scope authorizes the ordinary safe workflow end to end. Do not insert a preview, approval, or handoff pause between the two child skills. Report non-blocking observations after execution.

Any invocation containing the word `pull`, or a clear equivalent asking to bring the current repository up to date from its remote, starts Pull mode and follows `## Pull Mode` instead of the push workflow. The same no-routine-pause rule applies to Pull mode.

## Required Input

The invocation must supply exactly one staging scope:

1. **All:** pass `All` to `stage-commit-push`.
2. **Particular:** pass the exact user-named paths to `stage-commit-push` without widening or rewriting them.

If the scope is missing or genuinely ambiguous, ask for it before mutation. This is a required user-owned input, not a routine approval gate. Preserve an explicit `no hub sync`, `nested only`, or equivalent opt-out and pass it through unchanged.

This required scope applies to Push mode. Pull mode needs no scope: a bare `pull` or `pull all` reports every file that arrives, and `pull particular <path>...` limits only the files-arrived report to those paths, never what the fast-forward moves.

## Dependency Gate

Both `git-diff` and `stage-commit-push` must be installed and available. If either is unavailable, stop before mutation, name the missing dependency, and point to its install route. Never improvise a partial replacement for either workflow.

Pull mode needs `git-diff` and this skill's own `scripts/github_sync_pull.py`; it never invokes `stage-commit-push`. If either is unavailable, stop before any fetch and name what is missing.

## Continuous Workflow

1. Resolve the current repository through `git-diff` and run its complete read-only workflow.
2. Preserve its canonical report as the pre-mutation evidence packet. Do not treat ordinary dirty-state findings as a reason to ask whether to continue; the requested staging scope already supplies that decision.
3. Immediately invoke `stage-commit-push` with the exact All or Particular scope and any explicit hub-sync opt-out from the original invocation.
4. Let `stage-commit-push` draft the commit message, commit, push, prove the remote result, and automatically perform eligible pointer-only hub synchronization.
5. Stop only when a dependency identifies one of its genuine safety conditions or when a required input is missing. Never bypass remote-ahead/diverged, pre-existing-unpushed-commit, unrelated-staged-state, dirty nested-content, missing remote/upstream, destructive-recovery, or secret-safety gates.
6. After success or a required stop, report both the pre-mutation diff result and the complete `stage-commit-push` outcome, including the loud hub-pointer status.

## Failure And Recovery

These recovery rules govern Push mode. A pull happens only through the `## Pull Mode` procedure, never as a recovery step inside Push mode.

- If `git-diff` cannot resolve a repository or cannot complete its read-only evidence collection, do not invoke `stage-commit-push`.
- If `stage-commit-push` stops before mutation, report its exact required input or safety condition together with the completed diff evidence.
- If the nested push succeeds but hub synchronization is blocked, preserve that successful push and report the pointer status exactly as `stage-commit-push` requires.
- Never improvise pull, merge, rebase, reset, clean, hook bypass, force-push, remote replacement, or credential handling.

## Pull Mode

Pull mode brings the current repository up to date from its remote by fast-forward only. It is the only way this skill ever pulls.

### Pull Workflow

1. Resolve the current repository through `git-diff` and run its complete read-only workflow. Keep its report as the before picture: branch, ahead and behind, dirty paths, and submodule pointers.
2. Run `python -X utf8 scripts/github_sync_pull.py` (path relative to this skill folder) with `--repo <repository>`, adding `--paths <path>...` for a `particular` scope. The helper fetches the branch's upstream remote by name with submodule recursion off, recounts ahead and behind, applies every gate below, and fast-forwards only when the branch is strictly behind. It prints its own ahead and behind before and after.
3. Run `git-diff` again for the after picture, whatever the outcome.
4. Report as `### Pull Mode Reporting` describes. Never retry, work around, or repair a stop.

A direct Pull-mode invocation authorizes this whole workflow end to end; do not pause for approval between steps.

### What Pull Mode Does

- **Already up to date** (ahead 0, behind 0): say so and stop; nothing changes.
- **Strictly behind** (ahead 0, behind 1 or more) with nothing in the way: confirm the local commit is an ancestor of the remote commit, run `git merge --ff-only --no-autostash` to that commit, then confirm the branch name is unchanged and `HEAD` equals the remote commit. A fast-forward can never create a merge commit.
- **Local changes the incoming commits do not touch** are allowed; they stay exactly as they were and are listed as left untouched.

### Hard Stops

Each stop changes nothing - no commit, index, file, branch, or remote moves - and reports one plain message:

- **Split histories:** "This copy and the remote have each gained different commits (the histories have split); pull mode will not combine them, so nothing was changed."
- **Local commits only:** "This copy has commits the remote does not have and there is nothing new to pull; use push mode to send them."
- **A file in the way:** "A local file that is changed, new or ignored would be overwritten by the pull; save or move it yourself, then pull again." The report names each file. Ignored files count, because Git overwrites them silently.
- **Staged changes:** "Some changes are staged (queued for a commit); commit or unstage them yourself, then pull again." The report names each staged path.
- **Secret gate:** "The incoming changes include a file that looks like a secret; pull mode stopped without opening it." The report names the paths only (for example `.env`, `.env.local`, `*.pem`, `*.key`, `id_rsa`, `credentials.json`, `.netrc`) and never reads or prints their contents. `.env.example`, `.env.sample`, and `.env.template` are not treated as secrets.
- **Not on a branch:** "This repository is not on a branch; pull mode never switches branches, so nothing was pulled."
- **No upstream:** "This branch is not linked to a branch on a remote, so there is nothing to pull from."
- **Operation in progress:** "A merge, rebase or similar operation is already in progress here; finish or cancel it yourself, then pull again."
- **Download failed:** "Could not download the latest changes from the remote; nothing was changed."
- **Git refused:** "Git refused the fast-forward; nothing was changed."

### Never In Pull Mode

Never create a merge commit, rebase, reset, stash, clean, check out, switch branches, run `git submodule update`, push, add or change a remote, handle credentials, or use any force flag. Never print a remote URL; name the remote only, and hide any address that appears in Git's own messages.

### Hub Pointer Rule For Pull Mode

**Rule:** Pull mode changes only the repository it runs in. To bring a hub and its nested repositories up to date, run Pull mode in every nested repository first and in the hub last - the same order Push mode uses. Never run `git submodule update`, `git checkout <sha>`, or anything else that moves a nested repository off its branch.

A hub fast-forward changes only the pointer the hub records, never the nested working tree, so a nested repository sitting at a different commit is never treated as a file in the way. After a pull or an up-to-date result in a repository with submodules, the report shows a pointer table comparing the hub's pinned SHA with each nested repository's local `HEAD` and branch:

| State                            | What it means                                  |
| -------------------------------- | ---------------------------------------------- |
| in step                          | The hub pointer and the nested HEAD match      |
| hub pointer behind nested        | Nested has newer commits; push nested to bump  |
| nested behind hub pointer        | Run Pull mode in that nested repo; no checkout |
| pinned commit not in nested repo | Pull the nested repo first, then compare again |
| split                            | Neither contains the other; stop and tell user |
| not checked out                  | Nested repo is absent here; nothing to compare |

When the hub's pointer and a nested repository disagree after a pull, the report names the state from this table and the next step it gives; it never resolves the disagreement by checking out a commit.

When Pull mode runs in a nested repository that an ancestor hub registers (the same exact `.gitmodules` path plus mode-`160000` test `stage-commit-push` uses), the report names the hub, shows the hub's locally recorded pointer against the nested repository's new `HEAD` (read-only: the hub is not fetched or changed), and says "Run pull mode in the hub last."

### Pull Mode Reporting

Lead with one of these outcomes:

- `GitHub sync pull completed.`
- `GitHub sync pull: already up to date.`
- `GitHub sync pull stopped safely; nothing changed.`

Then include:

- repository, branch, and upstream;
- the before and after canonical `git-diff` results;
- ahead and behind before and after;
- commits that arrived, files that arrived, and pull request titles when the commit messages show them;
- local changes left untouched;
- for a stop, its plain message and the paths it names; and
- the pointer table and, in a nested repository, the hub line.

With a `particular` scope, the files list covers only the named paths and says how many other files also arrived, because a fast-forward always moves the whole branch.

## Reporting

Lead with one of these outcomes:

- `GitHub sync completed.`
- `GitHub sync stopped safely before mutation.`
- `Nested push completed; hub pointer synchronization was blocked.`

Then include:

- requested scope and repository;
- the canonical `git-diff` result;
- nested/current repository commit and pushed-proof result;
- hub pointer synchronization status, hub path, pointer path, commit, and verified remote gitlink; and
- any genuine stop condition or non-blocking follow-up.

Do not ask a post-execution approval question merely because a recommendation or optional improvement exists.

Pull mode reports as `### Pull Mode Reporting` describes.

## Markdown Table Alignment

Every Markdown table this skill writes - including the delegated canonical `git-diff` report - must obey the workspace pipe-alignment rule, carried here so the rule stays portable after global installation:

- **All Markdown tables must be visually pipe-aligned.** Cap every cell at 80 characters, including any overflow marker. If a cell's full content would exceed 80 characters, truncate it at the nearest word boundary within the cap, append a pointer such as `-> see note [row-id]` (using that row's own identifier - its `#`, `Phase`, name, or whichever column already identifies the row), and place the full original text as a plain note directly below the table, keyed by that same identifier. Pad columns so the table is aligned in a monospaced raw-text or Markdown view. Rendered visual alignment is authoritative; raw `|` indices are diagnostic only because Unicode display width (for example emoji, arrows, or wide glyphs) can differ from raw character counts. Do not flag or rework a table solely because raw pipe indices differ when the rendered table is visually aligned. Visibly uneven columns, malformed separators, or cells above 80 characters still fail. This applies to every table an agent writes, not only Estimated Effort tables. **Prefer ASCII-only characters (`->`, `--`, `...`) inside table cells**; Unicode glyphs (arrows, em/en dashes, ellipsis) render wider than one column in most viewers and silently break pipe alignment even when raw character counts match. When a table exceeds approximately 160 characters in total width (anything up to 175 passes), narrow the columns (truncate cells to essentials and move detail to notes) so the table renders on a single line without word-wrapping.

The child `git-diff` workflow owns the delegated table content; this chat-only orchestrator preserves that validated output and does not create a file-based Markdown table.

In Pull mode, `scripts/github_sync_pull.py` prints its pointer table already pipe-aligned with short ASCII cells; preserve it as printed.

## Validation

- Run the official folder-style skill validator with Python UTF-8 mode.
- Run `python -B -X utf8 scripts/test_github_sync_contract.py`.
- Confirm All and Particular scopes are passed through exactly.
- Confirm missing scope stops before mutation.
- Confirm `git-diff` always precedes `stage-commit-push` with no routine approval pause.
- Confirm both dependencies' genuine safety gates remain authoritative.
- Confirm automatic eligible hub-pointer synchronization remains ON unless the user explicitly opts out.
- Confirm the `## Markdown Table Alignment` section remains present and delegated tables preserve the child workflow's aligned canonical output.

- Confirm Pull mode fast-forwards only when strictly behind, says so when already up to date, and stops with no change on split history, a file in the way (changed, untracked, or ignored), staged changes, the secret gate, local-only commits, and a detached `HEAD`.
- Confirm Pull mode never merges, rebases, resets, stashes, cleans, checks out, switches, updates submodules, pushes, changes remotes, or prints a remote URL.
- Confirm the Pull-mode hub rule: nested repositories first, the hub last, no nested repository moved off its branch, and the pointer table states as written.

Test Git mutation behavior only through the disposable suites shipped by `git-diff` and `stage-commit-push`.

That rule covers Push mode. Pull mode's disposable-repository scenarios live in this skill's own `scripts/test_github_sync_contract.py`, which builds a local bare remote and clones under the workspace `tmp/` folder, needs no network or real account, and removes its fixture afterward.
