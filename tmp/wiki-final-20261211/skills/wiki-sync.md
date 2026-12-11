---
type: skill
title: Wiki Sync
created: 2026-07-16
updated: 2026-10-30
status: current
tags: [skill, local-master]
sources:
  - "Skills/wiki-sync/agents/openai.yaml"
  - "Skills/wiki-sync/README.md"
  - "Skills/wiki-sync/references/coverage-reconciliation-contract.md"
  - "Skills/wiki-sync/scripts/reconcile_wiki_sources.py"
  - "Skills/wiki-sync/scripts/test_reconcile_wiki_sources.py"
  - "Skills/wiki-sync/SKILL.md"
---

**Summary:** Synchronize a schema-driven workspace wiki with complete source reconciliation and one durable, verified comparison baseline that survives temporary-file cleanup.


## Agent Provenance

| Field                  | Value               |
| ---------------------- | ------------------- |
| Content owner          | Uzo                 |
| Original writing agent | Not recorded        |
| Original writing LLM   | Not recorded        |
| Created                | 2026-07-16          |
| Artifact role          | Wiki knowledge page |


## Purpose and use cases

Maintain an existing schema-driven workspace wiki autonomously: a plain invocation defaults to the workspace-full scope, a machine-readable version-1 coverage contract governs coverage, a bundled reconciliation and baseline-management helper gates synthesis before and after, and a forward-only unresolved-verification page tracks unticked checklist items in newly read durable artifacts. Use when the user invokes /wiki-sync, says use wiki-sync, sync the wiki, update the wiki, ingest these sources, or update the sources for the wiki.

This page represents the complete `Skills/wiki-sync/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/wiki-sync/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Non-Negotiable Boundaries** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Sync Workflow** — a defined stage or concern in the skill procedure.
- **Select an explicit scope mode** — every run declares `workspace-full`, `root-full`, or `named-source`; status claims (`workspace-synced`, `root-synced`, `scoped-synced`) may never exceed the declared scope.
- **Coverage Reconciliation Gate** — `scripts/reconcile_wiki_sources.py check` runs before synthesis (`--phase before`) and again after (`--phase after`); exit 1 means coverage or claim findings, exit 2 means unknown validity and stops the run. Classification uses `represented-unchanged`, `new`, `changed`, `uncertain`, and contract-allowed `skipped` reason codes.
- **Maintain forward-only unresolved verification** — unticked verification checkboxes in newly read finalized durable artifacts are recorded on the schema-declared structural page with source path, owning section, and item text; the adjacent `Verification disposition: intentionally left unchecked -- <reason>.` marker suppresses an item, and represented-and-unchanged sources are never backfilled.
- **Coverage Helper Contract** — the helper and `references/coverage-reconciliation-contract.md` are required bundle parts; the helper is standard-library-only, writes no files, and proves identity, provenance, stale-path, and status-claim reconciliation without deciding semantic freshness.
- **Updating Source Roots** — a defined stage or concern in the skill procedure.
- **Failure Conditions** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — now requires [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) before the first model-attributed durable-artifact write of a stable session; reuses the gate's verified identity for later writes, asks the user once when runtime evidence cannot establish the model, fails closed when the gate is unavailable, and never rewrites historical provenance or change-log rows.
- **Validation** — a defined stage or concern in the skill procedure.

The 2026-08-20 revision made routine synchronization autonomous: no
manifest, batching, or historical-treatment approval checkpoints; internal
batching is one uninterrupted invocation; historical groups always receive
mine-and-fold plus light history, and any full-page suggestion is reported
after completion and needs a later explicit user instruction. Source roots
are never inferred or broadened. A missing coverage contract is bridged
only mechanically from unambiguous schema declarations; schema/contract
root disagreement stops the run. A regression suite,
`scripts/test_reconcile_wiki_sources.py`, must exit 0 during validation.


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
- [wiki-this](../skills/wiki-this.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/wiki-sync/`](../../Skills/wiki-sync/)
- Primary procedure: [SKILL.md](../../Skills/wiki-sync/SKILL.md)
- Bundle files represented: 6

## Durable comparison baseline (2026-10-30)

The successful full-run comparison state now lives at `Archive/Historical/Evidence/Wiki Syncs/current-baseline.json` relative to the workspace. It stores versioned workspace and policy metadata, source and bundle hashes, and verified reconciliation state rather than source contents. The entire directory is excluded from source discovery and ingestion even when Archive is a source root. Scratch scripts and run evidence remain disposable in `tmp/`.

Load and validate the baseline before classifying sources. Missing, corrupt, incompatible, partial-scope, wrong-workspace, or stale-policy state requires conservative review; matching hashes do not waive current provenance or schema checks. Publish only after a verified workspace-full pass: before-state evidence and bound parent expectations are mandatory, unchanged claims must match the valid parent, and atomic replacement preserves one current baseline. Recovery preserves active publisher locks and candidates. Partial, failed, or unverified runs cannot advance it.

The retained state makes subsequent unchanged-source detection cheaper; it does not guarantee a fixed runtime or remove the need to review new and changed knowledge. See [implementation record](../history/wiki-sync-durable-baseline-retention-executed.md) and [session record](../history/84-wiki-sync-durable-baseline-retention.md).

## Agent Change Log

| Date and Time       | Agent       | Model       | Action  | Scope                     |
| ------------------- | ----------- | ----------- | ------- | ------------------------- |
| 2026-10-30-15:57:21 | Codex Agent | GPT 6 Astra | Updated | Durable baseline workflow |
