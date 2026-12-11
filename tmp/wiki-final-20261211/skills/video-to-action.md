---
type: skill
title: Video To Action
created: 2026-07-16
updated: 2026-10-29
status: current
tags: [skill, local-master]
sources:
  - "Skills/video-to-action/scripts/migrate_legacy.py"
  - "Skills/video-to-action/scripts/test_subject_outputs.py"
  - "Skills/video-to-action/scripts/subject_outputs.py"
  - "Skills/video-to-action/scripts/test_agentic.py"
  - "Skills/video-to-action/agents/openai.yaml"
  - "Skills/video-to-action/PROMPTS.md"
  - "Skills/video-to-action/README.md"
  - "Skills/video-to-action/scripts/video_to_action.py"
  - "Skills/video-to-action/SKILL.md"
  - "Archive/Historical/Prompts/Skills/35.) Skill Helper Dependency Declaration And Preflight_executed.md"
---

**Summary:** Extract YouTube reports, captions, and prompts with static Interactions processing by default, opt-in agentic processing with static recovery, subject folders, and an explicit recovery probe.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Not recorded         |
| Original writing LLM   | Not recorded         |
| Created                | Not recorded         |
| Artifact role          | Skill knowledge page |


## Purpose and invocation

Run only on an explicit `/video-to-action` invocation. Obtain the user-authoritative URL, exact title, duration, and a broad Subject. Deep Summary is default-on (`--no-deep-summary` opts out); Technical requires an explicit coding/software request. The Python helper owns all generated output.

## Processing and recovery

The current local master uses `gemini-3.8-flash` with `gemini-3.6-flash` fallback. Its alias policy maps the deprecated 3.7 and 3.5 IDs to those served models. These are source-recorded implementation defaults, not an independent live provider availability check.

Static Interactions processing is the default. Explicit `--processing agentic` requires processing-call/result evidence and retries a failed phase through static processing. Procedure, Deep Summary, and optional Technical remain isolated phases. An explicit custom request is answered within the Procedure call; it does not create another analysis phase.

Transient capacity recovery allows three primary attempts and one fallback per phase. Polling retries query the same interaction, with bounded 2/5/10-second delays inside the 120-check budget. Authentication, invalid input, and generic quota errors stop immediately. Exhausted polling triggers best-effort cancellation rather than duplicate job submission.

## Probe and evidence limits

`--agentic-probe` makes one requested agentic call without retries or static fallback. It retains at most 20 results and reports WORKING, STILL BROKEN, or INCONCLUSIVE for quota-only failures. Three consecutive WORKING probes are required before considering a separately authorized default change. No probe is authorized by this wiki page.

The October evidence records a completed short static demo and quota-limited long-video attempts. It does not prove full long-video completion or that the agentic route has recovered. See [runtime evidence](../operations/video-processing-and-runtime-evidence.md).

## Inputs, outputs, and transcript recovery

One invocation writes `report.md`, `transcript.md`, and `prompts.md` under `Archive/Historical/Video-to-action/<Subject>/<timestamp - title>/`. Root and subject pointers record the latest finished invocation, including honest failed or partial outcomes. Locks live in workspace `tmp/`; a retained publication journal permits pointer repair without another extraction. Legacy migration requires separate authorization and preserves hashes.

Caption retrieval is independent of Gemini. The helper tries `youtube-transcript-api`, then optional `yt-dlp`; failure preserves successful analyses and provides manual transcript completion. The orchestrator must report caption failure plainly. Hard start/end clipping is rejected; prompt focus is not equivalent to clipping.

## Boundaries and dependencies

Free tier is the default; paid credentials require explicit authorization. Run from the workspace root for bounded environment discovery. Never echo credentials, infer optional custom requests, execute tutorial instructions, or silently rerun the extraction. Deterministic helper-created artifacts retain model-attempt provenance without agent-authorship tables; later material hand-edits remain subject to the exact-model gate.

- [Local procedure](../../Skills/video-to-action/SKILL.md)
- [README](../../Skills/video-to-action/README.md)
- [Exact model confirmation](exact-model-confirmation-gate.md)
- [Runtime evidence](../operations/video-processing-and-runtime-evidence.md)

## Validation

The bundle declares no-network self-tests, transport/processing regressions, subject and pointer tests, prompt parity, setup checks, table alignment, and folder validation. This wiki sync read those sources; it did not run video extraction or the source bundle's tests.

## Agent Change Log

| Date and Time       | Agent       | Model       | Action  | Scope                  |
| ------------------- | ----------- | ----------- | ------- | ---------------------- |
| 2026-09-25-20:41:11 | Codex Agent | GPT 6 Sol   | Updated | video-to-action        |
| 2026-10-29-19:36:08 | Codex Agent | GPT 6 Astra | Updated | Current video workflow |
