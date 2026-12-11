---
type: operation
title: Review, Debug, and Diff
created: 2026-07-16
updated: 2026-07-16
status: current
tags: [operation, workflow]
sources:
  - "Skills/inspect/SKILL.md"
  - "Skills/debug/SKILL.md"
  - "Skills/git-diff/SKILL.md"
---

**Summary:** Use inspection for bounded audits, debug mode for evidence-first diagnosis, and Git diff review for change visibility.

## Purpose and prerequisites

Use inspection for bounded audits, debug mode for evidence-first diagnosis, and Git diff review for change visibility. Read the workspace contract and the owning Skill page before use.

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

- [inspect](../skills/inspect.md)
- [debug](../skills/debug.md)
- [git-diff](../skills/git-diff.md)

## Verification

Use the validation sections of the linked skills and retain concrete before/after
or artifact-state evidence.
