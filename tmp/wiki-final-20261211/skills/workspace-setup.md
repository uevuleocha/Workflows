---
type: skill
title: Workspace Setup
created: 2026-08-03
updated: 2026-08-12
status: current
tags: [skill, local-master]
sources:
  - "Skills/workspace-setup/agents/openai.yaml"
  - "Skills/workspace-setup/README.md"
  - "Skills/workspace-setup/SKILL.md"
---

**Summary:** Set up a new workspace, restore an existing workspace to parity, or maintain universal workspace standards in the hub. Inspects against the universal standards checklist, uses set-the-stage to brief the user before any changes, and supports one-shot or phased execution. Use when the user invokes /workspace-setup, asks to set up a workspace, check workspace parity, align a workspace, or create/update universal workspace standards.

## Purpose and use cases

Set up a new workspace, restore an existing workspace to parity, or maintain universal workspace standards in the hub. Inspects against the universal standards checklist, uses set-the-stage to brief the user before any changes, and supports one-shot or phased execution. Use when the user invokes /workspace-setup, asks to set up a workspace, check workspace parity, align a workspace, or create/update universal workspace standards.

This page represents the complete `Skills/workspace-setup/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/workspace-setup/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **The Local Clone — Statefulness Anchor** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Hub vs Child Routing** — a defined stage or concern in the skill procedure.
- **Inspection** — a defined stage or concern in the skill procedure.
- **Classification** — a defined stage or concern in the skill procedure.
- **Durable Checklist State** — a defined stage or concern in the skill procedure.
- **The Briefing — Using set-the-stage** — a defined stage or concern in the skill procedure.
- **Execution Styles** — a defined stage or concern in the skill procedure.
- **Authority Order** — a defined stage or concern in the skill procedure.
- **Mandatory Verbatim Copying** — a defined stage or concern in the skill procedure.
- **Local Clone Synchronization** — a defined stage or concern in the skill procedure.
- **Conditional Rules** — a defined stage or concern in the skill procedure.
- **Platform Settings** — a defined stage or concern in the skill procedure.
- **Failure Conditions** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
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

- [global-skills-creator-auto](../skills/global-skills-creator-auto.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [set-the-stage](../skills/set-the-stage.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/workspace-setup/`](../../Skills/workspace-setup/)
- Primary procedure: [SKILL.md](../../Skills/workspace-setup/SKILL.md)
- Bundle files represented: 3
