---
type: skill
title: Plan This
created: 2026-07-16
updated: 2026-12-11
status: current
tags: [skill, local-master]
sources:
  - "Skills/plan-this/agents/openai.yaml"
  - "Skills/plan-this/README.md"
  - "Skills/plan-this/SKILL.md"
---

**Summary:** Create or update active implementation plans with mandatory Markdown task and verification checklists at every depth, batched/phased outlines, verification steps, mandatory colored estimated-effort tables, and scope boundaries. Use when the user asks for an implementation plan, active plan update, phased checklist, batched outline, "make a plan", "update the plan", "update active plan", or similar planning work. This skill does not finalize plans.

## Purpose and use cases

Create or update active implementation plans with mandatory Markdown task and verification checklists at every depth, batched/phased outlines, verification steps, mandatory colored estimated-effort tables, and scope boundaries. Use when the user asks for an implementation plan, active plan update, phased checklist, batched outline, "make a plan", "update the plan", "update active plan", or similar planning work. This skill does not finalize plans.

This page represents the complete `Skills/plan-this/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/plan-this/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Prompt Contract Integration (Mandatory)** — a defined stage or concern in the skill procedure.
- **Mandatory Checklist Contract** — a defined stage or concern in the skill procedure.
- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Required Review** — a defined stage or concern in the skill procedure.
- **Create Vs Update Decision** — a defined stage or concern in the skill procedure.
- **Plan Lifecycle** — a defined stage or concern in the skill procedure.
- **Create Mode** — a defined stage or concern in the skill procedure.
- **Update Mode** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Plan Template** — a defined stage or concern in the skill procedure.
- **Agent Provenance** — a defined stage or concern in the skill procedure.
- **Context** — a defined stage or concern in the skill procedure.
- **Prompt Contract** — a defined stage or concern in the skill procedure.
- **Checklist Tick Discipline** — a defined stage or concern in the skill procedure.
- **In-Pass And Deferred Real-World Verification** — new section: immediately verifiable evidence stays blocking under Checklist Tick Discipline; checks that genuinely require later live use, elapsed time, user adoption, or an external event go to a non-blocking `## Deferred Real-World Verification` checklist that states each item's future trigger and required evidence. The plan template gained an optional `## Deferred Real-World Verification` section placed between Checklist Tick Discipline and Locked Decisions.
- **Locked Decisions** — a defined stage or concern in the skill procedure.
- **Critical Files** — a defined stage or concern in the skill procedure.
- **Proposed [Skill / Implementation / Workflow] Shape** — a defined stage or concern in the skill procedure.
- **Phased Implementation Plan** — a defined stage or concern in the skill procedure.
- **Verification Per Phase** — a defined stage or concern in the skill procedure.
- **Estimated Effort** — a defined stage or concern in the skill procedure.
- **Open Items Explicitly Out Of Scope** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
- **Agent Change Log** — a defined stage or concern in the skill procedure.
- **Plan Style Rules** — a defined stage or concern in the skill procedure.
- **No Finalization** — a defined stage or concern in the skill procedure.
- **Output Rules** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
- **Checklist Tick Discipline** — a defined stage or concern in the skill procedure.
- **No Invented Sync Constraints** — a defined stage or concern in the skill procedure.
- **Non-Blocking Wiki And Git Items** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — now requires [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) before the first model-attributed durable-artifact write of a stable session; reuses the gate's verified identity for later writes, asks the user once when runtime evidence cannot establish the model, fails closed when the gate is unavailable, and never rewrites historical provenance or change-log rows.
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

- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md)
- [finalize-plan](../skills/finalize-plan.md)
- [html-this](../skills/html-this.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [pdf-this](../skills/pdf-this.md)
- [prompt-contracts](../skills/prompt-contracts.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## OpenBot mode

Platform-neutral, except that a plan may belong to a delegated **Buzz Project or OpenBot Project**, in which case `delegate-this` fills the delegation-record path and `finalize-plan` reads it at closure.

## Bundle provenance

- Canonical bundle: [`Skills/plan-this/`](../../Skills/plan-this/)
- Primary procedure: [SKILL.md](../../Skills/plan-this/SKILL.md)
- Bundle files represented: 3
