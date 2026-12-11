---
type: skill
title: "Watch This"
created: 2026-11-28
updated: 2026-12-11
status: current
tags: [skill, workflows]
sources:
  - "Skills/watch-this"
---

## Agent Provenance

| Field                  | Value                   |
| ---------------------- | ----------------------- |
| Content owner          | Uzo                     |
| Original writing agent | Antigravity Agent       |
| Original writing LLM   | Gemini 4 Hydrogen       |
| Created                | 2026-11-28              |
| Artifact role          | Skill page (watch-this) |

**Summary:** Watch a public YouTube video through selected full-size frames and captions with a user check-in, batch coverage, cited deep report, and measured usage.

## Purpose and workflow

- Local-master bundle: `Skills/watch-this/SKILL.md` (with `README.md` and `agents/openai.yaml`).
- See `Skills/watch-this/SKILL.md` for exact invocation phrases, inputs, safety boundaries, and validation commands.

## OpenBot mode

Platform-neutral. Its report validator now enforces the raised table cap: tables up to 175 display columns pass, and above 175 is rejected.

## Agent Change Log

| Date and Time       | Agent             | Model             | Action  | Scope                    |
| ------------------- | ----------------- | ----------------- | ------- | ------------------------ |
| 2026-11-28-00:39:00 | Antigravity Agent | Gemini 4 Hydrogen | Created | Initial skill page       |
| 2026-12-11-04:52:00 | Hermes Agent      | deepseek-flash    | Updated | OpenBot mode + table cap |
