---
type: skill
title: Hermes Workspace Chat Migration
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/hermes-workspace-chat-migration/agents/openai.yaml"
  - "Skills/hermes-workspace-chat-migration/README.md"
  - "Skills/hermes-workspace-chat-migration/scripts/migrate_hermes_workspace_chat.py"
  - "Skills/hermes-workspace-chat-migration/SKILL.md"
---

**Summary:** "Safely migrate Hermes Desktop chat sessions between workspaces. Use when the user asks to move/reassign Hermes chats, sessions, sidebar project grouping, working directory, or git_repo_root from one local workspace/project to another. Covers the single required state surface: the state.db sessions table (cwd + git_repo_root), with backups, one-session testing, manifests, and verification. No transcript files, no sidecar folders, no separate sidebar index — Hermes groups chats at query time from cwd resolved through project folders."

## Purpose and use cases

"Safely migrate Hermes Desktop chat sessions between workspaces. Use when the user asks to move/reassign Hermes chats, sessions, sidebar project grouping, working directory, or git_repo_root from one local workspace/project to another. Covers the single required state surface: the state.db sessions table (cwd + git_repo_root), with backups, one-session testing, manifests, and verification. No transcript files, no sidecar folders, no separate sidebar index — Hermes groups chats at query time from cwd resolved through project folders."

This page represents the complete `Skills/hermes-workspace-chat-migration/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/hermes-workspace-chat-migration/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Why Both `cwd` and `git_repo_root`** — a defined stage or concern in the skill procedure.
- **When `git_repo_root` Needs a Different Value Than `cwd`** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Runtime Selection** — a defined stage or concern in the skill procedure.
- **Safety Rules** — a defined stage or concern in the skill procedure.
- **Nested Workspaces** — a defined stage or concern in the skill procedure.
- **Backup Location** — a defined stage or concern in the skill procedure.
- **Manifest Storage** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
- **Session Summary Integration** — a defined stage or concern in the skill procedure.
- **Front-Door Workflow** — a defined stage or concern in the skill procedure.
- **Read-Only Mapping Workflow** — a defined stage or concern in the skill procedure.
- **Execution Workflow** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — now requires [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) before the first model-attributed durable-artifact write of a stable session; reuses the gate's verified identity for later writes, asks the user once when runtime evidence cannot establish the model, fails closed when the gate is unavailable, and never rewrites historical provenance or change-log rows.
- **Validation** — a defined stage or concern in the skill procedure.

The Layer 1 `state.db.sessions` reference table in SKILL.md was restyled
into pipe-aligned note-based rows (long column and role explanations moved
to adjacent notes); the migration behavior it describes is unchanged.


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
- [pdf-this](../skills/pdf-this.md)
- [session-summary](../skills/session-summary.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/hermes-workspace-chat-migration/`](../../Skills/hermes-workspace-chat-migration/)
- Primary procedure: [SKILL.md](../../Skills/hermes-workspace-chat-migration/SKILL.md)
- Bundle files represented: 4
