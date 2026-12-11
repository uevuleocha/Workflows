---
type: skill
title: Analogy
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/analogy/agents/openai.yaml"
  - "Skills/analogy/README.md"
  - "Skills/analogy/SKILL.md"
---

**Summary:** Re-explain the user-referenced topic using one or more concise analogies. Use when the user invokes /analogy, $analogy, "use analogy", "use the analogy skill", "explain with an analogy", "explain with analogies", "re-explain that with an analogy", or clear equivalents asking for analogy-based explanation.

## Purpose and use cases

Re-explain the user-referenced topic using one or more concise analogies. Use when the user invokes /analogy, $analogy, "use analogy", "use the analogy skill", "explain with an analogy", "explain with analogies", "re-explain that with an analogy", or clear equivalents asking for analogy-based explanation.

This page represents the complete `Skills/analogy/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/analogy/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Required Composition With Say More** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Workflow** — a defined stage or concern in the skill procedure.
- **Style Rules** — a defined stage or concern in the skill procedure.
- **Output Shape** — a defined stage or concern in the skill procedure.

## Inputs and outputs

- Inputs are the user request, current workspace contract, and any sources named
  by the local-master procedure.
- Outputs follow the artifact, chat, code, or operational format defined by the
  skill; this wiki page does not override that format.

## Safety boundaries and approval gates

- The current workspace contract remains controlling.
- Approval, read-only, destructive-action, and direct-edit gates in the local
  master remain mandatory.
- Never treat this summary as a substitute for reading SKILL.md before use.

## Dependencies and related skills

- [brainstorm](../skills/brainstorm.md)
- [for-dummies](../skills/for-dummies.md)
- [say-more](../skills/say-more.md)
- [terminology-this](../skills/terminology-this.md) - prefers this skill to
  author the `Analogy` pass for each term (README.md, Related skills)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/analogy/`](../../Skills/analogy/)
- Primary procedure: [SKILL.md](../../Skills/analogy/SKILL.md)
- Bundle files represented: 3
