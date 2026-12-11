---
type: operation
title: Workspace Chat Migration
created: 2026-07-16
updated: 2026-07-16
status: current
tags: [operation, workflow]
sources:
  - "Skills/codex-workspace-chat-migration/SKILL.md"
  - "Skills/claude-workspace-chat-migration/SKILL.md"
  - "Skills/antigravity-workspace-chat-migration/SKILL.md"
  - "Skills/hermes-workspace-chat-migration/SKILL.md"
  - "Skills/zcode-workspace-chat-migration/SKILL.md"
---

**Summary:** Migrate supported desktop-agent conversations between workspaces with platform-specific state handling and verification.

## Purpose and prerequisites

Migrate supported desktop-agent conversations between workspaces with platform-specific state handling and verification. Read the workspace contract and the owning Skill page before use.

## Procedure

1. Resolve the current workspace and authoritative sources.
2. Select the specialist skill for the requested stage.
3. Respect approval, read-only, and lifecycle boundaries.
4. Perform the narrow authorized work.
5. Verify outputs against explicit completion and failure criteria.
6. Report evidence and the next lifecycle action.

## Safety boundaries

- Never infer permission for destructive, global, or unrelated changes.
- Preserve user changes and source-of-truth files.
- Keep local creation, global distribution, and lifecycle finalization distinct
  unless the owning skill explicitly combines them.

## Affected skills

- [codex-workspace-chat-migration](../skills/codex-workspace-chat-migration.md)
- [claude-workspace-chat-migration](../skills/claude-workspace-chat-migration.md)
- [antigravity-workspace-chat-migration](../skills/antigravity-workspace-chat-migration.md)
- [hermes-workspace-chat-migration](../skills/hermes-workspace-chat-migration.md)
- [zcode-workspace-chat-migration](../skills/zcode-workspace-chat-migration.md)

## Verification

Use the validation sections of the linked skills and retain concrete before/after
or artifact-state evidence.
