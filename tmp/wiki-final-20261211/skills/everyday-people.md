---
type: skill
title: Everyday People
created: 2026-12-11
updated: 2026-12-11
status: current
tags: [skill, local-master, mode]
sources:
  - "Skills/everyday-people/agents/openai.yaml"
  - "Skills/everyday-people/README.md"
  - "Skills/everyday-people/SKILL.md"
  - "Archive/Historical/Prompts/Skills/50.) Everyday People Mode Skill_executed.md"
  - "Archive/Historical/Summaries/Skills/97.) Everyday People Mode Build, Retest, and Global Sync.md"
---

**Summary:** A persistent chat mode for plain, concise answers that keep every requested detail, leaning on `say-more` to explain technical terms with plain words and one short familiar analogy.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Hermes Agent         |
| Original writing LLM   | deepseek-flash       |
| Created                | 2026-12-11           |
| Artifact role          | Skill knowledge page |

## Purpose and workflow

Enter on `/everyday-people`, `$everyday-people`, `use everyday-people`, "everyday
people mode", or an equivalent request; the mode applies to the reply that activates
it. It persists across follow-ups, topic changes, and other skill invocations, and
exits on "exit everyday-people", "normal mode", "technical mode", or an equivalent
request. A request for more detail does not itself exit the mode.

The mode composes with the explanation family rather than replacing it:
[say-more](../skills/say-more.md) supplies the method through
[for-dummies](../skills/for-dummies.md) and
[analogy](../skills/analogy.md). It never blocks authorized work -- tool calls, file
edits, and commands proceed under the usual rules and are then explained plainly. The
zero-dropped-points guard requires the exact name of each requested function, command,
or setting beside its behaviour, including on a follow-up.

The canonical procedure is [SKILL.md](../../Skills/everyday-people/SKILL.md).

## Platform behavior

Chat style only, so it is platform-neutral; it was reviewed by an independent
reviewer and behaviourally tested in a live agent session before the five-platform
global sync recorded in
[the build summary](../../Archive/Historical/Summaries/Skills/97.)%20Everyday%20People%20Mode%20Build,%20Retest,%20and%20Global%20Sync.md).

## Related skills

[say-more](../skills/say-more.md), [for-dummies](../skills/for-dummies.md),
[analogy](../skills/analogy.md), and [ltney](../skills/ltney.md) as the
read-only counterpart mode.

## Bundle provenance

- Canonical bundle: [`Skills/everyday-people/`](../../Skills/everyday-people/)
- Primary procedure: [SKILL.md](../../Skills/everyday-people/SKILL.md)
- Bundle files represented: 3

## Agent Change Log

| Date and Time       | Agent        | Model          | Action  | Scope                          |
| ------------------- | ------------ | -------------- | ------- | ------------------------------ |
| 2026-12-11-04:52:00 | Hermes Agent | deepseek-flash | Created | Initial skill page (new skill) |
