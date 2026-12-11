---
type: skill
title: Brainstorm
created: 2026-07-16
updated: 2026-09-25
status: current
tags: [skill, local-master]
sources:
  - "Skills/brainstorm/agents/openai.yaml"
  - "Skills/brainstorm/README.md"
  - "Skills/brainstorm/scripts/brainstorm_state.py"
  - "Skills/brainstorm/scripts/verify_brainstorm_state.py"
  - "Skills/brainstorm/SKILL.md"
  - "Archive/Historical/Summaries/Skills/73.) Brainstorm Schema V2 Repair, Prompt 33 Finalization and Five-Platform Sync.md"
---

**Summary:** Enter persistent Brainstorming mode for a capture-first, one-question-at-a-time interview that explores broadly, pressure-tests respectfully, checkpoints every answer, and converges on a user-approved North Star. Use when the user explicitly invokes /brainstorm, $brainstorm, use brainstorm, use the brainstorm skill, or clearly asks to enter Brainstorming mode.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Not recorded         |
| Original writing LLM   | Not recorded         |
| Created                | Not recorded         |
| Artifact role          | Skill knowledge page |


## Purpose and use cases

Enter persistent Brainstorming mode for a capture-first, one-question-at-a-time interview that explores broadly, pressure-tests respectfully, checkpoints every answer, and converges on a user-approved North Star. Use when the user explicitly invokes /brainstorm, $brainstorm, use brainstorm, use the brainstorm skill, or clearly asks to enter Brainstorming mode.

This page represents the complete `Skills/brainstorm/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/brainstorm/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Brainstorming Mode Contract** — a defined stage or concern in the skill procedure.
- **Artifact Vocabulary** — a defined stage or concern in the skill procedure.
- **State Helper** — a defined stage or concern in the skill procedure.
- **Resolve Before Question 1** — a defined stage or concern in the skill procedure.
- **Capture Schema** — a defined stage or concern in the skill procedure.
- **North Star Timing** — a defined stage or concern in the skill procedure.
- **Interview Protocol** — a defined stage or concern in the skill procedure.
- **Exploratory Personality** — a defined stage or concern in the skill procedure.
- **Conditional Explanation Skills** — a defined stage or concern in the skill procedure.
- **Corrections, Contradictions, And Flags** — a defined stage or concern in the skill procedure.
- **Pause, Resume, And Reopen** — a defined stage or concern in the skill procedure.
- **Completeness Backstop And Handoff** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — before the first first-party durable-artifact write
  in a stable session the skill now invokes `exact-model-confirmation-gate`, reuses
  the verified identity for the rest of that stable session, and fails closed if
  the gate is unavailable rather than guessing a model identity.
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
  required before the first model-attributed durable-artifact write in each stable
  session (README.md, Exact model dependency)
- [analogy](../skills/analogy.md)
- [finalize-brainstorm](../skills/finalize-brainstorm.md)
- [for-dummies](../skills/for-dummies.md)
- [green-light](../skills/green-light.md)
- [html-this](../skills/html-this.md)
- [pdf-this](../skills/pdf-this.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Current source update

Schema v2 preserves existing state during rendering and migration, carries feedback and provenance, and adds regression checks for destructive render paths. ([local master](../../Skills/brainstorm/SKILL.md); [execution evidence](<../../Archive/Historical/Summaries/Skills/73.) Brainstorm Schema V2 Repair, Prompt 33 Finalization and Five-Platform Sync.md>)).

## Bundle provenance

- Canonical bundle: [`Skills/brainstorm/`](../../Skills/brainstorm/)
- Primary procedure: [SKILL.md](../../Skills/brainstorm/SKILL.md)
- Bundle files represented: 5

## Agent Change Log

| Date and Time       | Agent       | Model     | Action  | Scope      |
| ------------------- | ----------- | --------- | ------- | ---------- |
| 2026-09-25-20:41:11 | Codex Agent | GPT 6 Sol | Updated | brainstorm |
