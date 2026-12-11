---
type: skill
title: Pdf This
created: 2026-08-03
updated: 2026-09-25
status: current
tags: [skill, local-master]
sources:
  - "Skills/pdf-this/agents/openai.yaml"
  - "Skills/pdf-this/README.md"
  - "Skills/pdf-this/references/durable-format-protocol.md"
  - "Skills/pdf-this/scripts/pdf_this.py"
  - "Skills/pdf-this/scripts/test_provenance.py"
  - "Skills/pdf-this/SKILL.md"
  - "Archive/Historical/Prompts/Skills/35.) Skill Helper Dependency Declaration And Preflight_executed.md"
---

**Summary:** Create, convert, read, inspect, render, verify, fill, flatten, or recover professional PDF artifacts while preserving durable-artifact ownership and lifecycle. Supports Markdown/plain text/CSV/JSON, faithful browser-rendered HTML and report exports, PDF-to-Markdown recovery, layout review, and validated AcroForms. Use when the user invokes /pdf-this, $pdf-this, use pdf-this, asks for a PDF version/copy, asks to inspect or verify a PDF, asks to fill or flatten a PDF form, asks to convert HTML or a report to PDF, or asks to recover Markdown from a pdf-this file.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Not recorded         |
| Original writing LLM   | Not recorded         |
| Created                | Not recorded         |
| Artifact role          | Skill knowledge page |


## Purpose and use cases

Create, convert, read, inspect, render, verify, fill, flatten, or recover professional PDF artifacts while preserving durable-artifact ownership and lifecycle. Supports Markdown/plain text/CSV/JSON, faithful browser-rendered HTML and report exports, PDF-to-Markdown recovery, layout review, and validated AcroForms. Use when the user invokes /pdf-this, $pdf-this, use pdf-this, asks for a PDF version/copy, asks to inspect or verify a PDF, asks to fill or flatten a PDF form, asks to convert HTML or a report to PDF, or asks to recover Markdown from a pdf-this file.

This page represents the complete `Skills/pdf-this/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/pdf-this/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Modes** — a defined stage or concern in the skill procedure.
- **Renderer Selection** — a defined stage or concern in the skill procedure.
- **Deterministic Helper** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — now requires [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) before the first model-attributed durable-artifact write of a stable session; reuses the gate's verified identity for later writes, asks the user once when runtime evidence cannot establish the model, fails closed when the gate is unavailable, and never rewrites historical provenance or change-log rows.
- **PDF Verification** — a defined stage or concern in the skill procedure.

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

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Current source update

The PDF helper now fails early with a named module and install command when pypdf is absent. ([local master](../../Skills/pdf-this/SKILL.md); [execution evidence](<../../Archive/Historical/Prompts/Skills/35.) Skill Helper Dependency Declaration And Preflight_executed.md>)).

## Bundle provenance

- Canonical bundle: [`Skills/pdf-this/`](../../Skills/pdf-this/)
- Primary procedure: [SKILL.md](../../Skills/pdf-this/SKILL.md)
- Bundle files represented: 6

## Agent Change Log

| Date and Time       | Agent       | Model     | Action  | Scope    |
| ------------------- | ----------- | --------- | ------- | -------- |
| 2026-09-25-20:41:11 | Codex Agent | GPT 6 Sol | Updated | pdf-this |
