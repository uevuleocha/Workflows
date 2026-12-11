---
type: history
title: "Buzz Agent Setup Skill (Prompt 26)"
created: 2026-08-20
updated: 2026-08-20
status: historical
tags: [history, prompts, buzz]
sources:
  - Archive/Historical/Prompts/Skills/26.) Buzz Agent Setup Skill_executed.md
---

# Buzz Agent Setup Skill (Prompt 26)

**Date:** 2026-08-17 created; executed 2026-08-17, finalized 2026-08-18
**Source:** `Archive/Historical/Prompts/Skills/26.) Buzz Agent Setup Skill_executed.md`
**Treatment:** mine-and-fold + light history (mandatory default)

## Key decisions and outcomes

- Built [buzz-agent-setup](../skills/buzz-agent-setup.md): a configuration
  generator, not an installer. `managed-agents.json` is written by the Buzz
  Desktop app; agents never write it, and there is no CLI or computer-use
  path. The skill produces values for the user to paste by hand.
- Captured the tribal-knowledge new-lab recipe: in-process runner,
  OpenAI-compatible provider, `OPENAI_COMPAT_BASE_URL` override under Advanced.
- Curation rule for `core` memory: it is injected every turn forever, so an
  admission test decides whether a line belongs (true every turn, carried
  nowhere else) instead of accumulating.
- In-process-runner agents cannot see their own model and guess confidently
  wrong; the skill states the model in the generated instructions.
- Output-only boundary: no Buzz writes, no secret echo; classified exempt from
  the exact-model-confirmation-gate caller block (creates no first-party
  durable artifacts). Verified PASS, then globally synchronized with a final
  formatting correction recorded in Feedback 7.

## What worked and what failed

- Failure mode designed against: `core` becoming a junk drawer -- the one
  configuration field with unbounded compounding cost.

## Related

- [Buzz Agent Setup Build, Verification, Sync and Finalization](buzz-agent-setup-build-verification-sync-finalization.md)
- [Buzz Channel Description Skill](buzz-channel-description-skill.md)

*Light history provenance page; the full record lives at the source path.*
