---
type: skill
title: GitHub Sync
created: 2026-08-20
updated: 2026-08-20
status: current
tags: [skill, local-master, git, orchestration]
sources:
  - "Skills/github-sync/SKILL.md"
  - "Skills/github-sync/README.md"
  - "Skills/github-sync/agents/openai.yaml"
  - "Skills/github-sync/scripts/test_github_sync_contract.py"
---

**Summary:** Chat-only orchestrator that runs git-diff and then stage-commit-push in one continuous autonomous pass using a user-supplied All or Particular scope, preserving both dependencies' safety gates and automatic hub-pointer synchronization, with no routine approval pause between the two children.

## Purpose and use cases

Inspect the current repository, then stage, commit, push, and when applicable synchronize its parent hub pointer in one continuous safe workflow ([SKILL.md](../../Skills/github-sync/SKILL.md)). It coordinates `git-diff` and `stage-commit-push`; it never weakens or replaces either dependency's safety rules. It is a chat-only orchestrator: the delegated child `git-diff` owns any table content, and this skill creates no file-based Markdown table of its own.

This page represents the complete `Skills/github-sync/` bundle as one canonical skill; the local-master files remain authoritative.

## Invocation and selection

Direct triggers: `/github-sync all`, `/github-sync particular <path>...`, `use github-sync all`, "GitHub sync all", "GitHub sync particular <path>...", and clear equivalents explicitly requesting the complete inspect, stage, commit, and push workflow ([SKILL.md](../../Skills/github-sync/SKILL.md)).

A direct invocation with an unambiguous scope authorizes the ordinary safe workflow end to end. The skill must not insert a preview, approval, or handoff pause between the two child skills; non-blocking observations are reported after execution.

## Core workflow

1. Resolve the current repository through `git-diff` and run its complete read-only workflow.
2. Preserve the canonical git-diff report as the pre-mutation evidence packet; ordinary dirty-state findings do not trigger a continue-or-stop question, because the requested staging scope already supplies that decision.
3. Immediately invoke `stage-commit-push` with the exact All or Particular scope and any explicit hub-sync opt-out from the original invocation.
4. Let `stage-commit-push` draft the commit message, commit, push, prove the remote result, and automatically perform eligible pointer-only hub synchronization.
5. Stop only when a dependency hits a genuine safety condition (remote-ahead/diverged, pre-existing unpushed commits, unrelated staged state, dirty nested content, missing remote/upstream, destructive-recovery, or secret-safety gates) or a required input is missing.
6. After success or a required stop, report both the pre-mutation diff result and the complete `stage-commit-push` outcome, including the loud hub-pointer status ([SKILL.md](../../Skills/github-sync/SKILL.md)).

## Inputs and outputs

Required input: exactly one staging scope — **All** (pass `All` to `stage-commit-push`) or **Particular** (pass the exact user-named paths without widening or rewriting them). A missing or genuinely ambiguous scope is a required user-owned input question asked before mutation, not a routine approval gate. An explicit `no hub sync` / `nested only` opt-out is preserved and passed through unchanged ([SKILL.md](../../Skills/github-sync/SKILL.md)).

Outputs: the report leads with one of `GitHub sync completed.`, `GitHub sync stopped safely before mutation.`, or `Nested push completed; hub pointer synchronization was blocked.`, followed by the requested scope and repository, the canonical git-diff result, the nested commit and pushed-proof result, hub pointer synchronization status (hub path, pointer path, commit, verified remote gitlink), and any stop condition or non-blocking follow-up. No post-execution approval question is asked merely because a recommendation exists.

## Safety boundaries and approval gates

- Dependency gate: both `git-diff` and `stage-commit-push` must be installed; if either is unavailable, stop before mutation, name it, and point to its install route. Never improvise a partial replacement.
- If `git-diff` cannot resolve a repository or complete its read-only evidence, `stage-commit-push` is never invoked.
- If the nested push succeeds but hub synchronization is blocked, preserve the successful push and report the pointer status exactly as `stage-commit-push` requires.
- Never improvise pull, merge, rebase, reset, clean, hook bypass, force-push, remote replacement, or credential handling ([SKILL.md](../../Skills/github-sync/SKILL.md)).

## Dependencies and related skills

- [git-diff](../skills/git-diff.md) - required read-only pre-mutation evidence pass ([README.md](../../Skills/github-sync/README.md))
- [stage-commit-push](../skills/stage-commit-push.md) - required scoped commit, push, proof, and hub-pointer workflow ([README.md](../../Skills/github-sync/README.md))
- [github-file-this](../skills/github-file-this.md) and [github-involvement](../skills/github-involvement.md) - the sibling GitHub skills for publication and involvement tracking; despite the shared GitHub name, this skill is local Git repository sync only (inference from names and scopes)

## Platform considerations

- Platform-neutral; requires a Git repository and both child skills. Git mutation behavior is tested only through the disposable suites shipped by `git-diff` and `stage-commit-push`.

## Validation and failure conditions

Validation runs the official folder-style skill validator in Python UTF-8 mode plus `python -B -X utf8 scripts/test_github_sync_contract.py`, confirming: All and Particular scopes pass through exactly; a missing scope stops before mutation; `git-diff` always precedes `stage-commit-push` with no routine approval pause; both dependencies' genuine safety gates remain authoritative; automatic eligible hub-pointer synchronization stays ON unless explicitly opted out; and the `## Markdown Table Alignment` section remains present with delegated tables preserving the child workflow's aligned canonical output ([SKILL.md](../../Skills/github-sync/SKILL.md)). The skill also carries the workspace pipe-alignment rule (80-character cell cap, ASCII-only glyphs in cells) for every table it writes, including the delegated git-diff report.

## Bundle provenance

- Canonical bundle: [`Skills/github-sync/`](../../Skills/github-sync/)
- Primary procedure: [SKILL.md](../../Skills/github-sync/SKILL.md)
- Bundle files represented: 4
