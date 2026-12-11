---
type: skill
title: Finalize North Star
created: 2026-08-03
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/finalize-north-star/agents/openai.yaml"
  - "Skills/finalize-north-star/README.md"
  - "Skills/finalize-north-star/SKILL.md"
---

**Summary:** Finalize an in-progress North Star after verifying its full Prompt Contract from evidence, change its lifecycle to FINALIZED, preserve its number and subject, and move it from Archive Live to Archive Historical while reporting the selected-star finalized-turn footer. Use when the user invokes finalize-north-star or asks to close, complete, or finalize a North Star.

## Purpose and use cases

Finalize an in-progress North Star after verifying its full Prompt Contract from evidence, change its lifecycle to FINALIZED, preserve its number and subject, and move it from Archive Live to Archive Historical while reporting the selected-star finalized-turn footer. Use when the user invokes finalize-north-star or asks to close, complete, or finalize a North Star.

This page represents the complete `Skills/finalize-north-star/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/finalize-north-star/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Required Dependency** — a defined stage or concern in the skill procedure.
- **Required Review** — a defined stage or concern in the skill procedure.
- **Pursuit Ownership And Scoping** — a defined stage or concern in the skill procedure.
- **Target Selection** — a defined stage or concern in the skill procedure.
- **Completion Gates** — a defined stage or concern in the skill procedure.
- **Finalization** — a defined stage or concern in the skill procedure.
- **Mandatory Completion Receipt** — a defined stage or concern in the skill procedure.
- **No Manual Fallback** — a defined stage or concern in the skill procedure.
- **Output** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
- **Checklist Tick Discipline** — a defined stage or concern in the skill procedure.
- **No Invented Sync Constraints** — a defined stage or concern in the skill procedure.
- **Non-Blocking Wiki And Git Items** — a defined stage or concern in the skill procedure.
- **In-Pass And Deferred Real-World Verification** — classifies every verification
  item before finalizing: in-pass evidence stays blocking, while genuine later-use
  items live in a separate non-blocking `## Deferred Real-World Verification`
  checklist with a stated future trigger and required evidence.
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
- [html-this](../skills/html-this.md)
- [north-star](../skills/north-star.md)
- [pdf-this](../skills/pdf-this.md)
- [prompt-contracts](../skills/prompt-contracts.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

As a finalizer it refuses closure while an in-pass DEFINITION OF DONE item is
unchecked, a Failure condition is active, or Constraints, Format, or Failure review
is unverified; an unticked deferred real-world-verification item is not a refusal
condition (SKILL.md, Completion Gates and In-Pass And Deferred Real-World
Verification).

## Bundle provenance

- Canonical bundle: [`Skills/finalize-north-star/`](../../Skills/finalize-north-star/)
- Primary procedure: [SKILL.md](../../Skills/finalize-north-star/SKILL.md)
- Bundle files represented: 3
