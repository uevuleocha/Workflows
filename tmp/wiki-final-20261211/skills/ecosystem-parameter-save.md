---
type: skill
title: Ecosystem Parameter Save
created: 2026-12-11
updated: 2026-12-11
status: current
tags: [skill, local-master, ctrader, ecosystem]
sources:
  - "Skills/ecosystem-parameter-save/agents/openai.yaml"
  - "Skills/ecosystem-parameter-save/README.md"
  - "Skills/ecosystem-parameter-save/SKILL.md"
  - "Archive/Live/Prompts/Skills/51.) Ecosystem Parameter Save Skill_pending.md"
  - "Archive/Historical/Plans/Skills/15.) OpenBot Skill Modes And Table Cap_finalized.md"
---

**Summary:** Writes Uzzy Ecosystem cTrader `.cbotset` and `.indiset` parameter saves in two owner-driven steps -- reset one named asset to the tool's C# defaults, or propagate an owner-filled example to only the assets he names.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Hermes Agent         |
| Original writing LLM   | deepseek-flash       |
| Created                | 2026-12-11           |
| Artifact role          | Skill knowledge page |

## Purpose and workflow

- **Step 1 "Reset to defaults"** reads a tool's `.cs` file and writes one named
  asset's save with every C# `Parameter` default.
- **Step 2 "Propagate the example"** copies an owner-filled save to only the assets
  the owner names, setting each asset's identity from its own context, never carrying
  Discord webhooks between files, and never copying per-asset numbers.

The owner works in two steps and only the step he asks for runs. The skill reads both
Ecosystem workspace contracts, verifies the cTrader `Parameters` root on the machine,
and inspects existing saves plus the matching live cAlgo or workspace mirror
declarations before writing anything. When the live and mirror declarations disagree,
the verified live declarations win and the discrepancy is disclosed. Previews,
backups, and verification are included, and the manifest format is documented in the
bundle's `references/manifest.md`.

The canonical procedure is [SKILL.md](../../Skills/ecosystem-parameter-save/SKILL.md).

## Platform behavior

Standalone and platform-neutral; it is not one of the skills that carries an OpenBot
mode. It sits beside the Ecosystem execution skills so a parameter change reaches
cTrader through a reviewed file rather than an ad-hoc edit.

## Related skills

[ecosystem-calgo-greenlight](../skills/ecosystem-calgo-greenlight.md),
[ecosystem-default-parameter-change](../skills/ecosystem-default-parameter-change.md),
[markdown-table-aligner](../skills/markdown-table-aligner.md), and
[report-this](../skills/report-this.md) for a requested durable run report.

## Bundle provenance

- Canonical bundle: [`Skills/ecosystem-parameter-save/`](../../Skills/ecosystem-parameter-save/)
- Primary procedure: [SKILL.md](../../Skills/ecosystem-parameter-save/SKILL.md)
- Bundle files represented: 4

## Agent Change Log

| Date and Time       | Agent        | Model          | Action  | Scope                          |
| ------------------- | ------------ | -------------- | ------- | ------------------------------ |
| 2026-12-11-04:52:00 | Hermes Agent | deepseek-flash | Created | Initial skill page (new skill) |
