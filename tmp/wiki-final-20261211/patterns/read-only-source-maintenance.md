---
type: pattern
title: Read-Only Source Maintenance
created: 2026-07-16
updated: 2026-07-16
status: current
tags: [pattern, cross-skill]
sources:
  - "Skills/wiki-this/SKILL.md"
  - "Skills/wiki-sync/SKILL.md"
  - "Skills/codex-workspace-chat-migration/SKILL.md"
  - "Skills/claude-workspace-chat-migration/SKILL.md"
  - "Skills/antigravity-workspace-chat-migration/SKILL.md"
  - "Skills/hermes-workspace-chat-migration/SKILL.md"
  - "Skills/zcode-workspace-chat-migration/SKILL.md"
---

**Summary:** Maintenance roles synthesize or migrate from sources while preserving source immutability and verifying before-and-after evidence.

## Definition and purpose

Maintenance roles synthesize or migrate from sources while preserving source immutability and verifying before-and-after evidence.

This pattern is synthesized from repeated rules across the participating local
masters. (inference) Its value is the shared contract between skills, not a new
procedure that overrides any individual skill.

## Participating skills

- [wiki-this](../skills/wiki-this.md)
- [wiki-sync](../skills/wiki-sync.md)
- [codex-workspace-chat-migration](../skills/codex-workspace-chat-migration.md)
- [claude-workspace-chat-migration](../skills/claude-workspace-chat-migration.md)
- [antigravity-workspace-chat-migration](../skills/antigravity-workspace-chat-migration.md)
- [hermes-workspace-chat-migration](../skills/hermes-workspace-chat-migration.md)
- [zcode-workspace-chat-migration](../skills/zcode-workspace-chat-migration.md)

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
