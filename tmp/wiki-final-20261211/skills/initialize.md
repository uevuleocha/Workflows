---
type: skill
title: Initialize
created: 2026-07-16
updated: 2026-08-12
status: current
tags: [skill, local-master]
sources:
  - "Skills/initialize/agents/openai.yaml"
  - "Skills/initialize/README.md"
  - "Skills/initialize/SKILL.md"
---

**Summary:** Initialize a new chat session by reading the workspace blueprint and presenting the "Tell Me More Boss!" structured intake template. Use when the user explicitly invokes /initialize, use initialize, use the initialize skill, or a clear equivalent naming this skill.

## Purpose and use cases

Initialize a new chat session by reading the workspace blueprint and presenting the "Tell Me More Boss!" structured intake template. Use when the user explicitly invokes /initialize, use initialize, use the initialize skill, or a clear equivalent naming this skill.

This page represents the complete `Skills/initialize/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/initialize/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Blueprint Read** — a defined stage or concern in the skill procedure.
- **Template Output** — a defined stage or concern in the skill procedure.
- **Post-Intake Processing** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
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

- None declared in the bundle README.

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/initialize/`](../../Skills/initialize/)
- Primary procedure: [SKILL.md](../../Skills/initialize/SKILL.md)
- Bundle files represented: 3
