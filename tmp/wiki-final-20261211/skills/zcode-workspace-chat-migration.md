---
type: skill
title: Zcode Workspace Chat Migration
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/zcode-workspace-chat-migration/agents/openai.yaml"
  - "Skills/zcode-workspace-chat-migration/README.md"
  - "Skills/zcode-workspace-chat-migration/scripts/migrate_zcode_workspace_chat.py"
  - "Skills/zcode-workspace-chat-migration/SKILL.md"
---

**Summary:** "Safely migrate zCode (Z.ai) chat sessions between workspaces. Use when the user asks to move/reassign zCode chats, sessions, sidebar project grouping, working directory, or recent-projects entries from one local workspace/project to another. THE sidebar grouping key is v2/tasks-index.sqlite table tasks fields workspace_key, workspace_path, and meta_json.workspacePath (zCode's equivalent of Codex's state_5.sqlite threads). It is NOT db.sqlite. SECONDARY: cli/db/db.sqlite session.{directory,path,project_id} (resume working dir + persistent identity). CLEANUP/PARITY: v2/setting.json picker, db.sqlite message.data per-turn context, Local Storage cache. With zCode fully closed, back up each DB (+ -wal/-shm), rewrite the tasks-index row (moves the sidebar) and the session row (resume dir), integrity_check, reopen to confirm. NO message-send and NO source-folder deletion are required (those were disproven). Includes backups, one-session testing, manifests, and verification."

## Purpose and use cases

"Safely migrate zCode (Z.ai) chat sessions between workspaces. Use when the user asks to move/reassign zCode chats, sessions, sidebar project grouping, working directory, or recent-projects entries from one local workspace/project to another. THE sidebar grouping key is v2/tasks-index.sqlite table tasks fields workspace_key, workspace_path, and meta_json.workspacePath (zCode's equivalent of Codex's state_5.sqlite threads). It is NOT db.sqlite. SECONDARY: cli/db/db.sqlite session.{directory,path,project_id} (resume working dir + persistent identity). CLEANUP/PARITY: v2/setting.json picker, db.sqlite message.data per-turn context, Local Storage cache. With zCode fully closed, back up each DB (+ -wal/-shm), rewrite the tasks-index row (moves the sidebar) and the session row (resume dir), integrity_check, reopen to confirm. NO message-send and NO source-folder deletion are required (those were disproven). Includes backups, one-session testing, manifests, and verification."

This page represents the complete `Skills/zcode-workspace-chat-migration/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/zcode-workspace-chat-migration/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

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
- **Exact Model Attribution** — now requires [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) before the first model-attributed durable-artifact write of a stable session; reuses the gate's verified identity for later writes, asks the user once when runtime evidence cannot establish the model, fails closed when the gate is unavailable, and never rewrites historical provenance or change-log rows.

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

- Canonical bundle: [`Skills/zcode-workspace-chat-migration/`](../../Skills/zcode-workspace-chat-migration/)
- Primary procedure: [SKILL.md](../../Skills/zcode-workspace-chat-migration/SKILL.md)
- Bundle files represented: 4
