---
type: skill
title: For Dummies
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/for-dummies/agents/openai.yaml"
  - "Skills/for-dummies/README.md"
  - "Skills/for-dummies/SKILL.md"
---

**Summary:** Re-explain the user-referenced topic in dead-simple, jargon-free terms, dumbed down as if for a beginner or young child. Use when the user invokes /for-dummies, $for-dummies, "for dummies", "dumb it down", "explain simply", "ELI5", "explain like I'm 5", "explain it to me like a child", or clear equivalents asking for a simplified explanation. Sibling of the analogy skill — analogy explains sideways by comparing to another thing, while for-dummies explains downward by simplifying the thing itself.

## Purpose and use cases

Re-explain the user-referenced topic in dead-simple, jargon-free terms, dumbed down as if for a beginner or young child. Use when the user invokes /for-dummies, $for-dummies, "for dummies", "dumb it down", "explain simply", "ELI5", "explain like I'm 5", "explain it to me like a child", or clear equivalents asking for a simplified explanation. Sibling of the analogy skill — analogy explains sideways by comparing to another thing, while for-dummies explains downward by simplifying the thing itself.

This page represents the complete `Skills/for-dummies/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/for-dummies/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Required Composition With Say More** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Levels** — a defined stage or concern in the skill procedure.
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

- [analogy](../skills/analogy.md)
- [brainstorm](../skills/brainstorm.md)
- [say-more](../skills/say-more.md)
- [terminology-this](../skills/terminology-this.md) - prefers this skill to
  author the `For dummies` pass for each term (README.md, Related skills)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/for-dummies/`](../../Skills/for-dummies/)
- Primary procedure: [SKILL.md](../../Skills/for-dummies/SKILL.md)
- Bundle files represented: 3
