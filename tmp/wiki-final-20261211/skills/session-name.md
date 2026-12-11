---
type: skill
title: Session Name
created: 2026-07-16
updated: 2026-09-25
status: current
tags: [skill, local-master]
sources:
  - "Skills/session-name/agents/openai.yaml"
  - "Skills/session-name/README.md"
  - "Skills/session-name/SKILL.md"
  - "Archive/Historical/Plans/Skills/7.) Session Name Codex Character Cap_finalized.md"
---

**Summary:** Suggest exactly eight direct, context-rich chat-session names grounded in the session's narrative center, meaningful change, outcome, distinguishing context, and strongest evidence. Draft only the eight visible options, rank the strongest overall name first, avoid fixed option slots and hidden candidate pools, and never default to a `From X to Y` opening. Selection and the optional `N.)` prefix remain non-blocking. Mechanically enforce Codex's 60-character cap, Antigravity/Gemini's 70-character cap including any prefix, Hermes's 100-character cap including any prefix, and the Claude/zCode 240-character default excluding the prefix. Suggestion-only; never renames a chat or creates a file.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Not recorded         |
| Original writing LLM   | Not recorded         |
| Created                | Not recorded         |
| Artifact role          | Skill knowledge page |


## Purpose and use cases

Generate eight context-rich names directly from a grounded fact map and the session's narrative center. Each option should identify the primary subject plus the meaningful change, outcome, or distinguishing evidence; substantial sessions receive earned detail where the host budget permits. The strongest overall representation appears first, while the remaining options differ semantically without fixed angle slots, journey framing by default, or shallow milestone rephrasing.

This page represents the complete `Skills/session-name/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/session-name/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Invocation** — a defined stage or concern in the skill procedure.
- **When NOT to use it** — a defined stage or concern in the skill procedure.
- **Workflow** — establishes the host budget, builds a grounded fact map, resolves
  the narrative center, drafts exactly eight visible names directly, applies
  context and language quality gates, then measures every complete label.
- **Naming Rules** — strongest overall option first, no fixed slots or hidden
  candidate pool, no default `From X to Y` opening, and earned detail without
  padding or shallow rephrasing.
- **Host Length Rules** — Codex 60 including prefix, Antigravity/Gemini 70
  including prefix, Hermes 100 including prefix, and Claude/zCode 240 by
  default excluding prefix.
- **Selection And Co-Invocation** — selection remains optional and co-invoked
  work continues after all eight suggestions are emitted.
- **Mid-Session Use** — a defined stage or concern in the skill procedure.
- **Scope And Safety** — a defined stage or concern in the skill procedure.
- **Output Shape** — a defined stage or concern in the skill procedure.
- **Failure Conditions** — a defined stage or concern in the skill procedure.
- **Behavior Scenarios** — a defined stage or concern in the skill procedure.
- **Examples** — a defined stage or concern in the skill procedure.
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

- [finalize-session](../skills/finalize-session.md)
- [plan-this](../skills/plan-this.md)
- [prompt-this](../skills/prompt-this.md)
- [report-this](../skills/report-this.md)
- [session-summary](../skills/session-summary.md)
- [task-this](../skills/task-this.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Current source update

Codex suggestions must fit 60 characters including the optional prefix; Antigravity, Hermes, and other host caps remain separately defined. ([local master](../../Skills/session-name/SKILL.md); [execution evidence](<../../Archive/Historical/Plans/Skills/7.) Session Name Codex Character Cap_finalized.md>)).

## Bundle provenance

- Canonical bundle: [`Skills/session-name/`](../../Skills/session-name/)
- Primary procedure: [SKILL.md](../../Skills/session-name/SKILL.md)
- Bundle files represented: 4

## Agent Change Log

| Date and Time       | Agent       | Model     | Action  | Scope        |
| ------------------- | ----------- | --------- | ------- | ------------ |
| 2026-09-25-20:41:11 | Codex Agent | GPT 6 Sol | Updated | session-name |
