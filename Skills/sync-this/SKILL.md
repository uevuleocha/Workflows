---
name: sync-this
description: Runs a wiki sync and then a GitHub sync (wiki-sync workspace-full, then github-sync all) for the workspace it is run in, or, run from the hub with workspace names, for each named workspace with the hub always last and one hub-pointer step at the end. Use for /sync-this, /sync-this with workspace names, use sync-this, sync this, and clear equivalents asking to sync the wiki and GitHub for this workspace or for named workspaces from the hub.
---

# Sync This

Run `wiki-sync` and then `github-sync all` for the current workspace, or, from the hub, for the hub and any named workspaces, with the hub always last and exactly one hub-pointer step at the end.

## Project Contract

Obey the active workspace contract and runtime permission model. This skill only orders and coordinates `wiki-sync`, `github-sync` and `stage-commit-push`; it never weakens or replaces any of their safety rules, and it never edits a wiki page, stages, commits or pushes on its own.

## Invocation

Begin for:

- `/sync-this`
- `/sync-this <name> [<name>...]` (from the hub)
- `use sync-this` or `use sync-this <name>...`
- `sync this` or `sync this <name>...`
- clear equivalents asking for a wiki sync followed by a GitHub sync of this workspace, or of named workspaces from the hub

A direct invocation authorizes the whole ordered run end to end. Do not add a preview, approval or handoff pause between workspaces or between a workspace's two steps.

## Required Input

None is required. Workspace names are optional:

- **No names:** in a workspace that is not the hub, sync that workspace; in the hub, sync the hub only.
- **Names (from the hub only):** sync exactly the named workspaces, one or several, with or without the hub. Quote a name that contains spaces, for example `"Uzzy Ecosystem"`, so it reaches the planner as one name. A name may be a registered submodule's name, its folder name, or its full registered path, matched case-insensitively; `hub` (or the hub folder's own name) names the hub.
- Names come only from the hub's own `.gitmodules`. Never accept a name the hub does not register, and never guess a path.

## Dependency Gate

`wiki-sync`, `github-sync` and `stage-commit-push` must be installed and available, and this skill's `scripts/sync_this_plan.py` must be present. If any is missing, stop before any change, name what is missing, and point to its install route. Never improvise a partial replacement for any of them.

## Plan First

Before any change, run the read-only planner (path relative to this skill folder):

```text
python -X utf8 scripts/sync_this_plan.py --cwd <current folder> [--names <name>...]
```

Pass each name as its own argument, keeping any spaces inside it. The planner changes nothing: it runs only read-only Git commands and prints the plan as JSON.

- It finds the hub with the same exact test `stage-commit-push` uses: a repository whose `.gitmodules` registers a path that is also a mode `160000` entry in its index. No machine path is ever written into this skill.
- It reads `.gitmodules` with `git config -f .gitmodules -z --get-regexp`, so names and paths with spaces stay whole. Never split `git config --get-regexp` output at the first space: `github-sync`'s pull helper does that and loses names with spaces (fixing that is a separate job).
- Exit `0` is an ok plan. Exit `1` is a `stop` plan: the run ends before anything changes, and its message, including the list of valid names, is reported as written. Exit `2` is an operational error: stop and report it.

A stop plan covers an unknown name, an ambiguous name, names given outside the hub, a named workspace that is not checked out here as its own repository, and a folder that is not in a Git repository.

## Run Order

Follow the plan's `steps` exactly, in their `order`. The hub always runs last when it is in the run, whatever order the names were given in, because the hub holds pointers to the others. Never reorder, add or drop a workspace.

## Each Workspace

For each step, with that workspace's root (the step's `path`) as the current folder:

1. **Wiki step:** run `wiki-sync` with its `workspace-full` scope. When the plan says `skip` (the workspace has no `wiki/wiki-schema.md`), write its one-line note and go straight to the GitHub step.
2. **GitHub step:** run `github-sync all` (push mode).
   - From the hub, every nested workspace's `github-sync all` carries the existing `no hub sync` opt-out (the step's `no_hub_sync: true`), so no nested run makes its own hub commit.
   - Run in a single nested workspace (not from the hub), `github-sync` keeps its normal automatic hub-pointer sync; nothing is passed.
   - The hub's own step carries no opt-out.

## Hub Pointer Step

There is exactly one hub-pointer step per run, at the end, as the plan's `final_pointer_step` says:

