---
type: skill
title: "Finalize Council"
created: 2026-11-28
updated: 2026-12-11
status: current
tags: [skill, workflows]
sources:
  - "Skills/finalize-council"
---

## Agent Provenance

| Field                  | Value                         |
| ---------------------- | ----------------------------- |
| Content owner          | Uzo                           |
| Original writing agent | Antigravity Agent             |
| Original writing LLM   | Gemini 4 Hydrogen             |
| Created                | 2026-11-28                    |
| Artifact role          | Skill page (finalize-council) |

**Summary:** Close one exact active Buzz or OpenBot Council Record after its outcome and flags are resolved, moving it from _convened in Live to _adjourned in Historical.

## Purpose and workflow

- Local-master bundle: `Skills/finalize-council/SKILL.md` (with `README.md` and `agents/openai.yaml`).
- See `Skills/finalize-council/SKILL.md` for exact invocation phrases, inputs, safety boundaries, and validation commands.

## OpenBot mode

The OpenBot mode closes a Buzz or OpenBot record through the same helper, gate, and closing rules. A unique active record is identified by its OpenBot channel and message rather than a Buzz thread.

## Agent Change Log

| Date and Time       | Agent             | Model             | Action  | Scope                    |
| ------------------- | ----------------- | ----------------- | ------- | ------------------------ |
| 2026-11-28-00:39:00 | Antigravity Agent | Gemini 4 Hydrogen | Created | Initial skill page       |
| 2026-12-11-04:52:00 | Hermes Agent      | deepseek-flash    | Updated | OpenBot mode + table cap |
