---
type: skill
title: Team Agent Manager
created: 2026-09-25
updated: 2026-12-11
status: current
tags: [skill, local-master, openbot, buzz]
sources:
  - "Skills/team-agent-manager/agents/openai.yaml"
  - "Skills/team-agent-manager/README.md"
  - "Skills/team-agent-manager/scripts/check_buzz_roster.py"
  - "Skills/team-agent-manager/scripts/check_openbot_roster.py"
  - "Skills/team-agent-manager/scripts/roster_common.py"
  - "Skills/team-agent-manager/SKILL.md"
  - "Archive/Historical/Summaries/Skills/80.) Buzz Agent Manager Seven-Fact Upgrade And Prompt 39 Finalization.md"
  - "Archive/Historical/Plans/Skills/15.) OpenBot Skill Modes And Table Cap_finalized.md"
---

**Summary:** Create agents, check the roster for drift, record confirmed app changes, and reconcile roster documentation toward the side Uzo names as authoritative -- with one separate mode per platform (Buzz and OpenBot). Never writes to Buzz; reads OpenBot's database read-only.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Codex Agent          |
| Original writing LLM   | GPT 6 Sol            |
| Created                | 2026-09-25           |
| Artifact role          | Skill knowledge page |

## Rename

This skill was `buzz-agent-manager` until 2026-12-09, when Uzo renamed it (skills
plan 15., Phase B). The page was carried across unchanged in identity; the old
local-master and platform folders were deleted on Uzo's approval. The former
`buzz-agent-setup` invocation phrases also route here.

## Purpose and workflow

Two modes, one per platform, each independent:

- **Buzz Mode** checks seven Buzz agent facts across the panel, roster document, and
  routing digest, for Claude, Codex, buzz-agent, and Antigravity runtimes; reports
  bundled adapter model IDs as informational; checks package freshness on request;
  prepares new agents; records confirmed app changes; and reconciles drift toward a
  user-named authority. Buzz itself stays read-only. Script:
  `scripts/check_buzz_roster.py`.
- **OpenBot Mode** compares each OpenBot agent's provider, model, effort, access,
  folders, and backup models (read from OpenBot's database, read-only) with the
  OpenBot Agent Roster doc's Roster and Settings tables, lists any difference and asks
  Uzo which side is right, and creates or changes agents through OpenBot's own agent
  tools only on his word. Script: `scripts/check_openbot_roster.py`.

Both scripts share `scripts/roster_common.py` for safe printing and roster-doc
parsing. The canonical procedure is
[SKILL.md](../../Skills/team-agent-manager/SKILL.md).

`managed-agents.json` and the OpenBot database are credential-adjacent stores, so
[tread-lightly](../skills/tread-lightly.md) runs on every run and the helpers emit
only approved fields and presence flags. The exact model is confirmed through
[exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) before a
durable write.

## Recent history

The skill replaced the former setup skill, then grew from seven Buzz facts to two
platform modes. ([execution evidence](<../../Archive/Historical/Summaries/Skills/80.) Buzz Agent Manager Seven-Fact Upgrade And Prompt 39 Finalization.md>),
[OpenBot rollout](../history/openbot-skill-modes-team-renames-and-160-table-cap.md)).

## Related skills

[Team Channel Setup](team-channel-setup.md) writes the channel routing text;
[markdown-table-aligner](../skills/markdown-table-aligner.md) checks edited tables.

## Bundle provenance

- Canonical bundle: [`Skills/team-agent-manager/`](../../Skills/team-agent-manager/)
- Primary procedure: [SKILL.md](../../Skills/team-agent-manager/SKILL.md)
- Bundle files represented: 9

## Agent Change Log

| Date and Time       | Agent        | Model          | Action  | Scope                            |
| ------------------- | ------------ | -------------- | ------- | -------------------------------- |
| 2026-09-25-20:41:11 | Codex Agent  | GPT 6 Sol      | Created | buzz-agent-manager               |
| 2026-12-11-04:52:00 | Hermes Agent | deepseek-flash | Updated | Renamed page; added OpenBot mode |
