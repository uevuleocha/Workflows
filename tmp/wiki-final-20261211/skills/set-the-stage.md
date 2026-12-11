---
type: skill
title: Set The Stage
created: 2026-08-03
updated: 2026-08-12
status: current
tags: [skill, local-master]
sources:
  - "Skills/set-the-stage/agents/openai.yaml"
  - "Skills/set-the-stage/README.md"
  - "Skills/set-the-stage/SKILL.md"
---

**Summary:** Review the current work, discussion, user-pointed targets, or relevant durable artifacts and tell the user exactly what remains to reach the goal or finish verification, with one focused section per subject. Use when the user invokes /set-the-stage, $set-the-stage, set=the=stage, use set-the-stage, asks to set the stage, or requests a context-aware briefing on what is left to do. Durable artifacts may supply context but are never required.

## Purpose and use cases

Review the current work, discussion, user-pointed targets, or relevant durable artifacts and tell the user exactly what remains to reach the goal or finish verification, with one focused section per subject. Use when the user invokes /set-the-stage, $set-the-stage, set=the=stage, use set-the-stage, asks to set the stage, or requests a context-aware briefing on what is left to do. Durable artifacts may supply context but are never required.

This page represents the complete `Skills/set-the-stage/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/set-the-stage/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Relationship to workspace-setup** — a defined stage or concern in the skill procedure.
- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Resolve The Subjects** — a defined stage or concern in the skill procedure.
- **Review The Current State** — a defined stage or concern in the skill procedure.
- **Decide What Is Left** — a defined stage or concern in the skill procedure.
- **Output** — a defined stage or concern in the skill procedure.
- **[Subject]** — a defined stage or concern in the skill procedure.
- **Durable Artifact Boundary** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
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

- [inspect](../skills/inspect.md)
- [plan-this](../skills/plan-this.md)
- [workspace-setup](../skills/workspace-setup.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/set-the-stage/`](../../Skills/set-the-stage/)
- Primary procedure: [SKILL.md](../../Skills/set-the-stage/SKILL.md)
- Bundle files represented: 3
