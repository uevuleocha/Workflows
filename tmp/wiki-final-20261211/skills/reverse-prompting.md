---
type: skill
title: Reverse Prompting
created: 2026-07-16
updated: 2026-08-12
status: current
tags: [skill, local-master]
sources:
  - "Skills/reverse-prompting/agents/openai.yaml"
  - "Skills/reverse-prompting/README.md"
  - "Skills/reverse-prompting/SKILL.md"
---

**Summary:** Force the agent to ask clarifying questions before starting work. The agent surfaces its own assumptions, the user disambiguates, and only then does it proceed. Use when the user explicitly invokes /reverse-prompting, use reverse-prompting, use the reverse-prompting skill, "ask me questions first", "what questions do you have", "clarify before starting", "surface assumptions", "don't start until you ask me", "ask before building", or clear equivalents naming this skill.

## Purpose and use cases

Force the agent to ask clarifying questions before starting work. The agent surfaces its own assumptions, the user disambiguates, and only then does it proceed. Use when the user explicitly invokes /reverse-prompting, use reverse-prompting, use the reverse-prompting skill, "ask me questions first", "what questions do you have", "clarify before starting", "surface assumptions", "don't start until you ask me", "ask before building", or clear equivalents naming this skill.

This page represents the complete `Skills/reverse-prompting/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/reverse-prompting/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Execution** — a defined stage or concern in the skill procedure.
- **{Task Name} — Decisions ({date})** — a defined stage or concern in the skill procedure.
- **Advanced: Accumulated Experience** — a defined stage or concern in the skill procedure.
- **When to use** — a defined stage or concern in the skill procedure.
- **When NOT to use** — a defined stage or concern in the skill procedure.
- **Configuration** — a defined stage or concern in the skill procedure.
- **Edge cases** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Validation** — a defined stage or concern in the skill procedure.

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

- [prompt-contracts](../skills/prompt-contracts.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/reverse-prompting/`](../../Skills/reverse-prompting/)
- Primary procedure: [SKILL.md](../../Skills/reverse-prompting/SKILL.md)
- Bundle files represented: 3
