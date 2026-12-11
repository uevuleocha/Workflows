---
type: skill
title: Manifest This
created: 2026-08-12
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/manifest-this/agents/openai.yaml"
  - "Skills/manifest-this/README.md"
  - "Skills/manifest-this/SKILL.md"
---

**Summary:** Create or update an official manifest - a durable, numbered list of things to be edited, updated, deleted, or otherwise dealt with - saved under Archive/Historical/Manifests/ in a Subject category folder with N.) Topic naming and no lifecycle (always historical, like summaries). HTML by default, Markdown-only or both on request; migration skills pass a Markdown default. Use when the user invokes /manifest-this, $manifest-this, use manifest-this, asks to make or update a manifest, asks for an official list of items to edit/update/delete/deal with, or a caller such as a workspace-chat-migration skill needs a manifest created or updated.

## Purpose and use cases

Create or update an official manifest - a durable, numbered list of things to be edited, updated, deleted, or otherwise dealt with - saved under Archive/Historical/Manifests/ in a Subject category folder with N.) Topic naming and no lifecycle (always historical, like summaries). HTML by default, Markdown-only or both on request; migration skills pass a Markdown default. Use when the user invokes /manifest-this, $manifest-this, use manifest-this, asks to make or update a manifest, asks for an official list of items to edit/update/delete/deal with, or a caller such as a workspace-chat-migration skill needs a manifest created or updated.

This page represents the complete `Skills/manifest-this/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/manifest-this/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **What A Manifest Contains** — a defined stage or concern in the skill procedure.
- **Format Selection** — a defined stage or concern in the skill procedure.
- **Save Location And Naming** — a defined stage or concern in the skill procedure.
- **Modes** — a defined stage or concern in the skill procedure.
- **Caller-Supplied Overrides** — a defined stage or concern in the skill procedure.
- **Embedded Machine Payload** — a defined stage or concern in the skill procedure.
- **Availability Guard (html-this)** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Verification** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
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
- [html-this](../skills/html-this.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [session-summary](../skills/session-summary.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/manifest-this/`](../../Skills/manifest-this/)
- Primary procedure: [SKILL.md](../../Skills/manifest-this/SKILL.md)
- Bundle files represented: 3
