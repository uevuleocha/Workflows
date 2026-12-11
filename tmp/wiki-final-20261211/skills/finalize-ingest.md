---
type: skill
title: "Finalize Ingest"
created: 2026-11-28
updated: 2026-12-11
status: current
tags: [skill, workflows]
sources:
  - "Skills/finalize-ingest"
---

## Agent Provenance

| Field                  | Value                        |
| ---------------------- | ---------------------------- |
| Content owner          | Uzo                          |
| Original writing agent | Antigravity Agent            |
| Original writing LLM   | Gemini 4 Hydrogen            |
| Created                | 2026-11-28                   |
| Artifact role          | Skill page (finalize-ingest) |

**Summary:** Finalize a completed dated ingest folder under Archive\Live\Ingest\ by verifying completion and moving it to Archive\Historical\Ingest\.

## Purpose and workflow

- Local-master bundle: `Skills/finalize-ingest/SKILL.md` (with `README.md` and `agents/openai.yaml`).
- See `Skills/finalize-ingest/SKILL.md` for exact invocation phrases, inputs, safety boundaries, and validation commands.

## OpenBot mode

Inside OpenBot there is no runtime log, so the exact-model gate's own-record lookup (`openbot.read_agent` with no agent ID) is the fallback evidence. The completion gate, stamp closure, and Live-to-Historical move are unchanged.

## Agent Change Log

| Date and Time       | Agent             | Model             | Action  | Scope                    |
| ------------------- | ----------------- | ----------------- | ------- | ------------------------ |
| 2026-11-28-00:39:00 | Antigravity Agent | Gemini 4 Hydrogen | Created | Initial skill page       |
| 2026-12-11-04:52:00 | Hermes Agent      | deepseek-flash    | Updated | OpenBot mode + table cap |
