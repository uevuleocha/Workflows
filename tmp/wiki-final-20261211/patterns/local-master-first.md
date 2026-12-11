---
type: pattern
title: Local Master First
created: 2026-07-16
updated: 2026-07-16
status: current
tags: [pattern, cross-skill]
sources:
  - "Skills/global-skills-creator/SKILL.md"
  - "Skills/global-skills-creator-auto/SKILL.md"
  - "Skills/global-sync/SKILL.md"
  - "Skills/inspect/SKILL.md"
---

**Summary:** Reusable skill work begins and is verified in this workspace before any explicitly requested global synchronization.

## Definition and purpose

Reusable skill work begins and is verified in this workspace before any explicitly requested global synchronization.

This pattern is synthesized from repeated rules across the participating local
masters. (inference) Its value is the shared contract between skills, not a new
procedure that overrides any individual skill.

## Participating skills

- [global-skills-creator](../skills/global-skills-creator.md)
- [global-skills-creator-auto](../skills/global-skills-creator-auto.md)
- [global-sync](../skills/global-sync.md)
- [inspect](../skills/inspect.md)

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
