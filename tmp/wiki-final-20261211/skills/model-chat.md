---
type: skill
title: Model Chat
created: 2026-07-16
updated: 2026-11-28
status: historical
tags: [skill, local-master]
sources:
  - "Archive/Historical/Prompts/Skills/35.) Skill Helper Dependency Declaration And Preflight_executed.md"
---

**Summary:** Run a script-backed multi-agent debate where N Claude participants discuss a topic across parallel rounds via the Anthropic API, then synthesize a final answer. Setup-gated; requires an Anthropic API key. Use only when the user explicitly invokes /model-chat.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Not recorded         |
| Original writing LLM   | Not recorded         |
| Created                | Not recorded         |
| Artifact role          | Skill knowledge page |


## Purpose and use cases

Run a script-backed multi-agent debate where N Claude participants discuss a topic across parallel rounds via the Anthropic API, then synthesize a final answer. Setup-gated; requires an Anthropic API key. Use only when the user explicitly invokes /model-chat.

This page represents the complete `Skills/model-chat/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/model-chat/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Distinction From agent-chatrooms** — a defined stage or concern in the skill procedure.
- **Prerequisites And Setup Gate** — a defined stage or concern in the skill procedure.
- **Cost Warning** — a defined stage or concern in the skill procedure.
- **Configuration** — a defined stage or concern in the skill procedure.
- **Agent Framings** — a defined stage or concern in the skill procedure.
- **Debate Lifecycle** — a defined stage or concern in the skill procedure.
- **Output Files** — a defined stage or concern in the skill procedure.
- **Orchestrating Agent Workflow** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
- **Edge Cases** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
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
- [html-this](../skills/html-this.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [pdf-this](../skills/pdf-this.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Current source update

Runtime dependency guidance now names the required Anthropic package and installation command. ([local master](../../Skills/model-chat/SKILL.md); [execution evidence](<../../Archive/Historical/Prompts/Skills/35.) Skill Helper Dependency Declaration And Preflight_executed.md>)).

## Bundle provenance

- Canonical bundle: [`Skills/model-chat/`](../../Skills/model-chat/)
- Primary procedure: [SKILL.md](../../Skills/model-chat/SKILL.md)
- Bundle files represented: 4

## Agent Change Log

| Date and Time       | Agent       | Model     | Action  | Scope      |
| ------------------- | ----------- | --------- | ------- | ---------- |
| 2026-09-25-20:41:11 | Codex Agent | GPT 6 Sol | Updated | model-chat |

## Retirement Note

- Local-master skill `Skills/model-chat/` was removed from `Skills/`; retained here as historical reference.
