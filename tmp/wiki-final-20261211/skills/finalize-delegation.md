---
type: skill
title: Finalize Delegation
created: 2026-07-16
updated: 2026-12-11
status: current
tags: [skill, local-master]
sources:
  - "Skills/finalize-delegation/agents/openai.yaml"
  - "Skills/finalize-delegation/README.md"
  - "Skills/finalize-delegation/SKILL.md"
---

**Summary:** Finalize an existing dispatched delegation record by verifying every assignment returned and was integrated, inspecting every named parent plan and/or task and confirming each is closed or carries its own explicit override, applying completed presentation styling, renaming _dispatched.md to _completed.md, moving the record from Archive\Live\Delegations to Archive\Historical\Delegations, and updating every named parent's Delegation pointer. Use when the user asks for /finalize-delegation, finalize delegation, close this delegation, mark delegation complete, this delegation is done, move the delegation to historical, or clear equivalents.

## Purpose and use cases

Finalize an existing dispatched delegation record by verifying every assignment returned and was integrated, inspecting every named parent plan and/or task and confirming each is closed or carries its own explicit override, applying completed presentation styling, renaming _dispatched.md to _completed.md, moving the record from Archive\Live\Delegations to Archive\Historical\Delegations, and updating every named parent's Delegation pointer. Use when the user asks for /finalize-delegation, finalize delegation, close this delegation, mark delegation complete, this delegation is done, move the delegation to historical, or clear equivalents.

This page represents the complete `Skills/finalize-delegation/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/finalize-delegation/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **UTF-8 Rule** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Required Review** — a defined stage or concern in the skill procedure.
- **Target Delegation Selection** — a defined stage or concern in the skill procedure.
- **Parent Artifact Gate** — a defined stage or concern in the skill procedure.
- **Completion Evidence Rules** — a defined stage or concern in the skill procedure.
- **Conflict Check** — a defined stage or concern in the skill procedure.
- **Finalized Delegation Presentation** — a defined stage or concern in the skill procedure.
- **Return-Report Freeze** — a defined stage or concern in the skill procedure.
- **File Rename And Move Rules** — a defined stage or concern in the skill procedure.
- **Parent Pointer Update** — a defined stage or concern in the skill procedure.
- **Required Prompt For Ambiguous Returns** — a defined stage or concern in the skill procedure.
- **Output Rules** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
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

- [delegate-this](../skills/delegate-this.md)
- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) -
  required before the first model-attributed durable-artifact write in each stable
  session (README.md, Exact model dependency)
- [finalize-plan](../skills/finalize-plan.md)
- [finalize-task](../skills/finalize-task.md)
- [html-this](../skills/html-this.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [pdf-this](../skills/pdf-this.md)
- [plan-this](../skills/plan-this.md)
- [task-this](../skills/task-this.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

As a finalizer it reads an unticked in-pass checkbox as not done and never supplies
the executor's ticks; unticked deferred real-world-verification items are preserved
and reported but never block closure (SKILL.md, Checklist Tick Discipline and
In-Pass And Deferred Real-World Verification).

## OpenBot mode

An **OpenBot Project** record closes under exactly the same gate, evidence, rename, move, and pointer rules as a Buzz Project record; a channel result, an assigned task's result, or a DM reply recorded in the Child Index counts as return evidence.

## Bundle provenance

- Canonical bundle: [`Skills/finalize-delegation/`](../../Skills/finalize-delegation/)
- Primary procedure: [SKILL.md](../../Skills/finalize-delegation/SKILL.md)
- Bundle files represented: 3
