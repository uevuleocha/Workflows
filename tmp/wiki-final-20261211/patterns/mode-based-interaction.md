---
type: pattern
title: Mode-Based Interaction
created: 2026-07-16
updated: 2026-07-16
status: current
tags: [pattern, cross-skill]
sources:
  - "Skills/brainstorm/SKILL.md"
  - "Skills/debug/SKILL.md"
  - "Skills/initialize/SKILL.md"
  - "Skills/ltney/SKILL.md"
  - "Skills/for-dummies/SKILL.md"
  - "Skills/analogy/SKILL.md"
  - "Skills/reverse-prompting/SKILL.md"
---

**Summary:** Conversation modes change how agents question, reason, explain, debug, or pause execution while preserving the project contract.

## Definition and purpose

Conversation modes change how agents question, reason, explain, debug, or pause execution while preserving the project contract.

This pattern is synthesized from repeated rules across the participating local
masters. (inference) Its value is the shared contract between skills, not a new
procedure that overrides any individual skill.

## Participating skills

- [brainstorm](../skills/brainstorm.md)
- [debug](../skills/debug.md)
- [initialize](../skills/initialize.md)
- [ltney](../skills/ltney.md)
- [for-dummies](../skills/for-dummies.md)
- [analogy](../skills/analogy.md)
- [reverse-prompting](../skills/reverse-prompting.md)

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
