---
type: platform
title: Codex
created: 2026-07-16
updated: 2026-07-16
status: current
tags: [platform, agent]
sources:
  - "Skills/global-sync/SKILL.md"
  - "Skills/codex-workspace-chat-migration/SKILL.md"
---

**Summary:** Codex consumes local-master skills through its global skill installation and workspace-level AGENTS/CLAUDE contract chain.

## Role in this workspace

Codex consumes local-master skills through its global skill installation and workspace-level AGENTS/CLAUDE contract chain.

## Installation and compatibility model

The Workflows copy is the local master. Global installation is a separate,
explicitly approved operation governed by [Global Skill Synchronization](../operations/global-skill-synchronization.md).

## Related skills

- [global-sync](../skills/global-sync.md)
- [codex-workspace-chat-migration](../skills/codex-workspace-chat-migration.md)

## Limitations and safety

- Never invent a target path or infer global synchronization approval.
- Platform-local state and configuration are not wiki source roots.
- Migration operations must preserve platform-specific evidence and privacy.

## Evidence

See the declared local-master source paths and linked Skill pages.
