---
type: skill
title: Html This
created: 2026-08-03
updated: 2026-09-25
status: current
tags: [skill, local-master]
sources:
  - "Skills/html-this/agents/openai.yaml"
  - "Skills/html-this/README.md"
  - "Skills/html-this/references/durable-format-protocol.md"
  - "Skills/html-this/scripts/html_this.py"
  - "Skills/html-this/scripts/test_provenance.py"
  - "Skills/html-this/SKILL.md"
  - "Archive/Historical/Prompts/Skills/35.) Skill Helper Dependency Declaration And Preflight_executed.md"
---

**Summary:** Create, convert, read, inspect, verify, or recover polished self-contained HTML durable artifacts while preserving content ownership and lifecycle. Supports Markdown/plain text/CSV/JSON, page-faithful and accessible PDF-to-HTML conversion with exact binary source embedding, HTML-to-Markdown recovery, and sibling operation with pdf-this. Use when the user invokes /html-this, $html-this, use html-this, asks for an HTML version/copy, asks to convert a PDF to HTML, asks to inspect or verify HTML, asks to save a durable artifact as HTML, or asks to recover Markdown from an html-this file.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Not recorded         |
| Original writing LLM   | Not recorded         |
| Created                | Not recorded         |
| Artifact role          | Skill knowledge page |


## Purpose and use cases

Create, convert, read, inspect, verify, or recover polished self-contained HTML durable artifacts while preserving content ownership and lifecycle. Supports Markdown/plain text/CSV/JSON, page-faithful and accessible PDF-to-HTML conversion with exact binary source embedding, HTML-to-Markdown recovery, and sibling operation with pdf-this. Use when the user invokes /html-this, $html-this, use html-this, asks for an HTML version/copy, asks to convert a PDF to HTML, asks to inspect or verify HTML, asks to save a durable artifact as HTML, or asks to recover Markdown from an html-this file.

This page represents the complete `Skills/html-this/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/html-this/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Modes** — a defined stage or concern in the skill procedure.
- **HTML House Style** — a defined stage or concern in the skill procedure.
- **Deterministic Helper** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — now requires [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) before the first model-attributed durable-artifact write of a stable session; reuses the gate's verified identity for later writes, asks the user once when runtime evidence cannot establish the model, fails closed when the gate is unavailable, and never rewrites historical provenance or change-log rows.
- **HTML Verification** — a defined stage or concern in the skill procedure.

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
- [pdf-this](../skills/pdf-this.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Current source update

The runtime dependency section and helper now give an actionable pypdf preflight failure. ([local master](../../Skills/html-this/SKILL.md); [execution evidence](<../../Archive/Historical/Prompts/Skills/35.) Skill Helper Dependency Declaration And Preflight_executed.md>)).

## Bundle provenance

- Canonical bundle: [`Skills/html-this/`](../../Skills/html-this/)
- Primary procedure: [SKILL.md](../../Skills/html-this/SKILL.md)
- Bundle files represented: 6

## Agent Change Log

| Date and Time       | Agent       | Model     | Action  | Scope     |
| ------------------- | ----------- | --------- | ------- | --------- |
| 2026-09-25-20:41:11 | Codex Agent | GPT 6 Sol | Updated | html-this |
