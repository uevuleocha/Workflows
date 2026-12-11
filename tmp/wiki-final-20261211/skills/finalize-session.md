---
type: skill
title: Finalize Session
created: 2026-08-12
updated: 2026-09-25
status: current
tags: [skill, local-master]
sources:
  - "Skills/finalize-session/agents/openai.yaml"
  - "Skills/finalize-session/README.md"
  - "Skills/finalize-session/SKILL.md"
  - "Archive/Historical/Summaries/Skills/77.) Codex Session-Name 60-Character Cap and Plan 7 Finalization.md"
---

**Summary:** Finalize the current conversational work by running session-name and session-summary together, reconciling concrete session evidence against the current workspace wiki's unresolved-verification page, and then offering temporary-file cleanup. Use when the user invokes /finalize-session, $finalize-session, use finalize-session, "finalize this session", "name and summarize this session", "wrap up and name this chat", or clear equivalents. Requires a compulsory chat-session identifier, treats one unlabeled number as that identifier, routes optional summary overrides only when unambiguous, and never renames, closes, archives, or deletes the actual platform chat.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Not recorded         |
| Original writing LLM   | Not recorded         |
| Created                | Not recorded         |
| Artifact role          | Skill knowledge page |


## Purpose and use cases

Finalize the current conversational work by running session-name and session-summary together, reconciling concrete current-session evidence against the current workspace wiki's unresolved-verification page, and then offering temporary-file cleanup. It remains a convenience orchestrator: it owns invocation routing, input preflight, dependency guards, cross-turn resume behavior, the unresolved-verification checkpoint, the cleanup offer, and the combined receipt — nothing else. session-name owns the eight naming suggestions and session-summary owns the durable artifact. Requires a compulsory chat-session identifier, treats one unlabeled number as that identifier, routes optional summary overrides only when unambiguous, and never renames, closes, archives, or deletes the actual platform chat.

This page represents the complete `Skills/finalize-session/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/finalize-session/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Required Dependencies** — a defined stage or concern in the skill procedure.
- **Thin Orchestration Boundary** — a defined stage or concern in the skill procedure.
- **Naming ownership boundary** — `session-name` exclusively owns the direct,
  context-rich eight-option algorithm, uppercase display start, verbatim prefix,
  host caps, and non-blocking completion semantics.
- **Input Grammar** — a defined stage or concern in the skill procedure.
- **Preflight** — a defined stage or concern in the skill procedure.
- **Combined Execution** — a defined stage or concern in the skill procedure.
- **Unresolved Verification Reconciliation** — new checkpoint between the child
  runs and cleanup: compare concrete current-session evidence against the current
  workspace's `wiki/unresolved-verification.md` only (other workspaces only when
  explicitly named). Evidence-proven items are ticked directly in their finalized
  source artifact with an appended change-log row; deliberately unticked items get
  the standardized adjacent disposition marker; everything else is left untouched.
  Any reconciliation source edit is passed forward as current-session evidence so
  the new summary records it, while a no-change reconciliation manufactures no
  summary event. The wiki page itself is never edited and `wiki-sync` is never
  run — the next normal sync refreshes the view.
- **Temporary-File Cleanup Offer** — new final step: list agent-created temporary
  files across all workspaces written to during the session (transcript-based
  tracking preferred over directory scans; provenance-uncertain files flagged),
  then offer delete none (default), some, or all. Deletion requires an explicit
  user instruction; staged report-copy cleanup stays owned by finalize-report.
- **Clarification And Resume** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
- **Independent Child Invocation** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern
  in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — before the first first-party durable-artifact write
  in a stable session the skill now invokes `exact-model-confirmation-gate`, reuses
  the verified identity for the rest of that stable session, and fails closed if
  the gate is unavailable rather than guessing a model identity.
- **Output Shape** — a defined stage or concern in the skill procedure.
- **Behavior Scenarios** — a defined stage or concern in the skill procedure.
- **Related Skills** — a defined stage or concern in the skill procedure.
- **Validation** — a defined stage or concern in the skill procedure.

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

- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) -
  resolves the exact model before a direct change-log write (README.md, Related
  skills)
- [finalize-report](../skills/finalize-report.md) - owns staged-copy cleanup for
  reports; not duplicated by the cleanup offer
- [markdown-table-aligner](../skills/markdown-table-aligner.md) - validates
  tables after a direct finalized-artifact edit
- [session-name](../skills/session-name.md)
- [session-summary](../skills/session-summary.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Current source update

The session naming handoff now recognizes Codex's verified 60-character complete-label cap. ([local master](../../Skills/finalize-session/SKILL.md); [execution evidence](<../../Archive/Historical/Summaries/Skills/77.) Codex Session-Name 60-Character Cap and Plan 7 Finalization.md>)).

## Bundle provenance

- Canonical bundle: [`Skills/finalize-session/`](../../Skills/finalize-session/)
- Primary procedure: [SKILL.md](../../Skills/finalize-session/SKILL.md)
- Bundle files represented: 3

## Agent Change Log

| Date and Time       | Agent       | Model     | Action  | Scope            |
| ------------------- | ----------- | --------- | ------- | ---------------- |
| 2026-09-25-20:41:11 | Codex Agent | GPT 6 Sol | Updated | finalize-session |
