---
type: skill
title: Global Sync
created: 2026-07-16
updated: 2026-08-12
status: current
tags: [skill, local-master]
sources:
  - "Skills/global-sync/agents/openai.yaml"
  - "Skills/global-sync/README.md"
  - "Skills/global-sync/SKILL.md"
---

**Summary:** Propagate an existing local-master artifact (skills now; agents/sub-agents as a future stub mode) out to the configured global install locations (Codex, Claude, Antigravity, Hermes, zCode), validating every copy. Use when the user explicitly invokes /global-sync, use global-sync, "sync this skill globally", "sync all skills", "re-sync after an update", "push this skill to Codex/Claude/Antigravity/Hermes/zCode", or clear equivalents asking to propagate something that already exists locally — not to design or create a new one.

## Purpose and use cases

Propagate an existing local-master artifact (skills now; agents/sub-agents as a future stub mode) out to the configured global install locations (Codex, Claude, Antigravity, Hermes, zCode), validating every copy. Use when the user explicitly invokes /global-sync, use global-sync, "sync this skill globally", "sync all skills", "re-sync after an update", "push this skill to Codex/Claude/Antigravity/Hermes/zCode", or clear equivalents asking to propagate something that already exists locally — not to design or create a new one.

This page represents the complete `Skills/global-sync/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/global-sync/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **UTF-8 Rule** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Modes** — a defined stage or concern in the skill procedure.
- **Default Path Stack (Mode A)** — a defined stage or concern in the skill procedure.
- **Hermes Specifics (Mode A)** — a defined stage or concern in the skill procedure.
- **Mode A Workflow** — a defined stage or concern in the skill procedure.
- **Mode B — Agents / Sub-agents (STUB, not implemented)** — a defined stage or concern in the skill procedure.
- **Reading the Validator's Result** — a defined stage or concern in the skill procedure.
- **Verifying a Sync** — a defined stage or concern in the skill procedure.
- **Safety Rules** — a defined stage or concern in the skill procedure.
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

- [global-skills-creator](../skills/global-skills-creator.md)
- [global-skills-creator-auto](../skills/global-skills-creator-auto.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/global-sync/`](../../Skills/global-sync/)
- Primary procedure: [SKILL.md](../../Skills/global-sync/SKILL.md)
- Bundle files represented: 3
