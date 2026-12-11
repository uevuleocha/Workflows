---
type: skill
title: Say More
created: 2026-08-03
updated: 2026-08-12
status: current
tags: [skill, local-master]
sources:
  - "Skills/say-more/agents/openai.yaml"
  - "Skills/say-more/README.md"
  - "Skills/say-more/SKILL.md"
---

**Summary:** Explain the user-referenced topic more clearly, defaulting to a short and concise expansion while automatically combining the for-dummies and analogy approaches. Use when the user invokes /say-more, $say-more, "say more", "explain that more", "go into more detail", or clear equivalents asking for a better or fuller explanation. Use a moderately longer explanation when the user explicitly asks for one or invokes say-more again for the same context after a prior say-more response.

## Purpose and use cases

Explain the user-referenced topic more clearly, defaulting to a short and concise expansion while automatically combining the for-dummies and analogy approaches. Use when the user invokes /say-more, $say-more, "say more", "explain that more", "go into more detail", or clear equivalents asking for a better or fuller explanation. Use a moderately longer explanation when the user explicitly asks for one or invokes say-more again for the same context after a prior say-more response.

This page represents the complete `Skills/say-more/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/say-more/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Invocation** — a defined stage or concern in the skill procedure.
- **Resolve The Referent** — a defined stage or concern in the skill procedure.
- **Choose The Depth** — a defined stage or concern in the skill procedure.
- **Required Companion Composition** — a defined stage or concern in the skill procedure.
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
- [for-dummies](../skills/for-dummies.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/say-more/`](../../Skills/say-more/)
- Primary procedure: [SKILL.md](../../Skills/say-more/SKILL.md)
- Bundle files represented: 3
