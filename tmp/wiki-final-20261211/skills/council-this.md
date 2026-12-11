---
type: skill
title: "Council This"
created: 2026-11-28
updated: 2026-12-11
status: current
tags: [skill, workflows]
sources:
  - "Skills/council-this"
  - "Archive/Historical/Council Records/Skills/1.) Debate Round Cap And Stopping Rule_adjourned.md"
  - "Archive/Historical/Council Records/Skills/2.) Default Poll Tally Method_adjourned.md"
  - "Archive/Historical/Council Records/Skills/3.) Default Poll Tally Method Stamped Rerun_adjourned.md"
  - "Archive/Live/Council Records/Skills/.1.) Debate Round Cap And Stopping Rule_convened.md.lock"
  - "Archive/Live/Council Records/Skills/.2.) Default Poll Tally Method_convened.md.lock"
  - "Archive/Live/Council Records/Skills/.3.) Default Poll Tally Method Stamped Rerun_convened.md.lock"
---

## Agent Provenance

| Field                  | Value                     |
| ---------------------- | ------------------------- |
| Content owner          | Uzo                       |
| Original writing agent | Antigravity Agent         |
| Original writing LLM   | Gemini 4 Hydrogen         |
| Created                | 2026-11-28                |
| Artifact role          | Skill page (council-this) |

**Summary:** Convene a council of real agents in Buzz or an OpenBot channel for a chaired Debate or blind Poll, saving a verbatim durable Council Record in the channel workspace.

## Purpose and workflow

- Local-master bundle: `Skills/council-this/SKILL.md` (with `README.md` and `agents/openai.yaml`).
- See `Skills/council-this/SKILL.md` for exact invocation phrases, inputs, safety boundaries, and validation commands.

## OpenBot mode

Inside an OpenBot channel the council runs in a separate OpenBot mode: channels are read with `openbot.list_channels`, seats come from the OpenBot Agent Roster doc, and the record, numbering, helper commands, and blind-vote rules are otherwise identical. Buzz Mode is unchanged.

## Agent Change Log

| Date and Time       | Agent             | Model             | Action  | Scope                    |
| ------------------- | ----------------- | ----------------- | ------- | ------------------------ |
| 2026-11-28-00:39:00 | Antigravity Agent | Gemini 4 Hydrogen | Created | Initial skill page       |
| 2026-12-11-04:52:00 | Hermes Agent      | deepseek-flash    | Updated | OpenBot mode + table cap |
