---
type: operation
title: Global Skill Synchronization
created: 2026-07-16
updated: 2026-07-16
status: current
tags: [operation, workflow]
sources:
  - "Skills/global-sync/SKILL.md"
  - "Skills/global-skills-creator/SKILL.md"
  - "Skills/global-skills-creator-auto/SKILL.md"
---

**Summary:** Copy verified local masters to the declared agent installations only after explicit synchronization approval.

## Purpose and prerequisites

Copy verified local masters to the declared agent installations only after explicit synchronization approval. Read the workspace contract and the owning Skill page before use.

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

- [global-sync](../skills/global-sync.md)
- [global-skills-creator](../skills/global-skills-creator.md)
- [global-skills-creator-auto](../skills/global-skills-creator-auto.md)

## Verification

Use the validation sections of the linked skills and retain concrete before/after
or artifact-state evidence.