- **`carried-by-hub-github-sync`:** the hub was in the run. Its own `github-sync all`, which runs last, carries the pointer updates. Nothing more is done.
- **`pointer-only-commit`:** the hub was not named. After every named workspace finished, make one pointer-only hub commit and push through `stage-commit-push` Particular, from the hub, with exactly the plan's `paths` (the pointer paths of the workspaces synced in this run) and nothing else. If no pointer actually moved, there is nothing to commit: skip the commit and report `no pointer moved`.
- **`automatic-in-github-sync`:** run in a single nested workspace; `github-sync` already handled the pointer.
- **`not-applicable`:** no hub registers this repository.

Never make a second hub commit for pointers, and never run the hub before a workspace it holds.

## Stops

Every stop of a child skill stops the whole run. Workspaces not started yet stay untouched, and the hub-pointer step does not run. Report which pointers are left for the next run: the pointer paths of workspaces that finished but whose pointer was not committed.

## Questions

This skill adds no approval pauses of its own. When a child skill genuinely needs to ask a question, pass that question on unchanged, wait for the answer, and continue the same run.

## Reporting

Lead with one of these outcomes:

- `Sync this completed.`
- `Sync this stopped safely before any change.` (a stop plan or a missing dependency)
- `Sync this stopped part way; later workspaces were not started.`

Then give one table, in run order:

| Workspace      | Result      | Wiki step | GitHub step | Note                       |
| -------------- | ----------- | --------- | ----------- | -------------------------- |
| Workflows      | done        | synced    | pushed      | no hub sync                |
| Console Haven  | stopped     | skipped   | stopped     | child stop reason, short   |
| Uzzy Ecosystem | not started | --        | --          | not started after the stop |

`Result` is `done`, `stopped` (with the child's reason in the note) or `not started`. Then one hub-pointer result line: the pointer action, the hub commit or `no pointer moved`, or the pointers left for the next run.

## Markdown Table Alignment

Every Markdown table this skill writes, including its report table, must obey the workspace pipe-alignment rule, carried here so the rule stays portable after global installation:

- **All Markdown tables must be visually pipe-aligned.** Cap every cell at 80 characters, including any overflow marker. If a cell's full content would exceed 80 characters, truncate it at the nearest word boundary within the cap, append a pointer such as `-> see note [row-id]` (using that row's own identifier - its `#`, `Phase`, name, or whichever column already identifies the row), and place the full original text as a plain note directly below the table, keyed by that same identifier. Pad columns so the table is aligned in a monospaced raw-text or Markdown view. Rendered visual alignment is authoritative; raw `|` indices are diagnostic only because Unicode display width (for example emoji, arrows, or wide glyphs) can differ from raw character counts. Do not flag or rework a table solely because raw pipe indices differ when the rendered table is visually aligned. Visibly uneven columns, malformed separators, or cells above 80 characters still fail. This applies to every table an agent writes, not only Estimated Effort tables. **Prefer ASCII-only characters (`->`, `--`, `...`) inside table cells**; Unicode glyphs (arrows, em/en dashes, ellipsis) render wider than one column in most viewers and silently break pipe alignment even when raw character counts match. When a table exceeds approximately 160 characters in total width (anything up to 175 passes), narrow the columns (truncate cells to essentials and move detail to notes) so the table renders on a single line without word-wrapping.

This skill's report table follows that rule. The delegated child reports keep their own validated aligned output.

## Validation

- Run `python -B -X utf8 scripts/test_sync_this_plan.py` from this skill folder (or give its path from anywhere). It builds throwaway local Git repositories under the workspace `tmp/` folder (a hub with registered nested repositories, names with spaces, one without a wiki schema, an unregistered decoy and a registered one that is not checked out), runs the planner in every scenario, needs no network, remote or real account, never pushes, and removes its fixture afterward.
- It proves: hub with no names syncs the hub only; one workspace from the hub carries `no hub sync` and gets one pointer-only commit with its exact path; several with the hub named first still run the hub last with one pointer step; several without the hub get one pointer-only step with every path; inside a nested workspace only that workspace runs with automatic pointer sync; names with spaces in any case map correctly; unknown, ambiguous, outside-the-hub and not-checked-out names stop; a workspace without `wiki/wiki-schema.md` skips the wiki step and keeps the GitHub step; and, for every scenario, a full before-and-after hash of the fixture shows the planner changed nothing. It also checks these files for hard-coded machine paths and the core wording of this contract.
- `quick_validate.py` (the folder-style skill validator) is not in this repo; a PC agent runs it with `python -X utf8` after the merge.
