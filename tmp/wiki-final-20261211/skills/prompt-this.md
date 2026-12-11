---
type: skill
title: Prompt This
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/prompt-this/agents/openai.yaml"
  - "Skills/prompt-this/README.md"
  - "Skills/prompt-this/references/prompt-template.md"
  - "Skills/prompt-this/SKILL.md"
---

**Summary:** Create or update a durable, structured prompt file with a pending lifecycle, saved under Archive\Live\Prompts\ in a broad Subject folder as "N.) Topic_pending.md" in Title Case, with fixed recognizable headings, a mandatory embedded Prompt Contract, a Verification Checklist, and Parent Plan / Parent Task / Delegation pointers. Also reopens an executed prompt from Historical back to Live, renaming its suffix from _executed back to _pending. Use when the user asks for /prompt-this, prompt-this, make a prompt, create a prompt, update the prompt, save this as a prompt, prompt file, reopen a prompt, or clear equivalents asking for a durable prompt artifact. This skill never finalizes a prompt; finalize-prompt owns that.

## Purpose and use cases

Create or update a durable, structured prompt file with a pending lifecycle, saved under Archive\Live\Prompts\ in a broad Subject folder as "N.) Topic_pending.md" in Title Case, with fixed recognizable headings, a mandatory embedded Prompt Contract, a Verification Checklist, and Parent Plan / Parent Task / Delegation pointers. Also reopens an executed prompt from Historical back to Live, renaming its suffix from _executed back to _pending. Use when the user asks for /prompt-this, prompt-this, make a prompt, create a prompt, update the prompt, save this as a prompt, prompt file, reopen a prompt, or clear equivalents asking for a durable prompt artifact. This skill never finalizes a prompt; finalize-prompt owns that.

This page represents the complete `Skills/prompt-this/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/prompt-this/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **UTF-8 Rule** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Prompt Contract Integration (Mandatory)** — a defined stage or concern in the skill procedure.
- **Directory Layout and Lifecycle** — a defined stage or concern in the skill procedure.
- **Subject and Topic Resolution** — a defined stage or concern in the skill procedure.
- **Required Structure** — a defined stage or concern in the skill procedure.
- **Create vs Update vs Reopen** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
- **Checklist Tick Discipline** — a defined stage or concern in the skill procedure.
- **In-Pass And Deferred Real-World Verification** — new section: immediately verifiable evidence stays blocking under Checklist Tick Discipline; checks that genuinely require later live use, elapsed time, user adoption, or an external event go to a non-blocking `## Deferred Real-World Verification` checklist that states each item's future trigger and required evidence. Prompts gain an optional `## Deferred Real-World Verification` heading only when a check genuinely requires later live use; those items never block finalization.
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

- [delegate-this](../skills/delegate-this.md)
- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md)
- [finalize-plan](../skills/finalize-plan.md)
- [finalize-prompt](../skills/finalize-prompt.md)
- [finalize-task](../skills/finalize-task.md)
- [html-this](../skills/html-this.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [pdf-this](../skills/pdf-this.md)
- [plan-this](../skills/plan-this.md)
- [prompt-contracts](../skills/prompt-contracts.md)
- [task-this](../skills/task-this.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/prompt-this/`](../../Skills/prompt-this/)
- Primary procedure: [SKILL.md](../../Skills/prompt-this/SKILL.md)
- Bundle files represented: 4
