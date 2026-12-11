---
type: skill
title: Inspect
created: 2026-07-16
updated: 2026-08-12
status: current
tags: [skill, local-master]
sources:
  - "Skills/inspect/agents/openai.yaml"
  - "Skills/inspect/README.md"
  - "Skills/inspect/SKILL.md"
---

**Summary:** Read, understand, verify, or audit whatever the user points at — default neutral Inspect requests to context intake and familiarization, verify recently applied code when requested, audit artifacts when evaluation is requested, or perform a bounded runtime-evidence review called by ecosystem-calgo-greenlight. Use when the user explicitly invokes /inspect, use inspect, use the inspect skill, asks to read or familiarize with a target, asks to verify recent code, asks to audit/check an artifact, or when an explicitly invoked parent workflow requires Inspect as its evidence-review subroutine.

## Purpose and use cases

Read, understand, verify, or audit whatever the user points at — default neutral Inspect requests to context intake and familiarization, verify recently applied code when requested, audit artifacts when evaluation is requested, or perform a bounded runtime-evidence review called by ecosystem-calgo-greenlight. Use when the user explicitly invokes /inspect, use inspect, use the inspect skill, asks to read or familiarize with a target, asks to verify recent code, asks to audit/check an artifact, or when an explicitly invoked parent workflow requires Inspect as its evidence-review subroutine.

This page represents the complete `Skills/inspect/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/inspect/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Mode Selection** — a defined stage or concern in the skill procedure.
- **Mode A — Code-Batch Verification (any language)** — a defined stage or concern in the skill procedure.
- **Mode B — General Inspection / Audit** — a defined stage or concern in the skill procedure.
- **Mode C — Context Intake / Familiarization** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Output Format** — a defined stage or concern in the skill procedure.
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

- [debug](../skills/debug.md)
- [ecosystem-calgo-greenlight](../skills/ecosystem-calgo-greenlight.md)
- [green-light](../skills/green-light.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/inspect/`](../../Skills/inspect/)
- Primary procedure: [SKILL.md](../../Skills/inspect/SKILL.md)
- Bundle files represented: 3
