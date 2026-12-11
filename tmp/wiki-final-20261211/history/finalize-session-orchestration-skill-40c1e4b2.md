---
type: history
title: "Finalize-Session Orchestration Skill"
created: 2026-08-04
updated: 2026-08-12
status: historical
tags: [prompts, mine-and-fold]
sources:
  - Archive/Historical/Prompts/Skills/13.) Finalize-Session Orchestration Skill_executed.md
---

# Finalize-Session Orchestration Skill

**Date:** 2026-08-04
**Source:** `Archive/Historical/Prompts/Skills/13.) Finalize-Session Orchestration Skill_executed.md`
**Treatment:** mine-and-fold + light history (mandatory default)

## Key Outcomes

- Read the workspace `CLAUDE.md` and `.codex/settings.local.json` before implementation.
- Read the complete local-master packages for `session-name` and `session-summary`, including `SKILL.md`, `README.md`, `agents/openai.yaml`, and directly referenced integration resources needed for this
- Read the current skill-creation and validation workflow required by the workspace; create only the local master in the first implementation pass.
- Confirm `Skills/finalize-session/` does not already exist or determine whether the user intends an update rather than a new skill.
- Build `Skills/finalize-session/SKILL.md`, `README.md`, and `agents/openai.yaml` with the thin orchestration boundary, trigger phrases, required dependencies, compulsory chat identifier, optional summa
- Define input grammar clearly: one unlabeled number means chat-session identifier; a summary artifact number must be explicitly labeled or otherwise unambiguous; two ambiguous numbers trigger one clari

## Next Actions (at time of record)

None recorded.

*This is a light history provenance page created via wiki-sync mine-and-fold treatment. The full record lives at the source path.*
