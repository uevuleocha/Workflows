---
type: history
title: "GitHub Issue This Skill (Prompt 22)"
created: 2026-08-20
updated: 2026-08-20
status: historical
tags: [history, prompts, github]
sources:
  - Archive/Historical/Prompts/Skills/22.) GitHub Issue This Skill_executed.md
---

# GitHub Issue This Skill (Prompt 22)

**Date:** 2026-08-14 (executed and finalized same day)
**Source:** `Archive/Historical/Prompts/Skills/22.) GitHub Issue This Skill_executed.md`
**Treatment:** mine-and-fold + light history (mandatory default)

## Key decisions and outcomes

- Built the `github-issue-this` skill from two ad-hoc, non-reproducible issue
  filing runs, taking the second run as the reference implementation.
- Made evidence-currency verification mandatory before publishing: the
  reference draft was written against a superseded build, and a single retest
  converted a weak historical claim into a controlled same-build comparison.
- Nine ordered stages including duplicate search, in-chat draft review,
  explicit approval gate, redaction, `gh issue create --body-file`
  publication, and durable reporting through `report-this`.
- Registered in the exact-model-confirmation-gate carrier set and synchronized
  to all five platforms with validation and byte parity.

## What worked and what failed

- What worked: the mandatory retest-before-publish step; without it the user
  would have filed an unconfirmed bug under their own account.
- Later superseded by Prompt 27, which renamed the skill to
  [github-file-this](../skills/github-file-this.md) and widened scope.

## Related

- [GitHub File This Rename and GitHub Involvement Skill](github-file-this-rename-and-github-involvement-skill.md)
- [GitHub-Issue-This Global Sync and Prompt 22 Finalization](github-issue-this-global-sync-and-prompt-22-finalization.md)

*Light history provenance page; the full record lives at the source path.*
