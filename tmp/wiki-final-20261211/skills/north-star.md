---
type: skill
title: North Star
created: 2026-08-03
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/north-star/agents/openai.yaml"
  - "Skills/north-star/README.md"
  - "Skills/north-star/references/state-helper.md"
  - "Skills/north-star/scripts/north_star_state.py"
  - "Skills/north-star/scripts/test_north_star_provisional.py"
  - "Skills/north-star/SKILL.md"
---

**Summary:** Create and pursue a durable IN PROGRESS North Star under Archive Live until its Prompt Contract is verified, with Full or Batch Mode execution, automatic iteration transitions, stable star indicators, checkpoint timing, interruption recovery, and deliberate closure through finalize-north-star. Use when the user explicitly invokes north-star or asks to enter North Star mode.

## Purpose and use cases

Create and pursue a durable IN PROGRESS North Star under Archive Live until its Prompt Contract is verified, with Full or Batch Mode execution, automatic iteration transitions, stable star indicators, checkpoint timing, interruption recovery, and deliberate closure through finalize-north-star. Use when the user explicitly invokes north-star or asks to enter North Star mode.

This page represents the complete `Skills/north-star/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/north-star/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Establish The North Star** — a defined stage or concern in the skill procedure.
- **Run Mode** — a defined stage or concern in the skill procedure.
- **Dedicated Artifact Lifecycle** — a defined stage or concern in the skill procedure.
- **Create, Resume, Or Reopen** — a defined stage or concern in the skill procedure.
- **Mode Indicator** — a defined stage or concern in the skill procedure.
- **Pursuit Loop** — a defined stage or concern in the skill procedure.
- **Refine A Live Run** — a defined stage or concern in the skill procedure.
- **Progress Communication** — a defined stage or concern in the skill procedure.
- **Active Pursuit Time Reporting** — a defined stage or concern in the skill procedure.
- **Accountability** — a defined stage or concern in the skill procedure.
- **Checkpoint, Pause, Resume, Recover, And Status** — a defined stage or concern in the skill procedure.
- **Deliberate Finalization** — a defined stage or concern in the skill procedure.
- **Lifecycle** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
- **Checklist Tick Discipline** — newly added to this skill: the executing agent ticks every DoD and Verification Checklist box its own evidence supports and states the evidence; an unticked box means not done.
- **In-Pass And Deferred Real-World Verification** — new section: immediately verifiable evidence stays blocking under Checklist Tick Discipline; checks that genuinely require later live use, elapsed time, user adoption, or an external event go to a non-blocking `## Deferred Real-World Verification` checklist that states each item's future trigger and required evidence. In this skill the deferred checklist is helper-owned: create and refine accept `--deferred-verification`, and `--deferred-verify-complete <N>` ticks a deferred item only when its later evidence actually arrives. Hand-editing helper-owned state is forbidden.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — now requires [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) before the first model-attributed durable-artifact write of a stable session; reuses the gate's verified identity for later writes, asks the user once when runtime evidence cannot establish the model, fails closed when the gate is unavailable, and never rewrites historical provenance or change-log rows.
- **Validation** — a defined stage or concern in the skill procedure.

The state helper moved to schema 8: every run records
`deferred_real_world_verification` and its completion set, rendered as a
helper-owned `#### Deferred Real-World Verification` checklist under the
Prompt Contract. Legacy schema-6 or schema-7 artifacts migrate in place on
their next mutation without losing pursuits, corrections, terminal state,
or the default empty deferred state. `finalize-north-star` now verifies
every in-pass DoD item and preserves unticked deferred items as
non-blocking follow-up evidence instead of treating them as gates.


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

- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md)
- [finalize-north-star](../skills/finalize-north-star.md)
- [html-this](../skills/html-this.md)
- [pdf-this](../skills/pdf-this.md)
- [prompt-contracts](../skills/prompt-contracts.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/north-star/`](../../Skills/north-star/)
- Primary procedure: [SKILL.md](../../Skills/north-star/SKILL.md)
- Bundle files represented: 6
