---
type: skill
title: Git Diff
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/git-diff/agents/openai.yaml"
  - "Skills/git-diff/README.md"
  - "Skills/git-diff/SKILL.md"
---

**Summary:** Read-only Git status and diff reporting with explicit rename-on/off totals, correct porcelain rename parsing, and an always-on submodule pointer table in submodule-bearing repositories.

## Purpose and use cases

Read-only Git status and diff reporting with explicit rename-on/off totals, correct porcelain rename parsing, and an always-on submodule pointer table in submodule-bearing repositories.

This page represents the complete `Skills/git-diff/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/git-diff/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Invocation** — `/git-diff`, `git-diff`, `use git-diff`, `check git diff`, and
  clear equivalents asking for the repository's overall diff and status.
- **Safety Contract** — read-only by default; never `git add`, `git commit`,
  `git restore`, `git clean`, or a mutating submodule command against the real
  repository. The temporary-index calculation uses a temporary file outside the
  real index, removed on success or failure. Staging requests exit to the
  workspace's approved staging workflow. A hub records only a submodule's
  committed SHA, never uncommitted nested content.
- **Execution Workflow** — resolve the repository root with
  `git rev-parse --show-toplevel`; collect file-level state with NUL-delimited
  porcelain/numstat commands; parse `R`/`C` records by consuming the paired
  NUL-delimited old path so a same-directory rename never produces bogus folder
  deltas; compute both Grand Total views through a unique temporary index
  (renames OFF as delete+add and renames ON, both always shown with a rename-gap
  explanation); derive rename-aware TOTALS from `git ls-tree` plus the parsed
  after-set; and always inspect submodule pointers from mode `160000` entries,
  `.gitmodules`, pinned-vs-local SHAs, and porcelain-v2 markers, rendering the
  Pointers table on every run in a submodule-bearing repository even when clean.
- **Canonical Report Shape** — fixed section order (Staged, Modified, Untracked,
  Submodule Pointers, Grand Total, TOTALS) ending with the read-only
  attestation; empty file sections are omitted, the Pointers table never is.
- **Verification** — confirm the real index checksum and porcelain output are
  unchanged before and after the run; both rename modes explicitly pinned and
  labelled; rename fixtures consume paired old paths with `Folders +0 -0` for
  same-directory renames; submodule fixtures cover clean, pointer-drift,
  dirty-content, combined, and uninitialized states.
- **Markdown Table Alignment** — every table this skill writes (durable or
  chat) must be visually pipe-aligned, cells capped at 80 characters with
  overflow pointers to notes below the table, ASCII-only glyphs preferred
  inside cells, rendered visual alignment authoritative over raw pipe indices,
  and wide tables narrowed to render on one line.
- **Validation** — confirm the Markdown Table Alignment section and its
  validation check are present and every emitted table obeys them; when
  updating the skill, run the folder-style validator in Python UTF-8 mode and
  `python -B -X utf8 scripts/test_git_diff_behavior.py`, which uses only
  disposable repositories under the workspace `tmp/` folder and removes its
  fixture afterward.

## Inputs and outputs

- Inputs are the user request, current workspace contract, and any sources named
  by the local-master procedure.
- Outputs follow the artifact, chat, code, or operational format defined by the
  skill; this wiki page does not override that format.

## Safety boundaries and approval gates

- The current workspace contract remains controlling.
- Approval, read-only, destructive-action, and direct-edit gates in the local
  master remain mandatory.
- Never treat this summary as a substitute for reading SKILL.md before use.

## Dependencies and related skills

- [stage-commit-push](../skills/stage-commit-push.md)
- [github-sync](../skills/github-sync.md) - orchestrates this skill as the
  read-only pre-mutation evidence pass before `stage-commit-push`

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/git-diff/`](../../Skills/git-diff/)
- Primary procedure: [SKILL.md](../../Skills/git-diff/SKILL.md)
- Bundle files represented: 3
