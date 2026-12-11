---
type: skill
title: "Benchmark This"
created: 2026-11-28
updated: 2026-12-11
status: current
tags: [skill, workflows]
sources:
  - "Skills/benchmark-this"
---

## Agent Provenance

| Field                  | Value                       |
| ---------------------- | --------------------------- |
| Content owner          | Uzo                         |
| Original writing agent | Antigravity Agent           |
| Original writing LLM   | Gemini 4 Hydrogen           |
| Created                | 2026-11-28                  |
| Artifact role          | Skill page (benchmark-this) |

**Summary:** Compare active Buzz or OpenBot models and effort levels against Artificial Analysis, preserve dated native charts and Excel/PowerPoint/Markdown packages, and report subscription-aware seat recommendations.

## Purpose and workflow

- Local-master bundle: `Skills/benchmark-this/SKILL.md` (with `README.md` and `agents/openai.yaml`).
- See `Skills/benchmark-this/SKILL.md` for exact invocation phrases, inputs, safety boundaries, and validation commands.

## OpenBot mode

A separate OpenBot mode reads the OpenBot Agent Roster doc's `## Roster` table (Agent, Seat, Provider, MxEL) in place of Doc 3, uses the same subscription quota evidence, and sets `"platform": "openbot"` in the run manifest so the workbook seat sheet, deck name, and seat-verdict headings say OpenBot. Buzz Mode is unchanged.

## Agent Change Log

| Date and Time       | Agent             | Model             | Action  | Scope                    |
| ------------------- | ----------------- | ----------------- | ------- | ------------------------ |
| 2026-11-28-00:39:00 | Antigravity Agent | Gemini 4 Hydrogen | Created | Initial skill page       |
| 2026-12-11-04:52:00 | Hermes Agent      | deepseek-flash    | Updated | OpenBot mode + table cap |
