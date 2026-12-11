---
type: skill
title: Doc This
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/doc-this/agents/openai.yaml"
  - "Skills/doc-this/README.md"
  - "Skills/doc-this/SKILL.md"
---

**Summary:** Create or update durable documentation in the nested Live Documentation tree using a user-selected or context-appropriate category, the workspace house style, and per-Subject numbering. Use when the user invokes /doc-this or asks to create durable documentation.

## Purpose and use cases

Create or update durable documentation in the nested Live Documentation tree using a user-selected or context-appropriate category, the workspace house style, and per-Subject numbering. Use when the user invokes /doc-this or asks to create durable documentation.

This page represents the complete `Skills/doc-this/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/doc-this/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Category And Subject** — a defined stage or concern in the skill procedure.
- **House Style** — a defined stage or concern in the skill procedure.
- **Permanent Path And Numbering** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Workflow** — a defined stage or concern in the skill procedure.
- **Legacy Migration Offer** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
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
- [html-this](../skills/html-this.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [pdf-this](../skills/pdf-this.md)
- [plan-this](../skills/plan-this.md)
- [prompt-this](../skills/prompt-this.md)
- [report-this](../skills/report-this.md)
- [task-this](../skills/task-this.md)
- [terminology-this](../skills/terminology-this.md) - calls this skill as the
  required owner for every Terminology document create or update (README.md,
  Related skills)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/doc-this/`](../../Skills/doc-this/)
- Primary procedure: [SKILL.md](../../Skills/doc-this/SKILL.md)
- Bundle files represented: 3
