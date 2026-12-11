---
type: platform
title: Claude
created: 2026-07-16
updated: 2026-07-16
status: current
tags: [platform, agent]
sources:
  - "Skills/global-sync/SKILL.md"
  - "Skills/claude-workspace-chat-migration/SKILL.md"
---

**Summary:** Claude consumes synchronized skills and workspace contracts while retaining its own desktop conversation-state model.

## Role in this workspace

Claude consumes synchronized skills and workspace contracts while retaining its own desktop conversation-state model.

## Installation and compatibility model

The Workflows copy is the local master. Global installation is a separate,
explicitly approved operation governed by [Global Skill Synchronization](../operations/global-skill-synchronization.md).

## Related skills

- [global-sync](../skills/global-sync.md)
- [claude-workspace-chat-migration](../skills/claude-workspace-chat-migration.md)

## Limitations and safety

- Never invent a target path or infer global synchronization approval.
- Platform-local state and configuration are not wiki source roots.
- Migration operations must preserve platform-specific evidence and privacy.

## Evidence

See the declared local-master source paths and linked Skill pages.
