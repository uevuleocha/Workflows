---
type: skill
title: Green Light
created: 2026-07-16
updated: 2026-08-12
status: current
tags: [skill, local-master]
sources:
  - "Skills/green-light/agents/openai.yaml"
  - "Skills/green-light/README.md"
  - "Skills/green-light/SKILL.md"
---

**Summary:** Proceed with a user-approved task after explicit greenlight, while preserving surgical code-block delivery, exact placement instructions, no-full-code defaults, Antigravity greenlight behavior, and all project-contract safety rules. Use when the user explicitly invokes /green-light, use green-light, greenlight, green light, or one of the configured approval phrases for a named task.

## Purpose and use cases

Proceed with a user-approved task after explicit greenlight, while preserving surgical code-block delivery, exact placement instructions, no-full-code defaults, Antigravity greenlight behavior, and all project-contract safety rules. Use when the user explicitly invokes /green-light, use green-light, greenlight, green light, or one of the configured approval phrases for a named task.

This page represents the complete `Skills/green-light/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/green-light/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Ambiguous Greenlight Handling** — a defined stage or concern in the skill procedure.
- **Greenlight Scope** — a defined stage or concern in the skill procedure.
- **Surgical Code Delivery** — a defined stage or concern in the skill procedure.
- **Method Block Rules** — a defined stage or concern in the skill procedure.
- **Antigravity Greenlight Rule** — a defined stage or concern in the skill procedure.
- **Output Modes** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Pass-Through** — a defined stage or concern in the skill procedure.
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

- [html-this](../skills/html-this.md)
- [ltney](../skills/ltney.md)
- [pdf-this](../skills/pdf-this.md)
- [plan-this](../skills/plan-this.md)
- [task-this](../skills/task-this.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/green-light/`](../../Skills/green-light/)
- Primary procedure: [SKILL.md](../../Skills/green-light/SKILL.md)
- Bundle files represented: 3
