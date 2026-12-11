---
type: skill
title: Finalize Prompt
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/finalize-prompt/agents/openai.yaml"
  - "Skills/finalize-prompt/README.md"
  - "Skills/finalize-prompt/SKILL.md"
---

**Summary:** Finalize an existing pending prompt by verifying every Prompt Contract DEFINITION OF DONE item and every Verification Checklist item against evidence, confirming no FAILURE condition is active, applying executed presentation styling, and moving the file from its Subject folder under Archive\Live\Prompts\ to the matching Subject folder under Archive\Historical\Prompts\ while renaming its suffix from _pending to _executed and keeping its N.) prefix and Topic unchanged. Use when the user asks for /finalize-prompt, finalize prompt, mark prompt executed, close this prompt, this prompt is done, move the prompt to historical, or clear equivalents. This skill never creates, updates, or reopens a prompt; prompt-this owns that.

## Purpose and use cases

Finalize an existing pending prompt by verifying every Prompt Contract DEFINITION OF DONE item and every Verification Checklist item against evidence, confirming no FAILURE condition is active, applying executed presentation styling, and moving the file from its Subject folder under Archive\Live\Prompts\ to the matching Subject folder under Archive\Historical\Prompts\ while renaming its suffix from _pending to _executed and keeping its N.) prefix and Topic unchanged. Use when the user asks for /finalize-prompt, finalize prompt, mark prompt executed, close this prompt, this prompt is done, move the prompt to historical, or clear equivalents. This skill never creates, updates, or reopens a prompt; prompt-this owns that.

This page represents the complete `Skills/finalize-prompt/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/finalize-prompt/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **UTF-8 Rule** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Required Review** — a defined stage or concern in the skill procedure.
- **Target Prompt Selection** — a defined stage or concern in the skill procedure.
- **Completion Evidence Rules** — a defined stage or concern in the skill procedure.
- **Prompt Contract Review (Mandatory)** — a defined stage or concern in the skill procedure.
- **Verification Checklist Review (Mandatory)** — a defined stage or concern in the skill procedure.
- **Handling Unfinished Work** — a defined stage or concern in the skill procedure.
- **Executed Prompt Presentation** — a defined stage or concern in the skill procedure.
- **File Move Rules** — a defined stage or concern in the skill procedure.
- **No Manual Fallback** — a defined stage or concern in the skill procedure.
- **Required Prompt For Ambiguous Work** — a defined stage or concern in the skill procedure.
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

- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) -
  required before the first model-attributed durable-artifact write in each stable
  session (README.md, Exact model dependency)
- [html-this](../skills/html-this.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [pdf-this](../skills/pdf-this.md)
- [prompt-contracts](../skills/prompt-contracts.md)
- [prompt-this](../skills/prompt-this.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

As a finalizer it reads an unticked in-pass checkbox as not done and never supplies
the executor's ticks; an unsupported in-pass item needs an explicit user-approved
waiver with a recorded reason or finalization stops, while unticked deferred
real-world-verification items are preserved and reported but never block closure
(SKILL.md, Handling Unfinished Work and In-Pass And Deferred Real-World
Verification).

## Bundle provenance

- Canonical bundle: [`Skills/finalize-prompt/`](../../Skills/finalize-prompt/)
- Primary procedure: [SKILL.md](../../Skills/finalize-prompt/SKILL.md)
- Bundle files represented: 3
