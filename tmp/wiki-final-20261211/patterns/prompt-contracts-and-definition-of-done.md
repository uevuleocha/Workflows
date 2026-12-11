---
type: pattern
title: Prompt Contracts and Definition of Done
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [pattern, cross-skill]
sources:
  - "Skills/prompt-contracts/SKILL.md"
  - "Skills/plan-this/SKILL.md"
  - "Skills/task-this/SKILL.md"
  - "Skills/finalize-plan/SKILL.md"
---

**Summary:** Five-part contracts make goals, constraints, formats, completion evidence, and failure conditions explicit before implementation.

## Definition and purpose

Five-part contracts make goals, constraints, formats, completion evidence, and failure conditions explicit before implementation.

This pattern is synthesized from repeated rules across the participating local
masters. (inference) Its value is the shared contract between skills, not a new
procedure that overrides any individual skill.

## Participating skills

- [prompt-contracts](../skills/prompt-contracts.md)
- [plan-this](../skills/plan-this.md)
- [task-this](../skills/task-this.md)
- [finalize-plan](../skills/finalize-plan.md)

## Rules and lifecycle

- Read the current workspace contract before acting.
- Use the specialist skill that owns the current lifecycle stage.
- Preserve explicit approval and verification gates.
- Treat authoritative files and runtime evidence as stronger than memory.
- Keep unrelated user work and source-of-truth material unchanged.

## Safety and edge cases

Conflicts are resolved by direct user instruction, then the workspace contract,
then the owning skill. A shared pattern never grants broader permissions than its
participating skills.

## Evidence

See the sources paths above and the linked canonical Skill pages. A
related refinement -- splitting blocking In-Pass Verification from
non-blocking Deferred Real-World Verification in completion checklists
-- is tracked per skill in the
[durable-artifact-skill-registry](../operations/durable-artifact-skill-registry.md).
