---
type: skill
title: Wiki This
created: 2026-07-16
updated: 2026-10-30
status: current
tags: [skill, local-master]
sources:
  - "Skills/wiki-this/agents/openai.yaml"
  - "Skills/wiki-this/README.md"
  - "Skills/wiki-this/SKILL.md"
---

**Summary:** Set up a schema-driven plain-markdown wiki in the current workspace. Source roots are never inferred: the user must explicitly name every source root (one focused question, then autonomous setup). Use when the user invokes /wiki-this, says use wiki-this, make this workspace a wiki, set up a wiki here, initialize the workspace wiki, or asks to establish a new LLM-maintained wiki with declared read-only source roots.


## Agent Provenance

| Field                  | Value               |
| ---------------------- | ------------------- |
| Content owner          | Uzo                 |
| Original writing agent | Not recorded        |
| Original writing LLM   | Not recorded        |
| Created                | 2026-07-16          |
| Artifact role          | Wiki knowledge page |


## Purpose and use cases

Set up a schema-driven plain-markdown wiki in the current workspace. Source roots are never inferred: the user must explicitly name every source root (one focused question, then autonomous setup). Use when the user invokes /wiki-this, says use wiki-this, make this workspace a wiki, set up a wiki here, initialize the workspace wiki, or asks to establish a new LLM-maintained wiki with declared read-only source roots.

This page represents the complete `Skills/wiki-this/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/wiki-this/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Non-Negotiable Boundaries** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Setup Workflow** — a defined stage or concern in the skill procedure.
- **Failure Conditions** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — now requires [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) before the first model-attributed durable-artifact write of a stable session; reuses the gate's verified identity for later writes, asks the user once when runtime evidence cannot establish the model, fails closed when the gate is unavailable, and never rewrites historical provenance or change-log rows.
- **Validation** — a defined stage or concern in the skill procedure.

Setup is now autonomous after the source-root decision (2026-08-20).
The skill asks exactly one focused question when source roots are
missing, then derives the design and executes without routine approval
checkpoints: it creates `wiki/wiki-schema.md`,
`wiki/coverage-contract.json`, `wiki/unresolved-verification.md`,
`wiki/index.md`, and `wiki/log.md`, adds root contract pointers, and runs
the initial full `wiki-sync` by default unless scaffold-only setup was
requested. Workspace inspection may validate user-named roots but never
nominates, adds, broadens, or substitutes one. A partial scaffold is
repaired autonomously; setup stops only when repair would overwrite or
contradict established policy.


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
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [wiki-sync](../skills/wiki-sync.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/wiki-this/`](../../Skills/wiki-this/)
- Primary procedure: [SKILL.md](../../Skills/wiki-this/SKILL.md)
- Bundle files represented: 3

## Baseline-aware setup (2026-10-30)

New schema and coverage-contract guidance reserves `Archive/Historical/Evidence/Wiki Syncs/current-baseline.json` for the current workspace baseline and excludes its directory from all wiki ingestion. When Archive is a declared root, its contract exclusions include `Historical/Evidence/Wiki Syncs/**`. The source-read-only rule has only the narrow verified full-sync baseline-publication exception. Initial synthesis is still owned by [wiki-sync](wiki-sync.md); creating a scaffold is not proof of a successful baseline.

See [implementation record](../history/wiki-sync-durable-baseline-retention-executed.md) and [maintenance operation](../operations/wiki-setup-and-maintenance.md).

## Agent Change Log

| Date and Time       | Agent       | Model       | Action  | Scope                |
| ------------------- | ----------- | ----------- | ------- | -------------------- |
| 2026-10-30-15:57:21 | Codex Agent | GPT 6 Astra | Updated | Baseline-aware setup |
