---
type: skill
title: Ecosystem Default Parameter Change
created: 2026-08-03
updated: 2026-08-12
status: current
tags: [skill, local-master]
sources:
  - "Skills/ecosystem-default-parameter-change/agents/openai.yaml"
  - "Skills/ecosystem-default-parameter-change/README.md"
  - "Skills/ecosystem-default-parameter-change/SKILL.md"
---

**Summary:** Safely change DefaultValue on named cAlgo Parameter declarations in live Uzzy Ecosystem cAlgo tools and force loaded cTrader instances to adopt the new values through the required disappear/reappear build cycle. Use when the user explicitly invokes or clearly names ecosystem-default-parameter-change, or when an active ecosystem-calgo-greenlight task uses it for exact existing parameter changes already approved by the user; supports indicators and cBots, arbitrary user-requested target values, two-step and three-step modes, agent-run live cAlgo builds by default or user-run builds when requested, full workspace-diff verification, final cAlgo-to-workspace synchronization, and explicit cBot persistence warnings.

## Purpose and use cases

Safely change DefaultValue on named cAlgo Parameter declarations in live Uzzy Ecosystem cAlgo tools and force loaded cTrader instances to adopt the new values through the required disappear/reappear build cycle. Use when the user explicitly invokes or clearly names ecosystem-default-parameter-change, or when an active ecosystem-calgo-greenlight task uses it for exact existing parameter changes already approved by the user; supports indicators and cBots, arbitrary user-requested target values, two-step and three-step modes, agent-run live cAlgo builds by default or user-run builds when requested, full workspace-diff verification, final cAlgo-to-workspace synchronization, and explicit cBot persistence warnings.

This page represents the complete `Skills/ecosystem-default-parameter-change/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/ecosystem-default-parameter-change/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Explicit Invocation Only** — a defined stage or concern in the skill procedure.
- **Use From Ecosystem cAlgo Greenlight** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Pre-Edit Resolution** — a defined stage or concern in the skill procedure.
- **Declaration Safety** — a defined stage or concern in the skill procedure.
- **Safe Editing Method** — a defined stage or concern in the skill procedure.
- **Why The Reset Cycle Is Mandatory** — a defined stage or concern in the skill procedure.
- **Two-Step Mode** — a defined stage or concern in the skill procedure.
- **Three-Step Mode** — a defined stage or concern in the skill procedure.
- **Who Confirms The UI Transition** — a defined stage or concern in the skill procedure.
- **Who Runs The Builds** — a defined stage or concern in the skill procedure.
- **Full Workspace-Diff Verification** — a defined stage or concern in the skill procedure.
- **Final cAlgo-To-Workspace Synchronization** — a defined stage or concern in the skill procedure.
- **Indicators And cBots** — a defined stage or concern in the skill procedure.
- **Reporting** — a defined stage or concern in the skill procedure.
- **Safety Boundaries** — a defined stage or concern in the skill procedure.
- **Completion Criteria** — a defined stage or concern in the skill procedure.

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

- [ecosystem-calgo-greenlight](../skills/ecosystem-calgo-greenlight.md)
- [global-sync](../skills/global-sync.md)
- [inspect](../skills/inspect.md)
- [push-tool](../skills/push-tool.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/ecosystem-default-parameter-change/`](../../Skills/ecosystem-default-parameter-change/)
- Primary procedure: [SKILL.md](../../Skills/ecosystem-default-parameter-change/SKILL.md)
- Bundle files represented: 3
