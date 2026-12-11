---
type: history
title: "Buzz Channel Description Skill (Prompt 25)"
created: 2026-08-20
updated: 2026-08-20
status: historical
tags: [history, prompts, buzz]
sources:
  - Archive/Historical/Prompts/Skills/25.) Buzz Channel Description Skill_executed.md
---

# Buzz Channel Description Skill (Prompt 25)

**Date:** 2026-08-17 (executed and finalized same day)
**Source:** `Archive/Historical/Prompts/Skills/25.) Buzz Channel Description Skill_executed.md`
**Treatment:** mine-and-fold + light history (mandatory default)

## Key decisions and outcomes

- Built [buzz-channel-description](../skills/buzz-channel-description.md):
  the channel description is the only routing mechanism between a Buzz channel
  and a workspace on disk, because agents start in a fixed cwd and sidebar
  sections are invisible to them.
- Verified mechanics encoded in the skill: 500-character cap with silent
  truncation, newlines collapsed to single spaces (deliberate anti-spoofing),
  injected every turn (brevity is a recurring token cost), channel names
  collide so the description must disambiguate.
- Design restraint: the description answers only "which workspace is this
  channel about" -- house rules and skill lists arrive by other paths and must
  not be restated at per-turn cost.
- Worked-example counts recomputed by machine (Work 316/500, Ideas 318/500);
  over-length path exercised (572-char draft tightened to 337/500).
- Built by zCode, verified by Codex and Claude, globally synchronized after a
  user-authorized sequencing override (sync only after verification PASS).

## What worked and what failed

- What worked: machine-verified character budgets caught zCode's first manual
  estimate (352 vs actual 316) before anything shipped.
- The newline collapse is anti-spoofing by design; working around it is a
  failure condition, not a gap.

## Related

- [Buzz Channel Description Build, Verification and Finalization](buzz-channel-description-build-verification-and-finalization.md)
- [Buzz Agent Setup Skill](buzz-agent-setup-skill.md)

*Light history provenance page; the full record lives at the source path.*
