---
type: skill
title: Prompt Contracts
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/prompt-contracts/agents/openai.yaml"
  - "Skills/prompt-contracts/README.md"
  - "Skills/prompt-contracts/SKILL.md"
---

**Summary:** Define a 5-part engineering spec (GOAL, CONSTRAINTS, FORMAT, DEFINITION OF DONE, FAILURE) before implementation so "done" has zero ambiguity. Immediately testable evidence stays in the blocking Definition of Done; evidence that genuinely requires later use or an external event is separated into a non-blocking Deferred Real-World Verification checklist. Use when the user explicitly invokes /prompt-contracts, use prompt-contracts, use the prompt-contracts skill, write a contract, define success criteria, define failure conditions, spec this out, what does done look like, or clear equivalents naming this skill.

## Purpose and use cases

Define a 5-part engineering spec (GOAL, CONSTRAINTS, FORMAT, DEFINITION OF DONE, FAILURE) before implementation so "done" has zero ambiguity. Immediately testable evidence stays in the blocking Definition of Done; evidence that genuinely requires later use or an external event is separated into a non-blocking Deferred Real-World Verification checklist. Use when the user explicitly invokes /prompt-contracts, use prompt-contracts, use the prompt-contracts skill, write a contract, define success criteria, define failure conditions, spec this out, what does done look like, or clear equivalents naming this skill.

This page represents the complete `Skills/prompt-contracts/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/prompt-contracts/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Execution** — a defined stage or concern in the skill procedure.
- **Contract** — a defined stage or concern in the skill procedure.
- **Contract Verification** — a defined stage or concern in the skill procedure.
- **Example contracts** — a defined stage or concern in the skill procedure.
- **When to use** — a defined stage or concern in the skill procedure.
- **When NOT to use** — a defined stage or concern in the skill procedure.
- **Configuration** — a defined stage or concern in the skill procedure.
- **Edge cases** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
- **Checklist Tick Discipline** — a defined stage or concern in the skill procedure.
- **In-Pass And Deferred Real-World Verification** — new section: immediately verifiable evidence stays blocking under Checklist Tick Discipline; checks that genuinely require later live use, elapsed time, user adoption, or an external event go to a non-blocking `## Deferred Real-World Verification` checklist that states each item's future trigger and required evidence.
- **No Invented Sync Constraints** — a defined stage or concern in the skill procedure.
- **Non-Blocking Wiki And Git Items** — a defined stage or concern in the skill procedure.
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

- [finalize-plan](../skills/finalize-plan.md)
- [finalize-task](../skills/finalize-task.md)
- [north-star](../skills/north-star.md)
- [plan-this](../skills/plan-this.md)
- [task-this](../skills/task-this.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/prompt-contracts/`](../../Skills/prompt-contracts/)
- Primary procedure: [SKILL.md](../../Skills/prompt-contracts/SKILL.md)
- Bundle files represented: 3
