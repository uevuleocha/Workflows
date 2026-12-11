---
type: skill
title: Markdown Table Aligner
created: 2026-08-12
updated: 2026-12-11
status: current
tags: [skill, local-master]
sources:
  - "Skills/markdown-table-aligner/agents/openai.yaml"
  - "Skills/markdown-table-aligner/README.md"
  - "Skills/markdown-table-aligner/scripts/__pycache__/align_markdown_tables.cpython-311.pyc"
  - "Skills/markdown-table-aligner/scripts/align_markdown_tables.py"
  - "Skills/markdown-table-aligner/scripts/test_align_markdown_tables.py"
  - "Skills/markdown-table-aligner/SKILL.md"
  - "Archive/Historical/Prompts/Skills/35.) Skill Helper Dependency Declaration And Preflight_executed.md"
---

**Summary:** Deterministically check or align Markdown pipe tables using Unicode display width while preserving cell content and bytes outside proven tables. Use when a skill or user asks to align, normalize, validate, or repair Markdown tables, especially before a Markdown durable artifact is saved or serialized to HTML/PDF.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Not recorded         |
| Original writing LLM   | Not recorded         |
| Created                | Not recorded         |
| Artifact role          | Skill knowledge page |


## Purpose and use cases

Deterministically check or align Markdown pipe tables using Unicode display width while preserving cell content and bytes outside proven tables. Use when a skill or user asks to align, normalize, validate, or repair Markdown tables, especially before a Markdown durable artifact is saved or serialized to HTML/PDF.

This page represents the complete `Skills/markdown-table-aligner/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/markdown-table-aligner/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Invocation** — a defined stage or concern in the skill procedure.
- **Required Input** — a defined stage or concern in the skill procedure.
- **Commands** — a defined stage or concern in the skill procedure.
- **Safe Workflow** — a defined stage or concern in the skill procedure.
- **Parser And Preservation Contract** — a defined stage or concern in the skill procedure.
- **Content Ownership Boundary** — a defined stage or concern in the skill procedure.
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

- [global-sync](../skills/global-sync.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## OpenBot mode

Platform-neutral: it is a local Python helper with no Buzz or OpenBot surface.

## Current source update

The skill declares the required wcwidth Unicode dataset and the helper gives actionable installation guidance. ([local master](../../Skills/markdown-table-aligner/SKILL.md); [execution evidence](<../../Archive/Historical/Prompts/Skills/35.) Skill Helper Dependency Declaration And Preflight_executed.md>)).

## Bundle provenance

- Canonical bundle: [`Skills/markdown-table-aligner/`](../../Skills/markdown-table-aligner/)
- Primary procedure: [SKILL.md](../../Skills/markdown-table-aligner/SKILL.md)
- Bundle files represented: 6

## Agent Change Log

| Date and Time       | Agent        | Model          | Action  | Scope                    |
| ------------------- | ------------ | -------------- | ------- | ------------------------ |
| 2026-09-25-20:41:11 | Codex Agent  | GPT 6 Sol      | Updated | markdown-table-aligner   |
| 2026-12-11-04:52:00 | Hermes Agent | deepseek-flash | Updated | OpenBot mode + table cap |
