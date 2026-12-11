---
type: skill
title: Tread Lightly
created: 2026-08-03
updated: 2026-08-12
status: current
tags: [skill, local-master]
sources:
  - "Skills/tread-lightly/agents/openai.yaml"
  - "Skills/tread-lightly/README.md"
  - "Skills/tread-lightly/scripts/extract_model_field.py"
  - "Skills/tread-lightly/scripts/test_extract_model_field.py"
  - "Skills/tread-lightly/SKILL.md"
---

**Summary:** Protect secrets and sensitive data while reading, inspecting, validating, editing, or otherwise handling .env files, configuration files, credentials, tokens, passwords, API keys, private keys, authentication material, or files that may contain them. Use when the user explicitly invokes Tread Lightly and automatically whenever a task touches a sensitive or potentially sensitive file, secret store, command, output, log, patch, or Git operation.

## Purpose and use cases

Protect secrets and sensitive data while reading, inspecting, validating, editing, or otherwise handling .env files, configuration files, credentials, tokens, passwords, API keys, private keys, authentication material, or files that may contain them. Use when the user explicitly invokes Tread Lightly and automatically whenever a task touches a sensitive or potentially sensitive file, secret store, command, output, log, patch, or Git operation.

This page represents the complete `Skills/tread-lightly/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/tread-lightly/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Activation** — a defined stage or concern in the skill procedure.
- **Scope And Triage** — a defined stage or concern in the skill procedure.
- **Turn-Scoped Mode Footer** — a defined stage or concern in the skill procedure.
- **Core Handling Rules** — a defined stage or concern in the skill procedure.
- **Safe Editing And Validation** — a defined stage or concern in the skill procedure.
- **Git Safety** — a defined stage or concern in the skill procedure.
- **Reporting** — a defined stage or concern in the skill procedure.
- **Accidental Exposure** — a defined stage or concern in the skill procedure.
- **Completion Check** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Safe Model Field Extraction** — a defined stage or concern in the skill procedure.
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

- [initialize](../skills/initialize.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/tread-lightly/`](../../Skills/tread-lightly/)
- Primary procedure: [SKILL.md](../../Skills/tread-lightly/SKILL.md)
- Bundle files represented: 5
