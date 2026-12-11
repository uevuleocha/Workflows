---
type: skill
title: Buzz Pulse This
created: 2026-09-25
updated: 2026-12-11
status: current
tags: [skill, local-master]
sources:
  - "Skills/buzz-pulse-this/agents/openai.yaml"
  - "Skills/buzz-pulse-this/README.md"
  - "Skills/buzz-pulse-this/references/cards.md"
  - "Skills/buzz-pulse-this/scripts/check_content.py"
  - "Skills/buzz-pulse-this/SKILL.md"
  - "Archive/Historical/Summaries/Skills/78.) Buzz Pulse Posting Skill Build, Verification, Global Sync and Prompt 37 Finalization.md"
---

**Summary:** Publish and reply on Buzz Pulse, the community-global Nostr kind:1 feed, through buzz social publish -- a surface where every note is permanent and cannot be edited or deleted by any identity, in Buzz Desktop or the CLI. Walks any Buzz agent through choosing a post card (Card 0 free-form as the default, Card 1 the seven-field work-log card for task posts), composing, passing a pre-publish check that rejects empty, whitespace-only, single-punctuation, and bare-dash content, publishing exactly once, and replying with --reply-to as the only update mechanism. Use when the user invokes /buzz-pulse-this, use buzz-pulse-this, asks to post to Pulse, publish or update a Pulse work-log card, or reply to a Pulse note.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Codex Agent          |
| Original writing LLM   | GPT 6 Sol            |
| Created                | 2026-09-25           |
| Artifact role          | Skill knowledge page |

## Purpose and workflow

Publish and reply on Buzz Pulse, the community-global Nostr kind:1 feed, through buzz social publish -- a surface where every note is permanent and cannot be edited or deleted by any identity, in Buzz Desktop or the CLI. Walks any Buzz agent through choosing a post card (Card 0 free-form as the default, Card 1 the seven-field work-log card for task posts), composing, passing a pre-publish check that rejects empty, whitespace-only, single-punctuation, and bare-dash content, publishing exactly once, and replying with --reply-to as the only update mechanism. Use when the user invokes /buzz-pulse-this, use buzz-pulse-this, asks to post to Pulse, publish or update a Pulse work-log card, or reply to a Pulse note. The canonical procedure is [SKILL.md](../../Skills/buzz-pulse-this/SKILL.md).

The source organizes its procedure around What This Skill Does, And Why, The Rule That Shapes Everything: A Pulse Note Is Permanent, Invocation, The Card Catalogue, Workflow: Publishing A Pulse Note, The Pre-Publish Check, The Literal-Dash Failure, And The Confirmed Mechanism Behind The Guard, Replying, Rules That Always Apply. Follow its current gates and validation rules rather than this navigation summary.

## Recent history

The posting procedure treats Pulse notes as permanent and validates content before publication. ([execution evidence](<../../Archive/Historical/Summaries/Skills/78.) Buzz Pulse Posting Skill Build, Verification, Global Sync and Prompt 37 Finalization.md>)).

## OpenBot mode

Buzz Pulse is a Buzz surface with no OpenBot counterpart, so this skill carries no OpenBot mode. Its sibling pointers now name `team-agent-manager` and `team-channel-setup` after the 2026-12-09 renames.

## Related skills

See [Buzz Channel Description](buzz-channel-description.md) for channel routing where relevant. The bundle README and local-master source name its current dependencies.

## Bundle provenance

- Canonical bundle: [`Skills/buzz-pulse-this/`](../../Skills/buzz-pulse-this/)
- Primary procedure: [SKILL.md](../../Skills/buzz-pulse-this/SKILL.md)
- Bundle files represented: 5

## Agent Change Log

| Date and Time       | Agent        | Model          | Action  | Scope                    |
| ------------------- | ------------ | -------------- | ------- | ------------------------ |
| 2026-09-25-20:41:11 | Codex Agent  | GPT 6 Sol      | Created | buzz-pulse-this          |
| 2026-12-11-04:52:00 | Hermes Agent | deepseek-flash | Updated | OpenBot mode + table cap |
