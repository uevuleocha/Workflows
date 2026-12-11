---
type: skill
title: Push Tool
created: 2026-07-16
updated: 2026-08-12
status: current
tags: [skill, local-master]
sources:
  - "Skills/push-tool/agents/openai.yaml"
  - "Skills/push-tool/README.md"
  - "Skills/push-tool/SKILL.md"
---

**Summary:** Copy a cTrader tool folder (Indicator or Robot) from the cAlgo Sources directory into the matching Uzzy Ecosystem Tools/Sources directory so the agent's workspace mirrors the latest version compiled in cTrader. Use when the user explicitly invokes /push-tool, says push tool, push-tool, push the tool, push a named tool, or clearly asks to sync a cAlgo tool folder back into the workspace. This skill only ever copies cAlgo to workspace, never the reverse, and never touches the cAlgo directory itself.

## Purpose and use cases

Copy a cTrader tool folder (Indicator or Robot) from the cAlgo Sources directory into the matching Uzzy Ecosystem Tools/Sources directory so the agent's workspace mirrors the latest version compiled in cTrader. Use when the user explicitly invokes /push-tool, says push tool, push-tool, push the tool, push a named tool, or clearly asks to sync a cAlgo tool folder back into the workspace. This skill only ever copies cAlgo to workspace, never the reverse, and never touches the cAlgo directory itself.

This page represents the complete `Skills/push-tool/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/push-tool/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Direction Rule** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Supported Invocation Forms** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Paths** — a defined stage or concern in the skill procedure.
- **Runtime Validation** — a defined stage or concern in the skill procedure.
- **Copy Behavior** — a defined stage or concern in the skill procedure.
- **Logging** — a defined stage or concern in the skill procedure.
- **Workflow** — a defined stage or concern in the skill procedure.
- **Reporting Format** — a defined stage or concern in the skill procedure.
- **Safety Rules** — a defined stage or concern in the skill procedure.
- **Version History / Recovery** — a defined stage or concern in the skill procedure.
- **Out of Scope** — a defined stage or concern in the skill procedure.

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

- None declared in the bundle README.

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/push-tool/`](../../Skills/push-tool/)
- Primary procedure: [SKILL.md](../../Skills/push-tool/SKILL.md)
- Bundle files represented: 3
