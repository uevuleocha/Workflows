---
type: pattern
title: Artifact Lifecycle
created: 2026-07-16
updated: 2026-07-16
status: current
tags: [pattern, cross-skill]
sources:
  - "Skills/plan-this/SKILL.md"
  - "Skills/prompt-this/SKILL.md"
  - "Skills/task-this/SKILL.md"
  - "Skills/report-this/SKILL.md"
  - "Skills/delegate-this/SKILL.md"
  - "Skills/finalize-plan/SKILL.md"
  - "Skills/finalize-prompt/SKILL.md"
  - "Skills/finalize-task/SKILL.md"
  - "Skills/finalize-report/SKILL.md"
  - "Skills/finalize-delegation/SKILL.md"
---

**Summary:** Plans, prompts, tasks, reports, delegations, and summaries use explicit active-to-historical lifecycles with specialist finalizers.

## Definition and purpose

Plans, prompts, tasks, reports, delegations, and summaries use explicit active-to-historical lifecycles with specialist finalizers.

This pattern is synthesized from repeated rules across the participating local
masters. (inference) Its value is the shared contract between skills, not a new
procedure that overrides any individual skill.

## Participating skills

- [plan-this](../skills/plan-this.md)
- [prompt-this](../skills/prompt-this.md)
- [task-this](../skills/task-this.md)
- [report-this](../skills/report-this.md)
- [delegate-this](../skills/delegate-this.md)
- [finalize-plan](../skills/finalize-plan.md)
- [finalize-prompt](../skills/finalize-prompt.md)
- [finalize-task](../skills/finalize-task.md)
- [finalize-report](../skills/finalize-report.md)
- [finalize-delegation](../skills/finalize-delegation.md)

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

See the sources paths above and the linked canonical Skill pages.
