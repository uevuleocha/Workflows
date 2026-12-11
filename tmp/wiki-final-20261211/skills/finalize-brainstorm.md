---
type: skill
title: Finalize Brainstorm
created: 2026-08-03
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/finalize-brainstorm/agents/openai.yaml"
  - "Skills/finalize-brainstorm/README.md"
  - "Skills/finalize-brainstorm/SKILL.md"
---

**Summary:** Finalize an active Brainstorm only after evidence shows shared understanding, a user-approved North Star, complete capture, and explicit dispositions for contradictions and flags. Use when the user explicitly invokes /finalize-brainstorm, $finalize-brainstorm, use finalize-brainstorm, finalize this brainstorm, or a clear equivalent requesting Brainstorm lifecycle closure.

## Purpose and use cases

Finalize an active Brainstorm only after evidence shows shared understanding, a user-approved North Star, complete capture, and explicit dispositions for contradictions and flags. Use when the user explicitly invokes /finalize-brainstorm, $finalize-brainstorm, use finalize-brainstorm, finalize this brainstorm, or a clear equivalent requesting Brainstorm lifecycle closure.

This page represents the complete `Skills/finalize-brainstorm/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/finalize-brainstorm/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Required Pair** — a defined stage or concern in the skill procedure.
- **Resolve The Exact Chivita Artifact** — a defined stage or concern in the skill procedure.
- **Evidence Gates** — a defined stage or concern in the skill procedure.
- **Blocked Finalization** — a defined stage or concern in the skill procedure.
- **Finalization Transaction** — a defined stage or concern in the skill procedure.
- **Mode Closure** — a defined stage or concern in the skill procedure.
- **Later Breakthroughs** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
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

- [brainstorm](../skills/brainstorm.md)
- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) -
  required before the first model-attributed durable-artifact write in each stable
  session (README.md, Exact model dependency)
- [html-this](../skills/html-this.md)
- [pdf-this](../skills/pdf-this.md)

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

- Canonical bundle: [`Skills/finalize-brainstorm/`](../../Skills/finalize-brainstorm/)
- Primary procedure: [SKILL.md](../../Skills/finalize-brainstorm/SKILL.md)
- Bundle files represented: 3
