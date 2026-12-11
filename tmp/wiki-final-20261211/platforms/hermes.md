---
type: platform
title: Hermes
created: 2026-07-16
updated: 2026-07-16
status: current
tags: [platform, agent]
sources:
  - "Skills/global-sync/SKILL.md"
  - "Skills/hermes-workspace-chat-migration/SKILL.md"
---

**Summary:** Hermes receives Personal skill copies and has its own workspace chat migration and state conventions.

## Role in this workspace

Hermes receives Personal skill copies and has its own workspace chat migration and state conventions.

## Installation and compatibility model

The Workflows copy is the local master. Global installation is a separate,
explicitly approved operation governed by [Global Skill Synchronization](../operations/global-skill-synchronization.md).

## Related skills

- [global-sync](../skills/global-sync.md)
- [hermes-workspace-chat-migration](../skills/hermes-workspace-chat-migration.md)

## Limitations and safety

- Never invent a target path or infer global synchronization approval.
- Platform-local state and configuration are not wiki source roots.
- Migration operations must preserve platform-specific evidence and privacy.

## Evidence

See the declared local-master source paths and linked Skill pages.
