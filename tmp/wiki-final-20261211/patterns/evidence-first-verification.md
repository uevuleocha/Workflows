---
type: pattern
title: Evidence-First Verification
created: 2026-07-16
updated: 2026-07-16
status: current
tags: [pattern, cross-skill]
sources:
  - "Skills/inspect/SKILL.md"
  - "Skills/debug/SKILL.md"
  - "Skills/git-diff/SKILL.md"
  - "Skills/finalize-plan/SKILL.md"
  - "Skills/finalize-task/SKILL.md"
  - "Skills/finalize-prompt/SKILL.md"
  - "Skills/finalize-report/SKILL.md"
---

**Summary:** Inspection, debugging, diff review, and finalization require authoritative evidence rather than plausible completion claims.

## Definition and purpose

Inspection, debugging, diff review, and finalization require authoritative evidence rather than plausible completion claims.

This pattern is synthesized from repeated rules across the participating local
masters. (inference) Its value is the shared contract between skills, not a new
procedure that overrides any individual skill.

## Participating skills

- [inspect](../skills/inspect.md)
- [debug](../skills/debug.md)
- [git-diff](../skills/git-diff.md)
- [finalize-plan](../skills/finalize-plan.md)
- [finalize-task](../skills/finalize-task.md)
- [finalize-prompt](../skills/finalize-prompt.md)
- [finalize-report](../skills/finalize-report.md)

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
