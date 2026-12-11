---
type: skill
title: Debug
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/debug/agents/openai.yaml"
  - "Skills/debug/README.md"
  - "Skills/debug/SKILL.md"
---

**Summary:** Enter command-triggered Debug mode to help the user pinpoint and squash issues or bugs (#UzzysBugsBeGone) with structured intake, bug-list confirmation, evidence-first investigation, ask-before-edit safety, product-code surgical blocks, and focused verification. Use only when the user explicitly invokes /debug, use debug, use the debug skill, or a clear equivalent naming this skill.

## Purpose and use cases

Enter command-triggered Debug mode to help the user pinpoint and squash issues or bugs (#UzzysBugsBeGone) with structured intake, bug-list confirmation, evidence-first investigation, ask-before-edit safety, product-code surgical blocks, and focused verification. Use only when the user explicitly invokes /debug, use debug, use the debug skill, or a clear equivalent naming this skill.

This page represents the complete `Skills/debug/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/debug/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Debug Mode Contract** — a defined stage or concern in the skill procedure.
- **Debug Intake** — a defined stage or concern in the skill procedure.
- **Required Review** — a defined stage or concern in the skill procedure.
- **Debug Workflow** — a defined stage or concern in the skill procedure.
- **Edit Permission Rules** — a defined stage or concern in the skill procedure.
- **Diagnostic Printout Guardrail** — a defined stage or concern in the skill procedure.
- **Root-Cause Discipline** — a defined stage or concern in the skill procedure.
- **Output Modes** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — before the first first-party durable-artifact write
  in a stable session the skill now invokes `exact-model-confirmation-gate`, reuses
  the verified identity for the rest of that stable session, and fails closed if
  the gate is unavailable rather than guessing a model identity.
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

- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) -
  required before the first model-attributed durable-artifact write in each stable
  session (README.md, Exact model dependency)
- [green-light](../skills/green-light.md)
- [inspect](../skills/inspect.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/debug/`](../../Skills/debug/)
- Primary procedure: [SKILL.md](../../Skills/debug/SKILL.md)
- Bundle files represented: 3
