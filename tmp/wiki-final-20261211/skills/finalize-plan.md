---
type: skill
title: Finalize Plan
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/finalize-plan/agents/openai.yaml"
  - "Skills/finalize-plan/README.md"
  - "Skills/finalize-plan/SKILL.md"
---

**Summary:** Finalize existing active implementation plans by verifying completion evidence, resolving pending or debug-pending items with user confirmation, applying completed-plan presentation styling, updating lifecycle/status text, and renaming _active.md files to _finalized.md. Use when the user asks to finalize a plan, mark an implementation plan complete, close an active plan, rename an active plan to finalized, or says a plan is done/final/complete.

## Purpose and use cases

Finalize existing active implementation plans by verifying completion evidence, resolving pending or debug-pending items with user confirmation, applying completed-plan presentation styling, updating lifecycle/status text, and renaming _active.md files to _finalized.md. Use when the user asks to finalize a plan, mark an implementation plan complete, close an active plan, rename an active plan to finalized, or says a plan is done/final/complete.

This page represents the complete `Skills/finalize-plan/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/finalize-plan/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Required Review** — a defined stage or concern in the skill procedure.
- **Target Plan Selection** — a defined stage or concern in the skill procedure.
- **Completion Evidence Rules** — a defined stage or concern in the skill procedure.
- **Prompt Contract Review** — a defined stage or concern in the skill procedure.
- **Definition Of Done Review** — a defined stage or concern in the skill procedure.
- **Delegation Check** — a defined stage or concern in the skill procedure.
- **Handling Unfinished Work** — a defined stage or concern in the skill procedure.
- **Finalized Plan Presentation** — a defined stage or concern in the skill procedure.
- **Finalization Edits** — a defined stage or concern in the skill procedure.
- **File Rename And Move Rules** — a defined stage or concern in the skill procedure.
- **Required Prompt For Ambiguous Pending Work** — a defined stage or concern in the skill procedure.
- **Output Rules** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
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
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [pdf-this](../skills/pdf-this.md)
- [plan-this](../skills/plan-this.md)
- [prompt-contracts](../skills/prompt-contracts.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

As a finalizer it reads an unticked in-pass checkbox as not done and never supplies
the executor's ticks; unticked deferred real-world-verification items are preserved
and reported but never block closure (SKILL.md, Checklist Tick Discipline and
In-Pass And Deferred Real-World Verification).

## Bundle provenance

- Canonical bundle: [`Skills/finalize-plan/`](../../Skills/finalize-plan/)
- Primary procedure: [SKILL.md](../../Skills/finalize-plan/SKILL.md)
- Bundle files represented: 3
