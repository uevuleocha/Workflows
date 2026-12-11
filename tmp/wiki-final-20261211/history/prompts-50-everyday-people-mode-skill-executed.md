---
type: history
title: "Prompt 50 - Everyday People Mode Skill Executed"
created: 2026-12-11
updated: 2026-12-11
status: historical
tags: [history, skills, mode]
sources:
  - "Archive/Historical/Prompts/Skills/50.) Everyday People Mode Skill_executed.md"
---

**Summary:** Executed prompt 50 records the approval, review, behavioural test, and five-platform sync that produced the `everyday-people` chat mode.

## Agent Provenance

| Field                  | Value               |
| ---------------------- | ------------------- |
| Content owner          | Uzo                 |
| Original writing agent | Hermes Agent        |
| Original writing LLM   | deepseek-flash      |
| Created                | 2026-12-11          |
| Artifact role          | Wiki history page   |

## Date and source

2026-12-06. [Authoritative source](<../../Archive/Historical/Prompts/Skills/50.) Everyday People Mode Skill_executed.md>).

## Decisions and outcomes

The prompt was rehomed from the Uzzy Ecosystem Skills prompts into Workflows as
prompt 50, with the original bytes preserved. Uzo corrected the first draft: the mode
must let agents carry out authorized work normally instead of treating the mode as a
read-only state, and the LTNEY reference was removed after the first test round. The
revised draft kept the explanation chain through `say-more`, the chat-only boundary,
and the durable house style, and added the requirement that the exact name of each
requested function, command, or setting appears beside its behaviour, including on a
follow-up.

## What worked and failed

Both review rounds and both test rounds are recorded in the source's Feedback
entries. The first behavioural test compared retry behaviour while leaving one
function name implicit, which is why the exact-name rule was added and re-tested. The
five-platform sync validated every target with parity checks and matching hashes.

## Folded knowledge

The shipped behaviour is summarised on [everyday-people](../skills/everyday-people.md),
which also carries the composition with
[say-more](../skills/say-more.md), [for-dummies](../skills/for-dummies.md), and
[analogy](../skills/analogy.md).
