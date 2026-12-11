---
type: skill
title: Verify This
created: 2026-08-12
updated: 2026-12-11
status: current
tags: [skill, local-master]
sources:
  - "Skills/verify-this/agents/openai.yaml"
  - "Skills/verify-this/README.md"
  - "Skills/verify-this/SKILL.md"
  - "Archive/Historical/Prompts/Skills/34.) Verify This Change Log Row On Writeback_executed.md"
---

**Summary:** "Confirm that work done by an implementation agent actually met its goals and definitions of done — read the contract, diff the implementation, and write a new feedback subsection into the durable artifact so the orchestrator is never blocked waiting. Use when the user explicitly invokes /verify-this, use verify-this, asks to verify the work, asks to check that goals/DoD were met, asks to confirm an implementation agent did the work well, or hands the orchestrator back to verify a prompt/plan/task that another agent implemented. Anti-over-sabi by design — report unmet goals and blatant defects, never hunt edge cases or nitpick."

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Not recorded         |
| Original writing LLM   | Not recorded         |
| Created                | Not recorded         |
| Artifact role          | Skill knowledge page |


## Purpose and use cases

"Confirm that work done by an implementation agent actually met its goals and definitions of done — read the contract, diff the implementation, and write a new feedback subsection into the durable artifact so the orchestrator is never blocked waiting. Use when the user explicitly invokes /verify-this, use verify-this, asks to verify the work, asks to check that goals/DoD were met, asks to confirm an implementation agent did the work well, or hands the orchestrator back to verify a prompt/plan/task that another agent implemented. Anti-over-sabi by design — report unmet goals and blatant defects, never hunt edge cases or nitpick."

This page represents the complete `Skills/verify-this/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/verify-this/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **The Anti-Over-Sabi Discipline (Governing Frame)** — a defined stage or concern in the skill procedure.
- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Relationship To Sibling Skills** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Verification Workflow** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
- **No-Don't-Make-Me-Wait — Why It Is By Default** — a defined stage or concern in the skill procedure.
- **Provenance In The Feedback Subsection** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
- **Output Format** — a defined stage or concern in the skill procedure.
- **Checklist Tick Discipline** — a defined stage or concern in the skill procedure.
- **In-Pass And Deferred Real-World Verification** — new section: immediately verifiable evidence stays blocking under Checklist Tick Discipline; checks that genuinely require later live use, elapsed time, user adoption, or an external event go to a non-blocking `## Deferred Real-World Verification` checklist that states each item's future trigger and required evidence.
- **No Invented Sync Constraints** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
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

- [finalize-north-star](../skills/finalize-north-star.md)
- [finalize-plan](../skills/finalize-plan.md)
- [finalize-prompt](../skills/finalize-prompt.md)
- [finalize-task](../skills/finalize-task.md)
- [inspect](../skills/inspect.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [north-star](../skills/north-star.md)
- [plan-this](../skills/plan-this.md)
- [prompt-this](../skills/prompt-this.md)
- [subagent-verification-loops](../skills/subagent-verification-loops.md)
- [task-this](../skills/task-this.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## OpenBot mode

In OpenBot the reviewer seat must come from a different model lab than the builder (a named default applies when the builder is outside Anthropic), and the resolver seat may be neither the builder nor the reviewer.

## Current source update

A feedback writeback must append the corresponding artifact Agent Change Log row in the same pass. ([local master](../../Skills/verify-this/SKILL.md); [execution evidence](<../../Archive/Historical/Prompts/Skills/34.) Verify This Change Log Row On Writeback_executed.md>)).

## Bundle provenance

- Canonical bundle: [`Skills/verify-this/`](../../Skills/verify-this/)
- Primary procedure: [SKILL.md](../../Skills/verify-this/SKILL.md)
- Bundle files represented: 3

## Agent Change Log

| Date and Time       | Agent        | Model          | Action  | Scope                    |
| ------------------- | ------------ | -------------- | ------- | ------------------------ |
| 2026-09-25-20:41:11 | Codex Agent  | GPT 6 Sol      | Updated | verify-this              |
| 2026-12-11-04:52:00 | Hermes Agent | deepseek-flash | Updated | OpenBot mode + table cap |
