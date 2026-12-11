---
type: skill
title: Session Summary
created: 2026-07-16
updated: 2026-12-11
status: current
tags: [skill, local-master]
sources:
  - "Skills/session-summary/agents/openai.yaml"
  - "Skills/session-summary/README.md"
  - "Skills/session-summary/SKILL.md"
  - "Archive/Historical/Summaries/Skills/76.) Session-Summary Buzz Multi-Agent Continuity Mode, Verification and Finalization.md"
---

**Summary:** Create chat/session summary files for continuity after implementation, debugging, planning, or architecture sessions. Use when explicitly invoked with /session-summary or when the user asks to use the session-summary skill. For natural phrases like "session summary", "chat summary", "wrap up", "handoff", or "summarize this session", first confirm the user wants the saved session-summary workflow before creating or editing files. Produces durable markdown summaries with verbose 🎭 ACTS breakdowns, project/topic/session metadata, active plan status, and next-session pickup context.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Not recorded         |
| Original writing LLM   | Not recorded         |
| Created                | Not recorded         |
| Artifact role          | Skill knowledge page |


## Purpose and use cases

Create chat/session summary files for continuity after implementation, debugging, planning, or architecture sessions. Use when explicitly invoked with /session-summary or when the user asks to use the session-summary skill. For natural phrases like "session summary", "chat summary", "wrap up", "handoff", or "summarize this session", first confirm the user wants the saved session-summary workflow before creating or editing files. Produces durable markdown summaries with verbose 🎭 ACTS breakdowns, project/topic/session metadata, active plan status, and next-session pickup context.

This page represents the complete `Skills/session-summary/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/session-summary/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Caller-Supplied Overrides** — a defined stage or concern in the skill procedure.
- **Required Review** — a defined stage or concern in the skill procedure.
- **Active Plan Handling** — a defined stage or concern in the skill procedure.
- **Output Location And Filename** — a defined stage or concern in the skill procedure.
- **Summary Style** — a defined stage or concern in the skill procedure.
- **🎭 ACT I: The Session Re-Entry and Canonical Contract Reload** — a defined stage or concern in the skill procedure.
- **🎭 ACT II: The Drawing Engine Reality Check** — a defined stage or concern in the skill procedure.
- **🎭 ACT III: The `_showArchivedSrCounts` Debate** — a defined stage or concern in the skill procedure.
- **Required Summary Template** — a defined stage or concern in the skill procedure.
- **Agent Provenance** — a defined stage or concern in the skill procedure.
- **🎭 ACT I: [Specific Act Title]** — a defined stage or concern in the skill procedure.
- **🎭 ACT II: [Specific Act Title]** — a defined stage or concern in the skill procedure.
- **🎭 FINAL ACT: Definition of Done** — a defined stage or concern in the skill procedure.
- **Final State At End Of Session** — a defined stage or concern in the skill procedure.
- **Files Created Or Modified** — a defined stage or concern in the skill procedure.
- **Verification Performed** — a defined stage or concern in the skill procedure.
- **Known Issues / Pending Work** — a defined stage or concern in the skill procedure.
- **Next Session Pickup** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
- **Agent Change Log** — a defined stage or concern in the skill procedure.
- **Definition of Done ACT** — a defined stage or concern in the skill procedure.
- **🎭 FINAL ACT: Definition of Done** — a defined stage or concern in the skill procedure.
- **Writing Rules** — a defined stage or concern in the skill procedure.
- **Style Notes** — a defined stage or concern in the skill procedure.
- **Delegated Return Reports (Session-Summary Family)** — a defined stage or concern in the skill procedure.
- **Delegation Ledger** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — now requires [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) before the first model-attributed durable-artifact write of a stable session; reuses the gate's verified identity for later writes, asks the user once when runtime evidence cannot establish the model, fails closed when the gate is unavailable, and never rewrites historical provenance or change-log rows.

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

- [antigravity-workspace-chat-migration](../skills/antigravity-workspace-chat-migration.md)
- [claude-workspace-chat-migration](../skills/claude-workspace-chat-migration.md)
- [codex-workspace-chat-migration](../skills/codex-workspace-chat-migration.md)
- [delegate-this](../skills/delegate-this.md)
- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md)
- [finalize-delegation](../skills/finalize-delegation.md)
- [finalize-session](../skills/finalize-session.md)
- [html-this](../skills/html-this.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [pdf-this](../skills/pdf-this.md)
- [session-name](../skills/session-name.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## OpenBot mode

**Mode C -- OpenBot continuity** activates automatically only inside OpenBot. It keeps everything Mode A records, adds the Mode B participation narrative, a `## OpenBot Resume Cues` section, and the OpenBot sign-off conventions, and never adds participants to Agent Provenance.

## Current source update

Buzz multi-agent continuity has automatic Mode A/B selection and structured resume cues. ([local master](../../Skills/session-summary/SKILL.md); [execution evidence](<../../Archive/Historical/Summaries/Skills/76.) Session-Summary Buzz Multi-Agent Continuity Mode, Verification and Finalization.md>)).

## Bundle provenance

- Canonical bundle: [`Skills/session-summary/`](../../Skills/session-summary/)
- Primary procedure: [SKILL.md](../../Skills/session-summary/SKILL.md)
- Bundle files represented: 3

## Agent Change Log

| Date and Time       | Agent        | Model          | Action  | Scope                    |
| ------------------- | ------------ | -------------- | ------- | ------------------------ |
| 2026-09-25-20:41:11 | Codex Agent  | GPT 6 Sol      | Updated | session-summary          |
| 2026-12-11-04:52:00 | Hermes Agent | deepseek-flash | Updated | OpenBot mode + table cap |
