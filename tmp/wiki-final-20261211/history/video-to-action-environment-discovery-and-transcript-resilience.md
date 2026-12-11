---
type: history
title: "Video To Action Environment Discovery And Transcript Resilience (Prompt 29)"
created: 2026-08-20
updated: 2026-08-20
status: historical
tags: [history, prompts, video-to-action]
sources:
  - Archive/Historical/Prompts/Skills/29.) Video To Action Environment Discovery And Transcript Resilience_executed.md
---

# Video To Action Environment Discovery And Transcript Resilience (Prompt 29)

**Date:** 2026-08-19 (executed and finalized same day)
**Source:** `Archive/Historical/Prompts/Skills/29.) Video To Action Environment Discovery And Transcript Resilience_executed.md`
**Treatment:** mine-and-fold + light history (mandatory default)

## Key decisions and outcomes

- Part 1 (real defect): `load_env_files()` searched `.env` only in the cwd and
  the skill folder, so running `--check-setup` from the skill directory
  reported `GEMINI_API_KEY is not set` even when the workspace-root `.env` was
  correct -- a correct setup reported as broken. Hardened so success and
  failure both name the paths searched, whether each exists, and which path
  supplied the credential, without displaying the value. Search order and
  run-from-workspace-root instruction documented in the skill.
- Part 2 (defensive): transcript retrieval stays on `youtube-transcript-api`
  as primary with `yt-dlp` as a bounded fallback; WebVTT headers, cue timings,
  inline tags, and rolling-window duplication are stripped; transcript
  failures are isolated from Gemini phases, recorded in `transcript.md`,
  stated in chat, and carry the exact `--complete-transcript` recovery command.
- Adopted verified Gemini 3.7/3.6 defaults; passed the video B acceptance run
  (complete 4,167-word transcript via automatic retrieval); globally
  synchronized.
- Post-finalization reconciliation (2026-08-19/20): two checklist items left
  unticked at finalization -- the video B acceptance test and the normal-run
  primary-retrieval check -- were later ticked at the user's direct
  instruction, with the run folder (`Status: Complete via automatic
  retrieval`) and Feedback 2/4 as evidence. The prompt's EXECUTED lifecycle
  was never reopened; only the exact checkboxes changed. This is the
  source-authoritative tick-off model the unresolved-verification view later
  formalized.

## What worked and what failed

- The prompt's own revision is the sharpest lesson: its first version falsely
  claimed the transcript path was broken and the credential unset, because the
  authoring agent ran the check from the wrong directory, concluded the setup
  was broken, never completed a real run, and inferred failure from unrelated
  out-of-band tooling. A run from the workspace root succeeded first attempt.
- Evidence rule: diagnose from a real run in the documented location before
  declaring an environment broken; error messages that name only the symptom
  (missing variable) rather than the cause (search paths) mislead agents.

## Related

- [Video-to-Action Prompt 29 Hardening and Codex Model Policy](video-to-action-prompt-29-hardening-and-codex-model-policy.md)

*Light history provenance page; the full record lives at the source path.*
