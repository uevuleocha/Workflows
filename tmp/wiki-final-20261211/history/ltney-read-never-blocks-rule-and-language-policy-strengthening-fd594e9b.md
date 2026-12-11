---
type: history
title: "LTNEY Read-Never-Blocks Rule and Language Policy Strengthening"
created: 2026-08-05
updated: 2026-08-12
status: historical
tags: [summaries, mine-and-fold]
sources:
  - Archive/Historical/Summaries/Skills/48.) LTNEY Read-Never-Blocks Rule and Language Policy Strengthening.md
---

# LTNEY Read-Never-Blocks Rule and Language Policy Strengthening

**Date:** 2026-08-05
**Source:** `Archive/Historical/Summaries/Skills/48.) LTNEY Read-Never-Blocks Rule and Language Policy Strengthening.md`
**Treatment:** mine-and-fold + light history (mandatory default)

## Key Outcomes

- Edited `Skills/ltney/SKILL.md` carries an absolute read-never-blocks rule with explicit user-override caveat - **Met** (section renamed to "Reading And Inspection Are Never Blocked," rule reads "LTNEY
- Edited SKILL.md explicitly covers transitive reads from user-provided files (prompt files, plans, tasks) - **Met** (dedicated "Transitive reads" subsection with concrete prompt-file A/B/C example)
- Local master passes `quick_validate.py` with exit 0 - **Met** (exit 0 confirmed)
- All five global copies (Codex, Claude, Antigravity, Hermes, zCode) validate exit 0 and are byte-identical to local master - **Met** (all five SYNCED, re-verified after screenshot issue was raised)
- Strengthened `language_policy` text applied to Hermes settings in Workflows, Hub, and Ecosystem workspaces - **Met** (3 files edited, JSON-validated, markers confirmed)
- Strengthened text applied to zCode settings in the same three workspaces - **Met** (3 files edited, JSON-validated, markers confirmed)

## Next Actions (at time of record)

No pending work. If the user wants to push the Workflows repo changes, the standing rule applies: explicit user confirmation is required before any `git push`. The LTNEY skill edit is in the local master and all five global copies but has not been committed to git. The settings files and setup doc are edited but also uncommitted. A `stage-commit-push` invocation would be the natural next step if t

*This is a light history provenance page created via wiki-sync mine-and-fold treatment. The full record lives at the source path.*
