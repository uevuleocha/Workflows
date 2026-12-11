---
type: pattern
title: Approval Gates and Greenlight
created: 2026-07-16
updated: 2026-07-16
status: current
tags: [pattern, cross-skill]
sources:
  - "Skills/green-light/SKILL.md"
  - "Skills/reverse-prompting/SKILL.md"
  - "Skills/ltney/SKILL.md"
  - "Skills/wiki-this/SKILL.md"
  - "Skills/wiki-sync/SKILL.md"
---

**Summary:** Approval gates separate design, permission, implementation, review, and lifecycle closure without bypassing workspace safety.

## Definition and purpose

Approval gates separate design, permission, implementation, review, and lifecycle closure without bypassing workspace safety.

This pattern is synthesized from repeated rules across the participating local
masters. (inference) Its value is the shared contract between skills, not a new
procedure that overrides any individual skill.

## Participating skills

- [green-light](../skills/green-light.md)
- [reverse-prompting](../skills/reverse-prompting.md)
- [ltney](../skills/ltney.md)
- [wiki-this](../skills/wiki-this.md)
- [wiki-sync](../skills/wiki-sync.md)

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
