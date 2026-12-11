---
type: skill
title: Stage Commit Push
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/stage-commit-push/agents/openai.yaml"
  - "Skills/stage-commit-push/README.md"
  - "Skills/stage-commit-push/SKILL.md"
---

**Summary:** Deterministic, explicitly invoked stage/commit/push workflow with scoped staging, remote safety gates, and automatic loud hub pointer synchronization when the current repository is a parent hub submodule.

## Purpose and use cases

Deterministic, explicitly invoked stage/commit/push workflow with scoped staging, remote safety gates, and automatic loud hub pointer synchronization when the current repository is a parent hub submodule.

This page represents the complete `Skills/stage-commit-push/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/stage-commit-push/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Invocation** — run only for `/stage-commit-push`, `use stage-commit-push`,
  "stage commit push", "stage, commit, and push", or an equally explicit
  full-workflow request. An explicit invocation with an unambiguous scope
  authorizes the ordinary safe workflow end to end; the skill does not pause
  for routine approvals once the scope is known and stops only for a missing
  required input or a safety condition it names itself.
- **Scope Modes** — All (`git add -A`) or Particular (`git add -A -- <path>...`);
  ambiguous scope asks before mutation. In Particular mode the named paths
  govern only the current repository's commit; eligible pointer-only hub
  synchronization remains a separate automatic follow-up and does not expand
  the nested staging scope or need a second approval.
- **Repository Determination** — resolve the root with
  `git rev-parse --show-toplevel`, then walk ancestors matching `.gitmodules`
  and tracked mode `160000` entries; nesting is recognized only on an exact
  canonical-path match, never merely because another `.git` exists above.
  Nested content and hub changes are never mixed in one commit.
- **Pre-Flight for Any Repository** — require `origin` and upstream, fetch,
  hard-stop on remote-ahead/diverged, list unpushed commits and require
  explicit approval before pushing them, and snapshot pre-existing staged
  paths so Particular mode cannot let unrelated staged state ride along.
- **Nested Repository Push** — stage the exact scope, verify the staged list,
  draft an imperative message from the staged diff, append the
  `Agent: <Platform>` trailer (executing platform, never the model), commit,
  push, and prove the pushed commit is reachable from the upstream after a
  fetch (a bare push success message is insufficient when the upstream is
  ambiguous).
- **Hub Pointer Synchronization** — ON by default for nested repositories
  unless the user explicitly opts out (`no hub sync`, `nested only`,
  `declined by user` status). Eligibility gates include proved-pushed nested
  HEAD, exact mode-`160000` path tracking, no lowercase-`m` uncommitted nested
  content (never syncable), healthy hub remote/branch/upstream, and no
  unrelated staged hub paths. The pointer-only operation stages exactly one
  path (never `git add -A`), verifies the single `160000` gitlink equals the
  proved-pushed SHA, commits separately (e.g. `Bump <name> submodule pointer
  to <sha7>`), pushes, and verifies the remote hub records the gitlink.
- **Failure and Recovery** — a failed nested push or proof never touches the
  hub; a blocked hub gate leaves the successful nested push intact; an unpushed
  hub pointer commit is reported, never rewritten, amended, or force-pushed;
  no improvised pull/merge/rebase/reset/clean/hook-skip recovery.
- **Reporting** — always report both repositories loudly: nested repo, scope,
  commit, pushed-proof, plus a mandatory hub-pointer status block
  (`committed and pushed | declined by user | blocked | not applicable`) with
  hub path, pointer path, pointer commit, and verified remote gitlink.
- **Markdown Table Alignment** — the portable pipe-alignment rule (80-character
  cell cap, overflow pointers, ASCII-only glyphs in cells, rendered visual
  alignment authoritative) applies to every table this skill writes.
- **Validation** — confirm scope-exact staging, the platform trailer,
  upstream-reachability before hub mutation, sync-ON default, loud pointer
  status, single-gitlink hub commits, lowercase-`m` blocking, and independent
  gates in both repositories; when updating the skill, run the folder-style
  validator in Python UTF-8 mode and
  `python -B -X utf8 scripts/test_autonomy.py`, which uses only disposable
  repositories under the workspace `tmp/` folder.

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

- [git-diff](../skills/git-diff.md) - the read-only review pass that naturally
  precedes this skill ([README.md](../../Skills/stage-commit-push/README.md))
- [github-sync](../skills/github-sync.md) - chat-only orchestrator that runs
  `git-diff` and then this skill in one continuous pass with a user-supplied
  All or Particular scope

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/stage-commit-push/`](../../Skills/stage-commit-push/)
- Primary procedure: [SKILL.md](../../Skills/stage-commit-push/SKILL.md)
- Bundle files represented: 3
