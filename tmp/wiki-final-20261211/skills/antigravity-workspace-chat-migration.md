---
type: skill
title: Antigravity Workspace Chat Migration
created: 2026-07-16
updated: 2026-09-25
status: current
tags: [skill, local-master]
sources:
  - "Skills/antigravity-workspace-chat-migration/agents/openai.yaml"
  - "Skills/antigravity-workspace-chat-migration/README.md"
  - "Skills/antigravity-workspace-chat-migration/scripts/migrate_antigravity_workspace_chat.py"
  - "Skills/antigravity-workspace-chat-migration/SKILL.md"
  - "Archive/Historical/Prompts/Skills/35.) Skill Helper Dependency Declaration And Preflight_executed.md"
---

**Summary:** "Safely migrate Antigravity (Gemini) Desktop chat conversations between workspaces/projects. Use when the user asks to move/reassign Antigravity chats, conversations, sidebar Project grouping, or working directory from one local workspace/project to another. The grouping key is the conversation blob's Project UUID (protobuf Field 18) resolved via the Project Registry — NOT the workspace URI. Covers protobuf decode/re-encode of the per-conversation SQLite blob (Field 18 + workspace URI), the Project Registry, the derived agyhub index, and the Electron state.vscdb, with backups, one-session testing, manifests, and verification."

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Not recorded         |
| Original writing LLM   | Not recorded         |
| Created                | Not recorded         |
| Artifact role          | Skill knowledge page |


## Purpose and use cases

"Safely migrate Antigravity (Gemini) Desktop chat conversations between workspaces/projects. Use when the user asks to move/reassign Antigravity chats, conversations, sidebar Project grouping, or working directory from one local workspace/project to another. The grouping key is the conversation blob's Project UUID (protobuf Field 18) resolved via the Project Registry — NOT the workspace URI. Covers protobuf decode/re-encode of the per-conversation SQLite blob (Field 18 + workspace URI), the Project Registry, the derived agyhub index, and the Electron state.vscdb, with backups, one-session testing, manifests, and verification."

This page represents the complete `Skills/antigravity-workspace-chat-migration/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/antigravity-workspace-chat-migration/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **The Layers (in priority order)** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Runtime Selection** — a defined stage or concern in the skill procedure.
- **Safety Rules** — a defined stage or concern in the skill procedure.
- **Nested Workspaces** — a defined stage or concern in the skill procedure.
- **Backup Location** — a defined stage or concern in the skill procedure.
- **Manifest Storage** — a defined stage or concern in the skill procedure.
- **Front-Door Workflow** — a defined stage or concern in the skill procedure.
- **Read-Only Mapping Workflow** — a defined stage or concern in the skill procedure.
- **Execution Workflow** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
- **Session Summary Integration** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — before the first first-party durable-artifact write
  in a stable session the skill now invokes `exact-model-confirmation-gate`, reuses
  the verified identity for the rest of that stable session, and fails closed if
  the gate is unavailable rather than guessing a model identity.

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
- [pdf-this](../skills/pdf-this.md)
- [session-summary](../skills/session-summary.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Current source update

The migration helper now declares and checks its blackboxprotobuf dependency before work begins. ([local master](../../Skills/antigravity-workspace-chat-migration/SKILL.md); [execution evidence](<../../Archive/Historical/Prompts/Skills/35.) Skill Helper Dependency Declaration And Preflight_executed.md>)).

## Bundle provenance

- Canonical bundle: [`Skills/antigravity-workspace-chat-migration/`](../../Skills/antigravity-workspace-chat-migration/)
- Primary procedure: [SKILL.md](../../Skills/antigravity-workspace-chat-migration/SKILL.md)
- Bundle files represented: 4

## Agent Change Log

| Date and Time       | Agent       | Model     | Action  | Scope                                |
| ------------------- | ----------- | --------- | ------- | ------------------------------------ |
| 2026-09-25-20:41:11 | Codex Agent | GPT 6 Sol | Updated | antigravity-workspace-chat-migration |
