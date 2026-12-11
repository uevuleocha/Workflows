---
type: skill
title: "Ingest This"
created: 2026-11-28
updated: 2026-12-11
status: current
tags: [skill, workflows]
sources:
  - "Skills/ingest-this"
---

## Agent Provenance

| Field                  | Value                    |
| ---------------------- | ------------------------ |
| Content owner          | Uzo                      |
| Original writing agent | Antigravity Agent        |
| Original writing LLM   | Gemini 4 Hydrogen        |
| Created                | 2026-11-28               |
| Artifact role          | Skill page (ingest-this) |

**Summary:** Batch-read, digest, and synthesize long sources (Buzz threads or OpenBot channels, document folders, transcripts) into durable batch checkpoints, run stamps, and Run Reports.

## Purpose and workflow

- Local-master bundle: `Skills/ingest-this/SKILL.md` (with `README.md` and `agents/openai.yaml`).
- See `Skills/ingest-this/SKILL.md` for exact invocation phrases, inputs, safety boundaries, and validation commands.

## OpenBot mode

The OpenBot mode exports a channel with `openbot.channel_history`, posts progress in the current chat, and records `OpenBot channel` as a source type; the exact-model gate's own-record lookup replaces the Buzz runtime log.

## Agent Change Log

| Date and Time       | Agent             | Model             | Action  | Scope                    |
| ------------------- | ----------------- | ----------------- | ------- | ------------------------ |
| 2026-11-28-00:39:00 | Antigravity Agent | Gemini 4 Hydrogen | Created | Initial skill page       |
| 2026-12-11-04:52:00 | Hermes Agent      | deepseek-flash    | Updated | OpenBot mode + table cap |
