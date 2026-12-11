---
type: operation
title: Wiki Setup and Maintenance
created: 2026-07-16
updated: 2026-10-30
status: current
tags: [operation, workflow]
sources:
  - "Skills/wiki-this/SKILL.md"
  - "Skills/wiki-sync/SKILL.md"
  - "Archive/Historical/Summaries/Skills/56.) Wiki-Sync and Wiki-This Historical Default Mandate and Five-Platform Sync.md"
  - "Archive/Historical/Plans/Wiki/1.) Autonomous Wiki Skills and Verification Discovery_finalized.md"
  - "Archive/Historical/Summaries/Skills/68.) Autonomous Wiki Sync, Verification Governance, and Finalize-Session Reordering.md"
  - "Archive/Historical/Prompts/Skills/20.) Wiki Sync Coverage Reconciliation Hardening_executed.md"
  - "Archive/Historical/Prompts/Skills/41.) Wiki Sync Durable Baseline Retention_executed.md"
  - "Archive/Historical/Summaries/Skills/84.) Wiki Sync Durable Baseline Retention.md"
---

**Summary:** Create a schema-driven workspace wiki, then maintain it through manifest-driven, source-immutable synchronization, with historical source groups compressed by mandatory default.


## Agent Provenance

| Field                  | Value               |
| ---------------------- | ------------------- |
| Content owner          | Uzo                 |
| Original writing agent | Not recorded        |
| Original writing LLM   | Not recorded        |
| Created                | 2026-07-16          |
| Artifact role          | Wiki knowledge page |


## Purpose and prerequisites

Create a schema-driven workspace wiki, then maintain it through manifest-driven, source-immutable synchronization. Read the workspace contract and the owning Skill page before use.

## Procedure

1. Resolve the current workspace and authoritative sources.
2. Select the specialist skill for the requested stage.
3. Respect approval, read-only, and lifecycle boundaries.
4. Perform the narrow authorized work.
5. Verify outputs against explicit completion and failure criteria.
6. Report evidence and the next lifecycle action.

## Historical-group treatment

**Mine-and-fold plus light history is the mandatory default** for any source group that is mostly a point-in-time record — session summaries, executed prompts, finalized plans and North Stars, manifests, changelogs, migration logs, backups. The treatment splits each record in two: durable lessons, decisions, and outcomes are *mined* and *folded* into the relevant current knowledge pages, and one *light* provenance page per item is filed under the schema-declared history location. Coverage never changes; only depth and filing do.

Current procedure applies light treatment without pausing. Any full-page recommendation is made after completion; conversion requires a later explicit user instruction. The schema supplies the history location. A missing location may be added only when its existing taxonomy admits one unambiguous compatible choice. wiki-this derives the schema after the user explicitly supplies source roots and runs setup autonomously. Earlier records describe prior checkpoints; they do not override the current local masters.

## Autonomous sync and unresolved verification (finalized 2026-08-20)

The Autonomous Wiki Skills and Verification Discovery plan (cited in
frontmatter sources) was finalized on 2026-08-20 and now lives in
Historical; it is completed, evidence-verified work rather than active.
Its session record is
[Autonomous Wiki Sync, Verification Governance, and Finalize-Session Reordering](../history/autonomous-wiki-sync-verification-governance-and-finalize-session-reordering.md).

What it establishes across exactly three operational skills
(`wiki-this`, `wiki-sync`, `finalize-session`):

- `wiki-this` requires explicit user-supplied source roots (never
  inferred), otherwise runs setup autonomously, and
  creates/references the version-1 coverage contract.
- `wiki-sync` defaults a plain invocation to full current-workspace
  synchronization without routine pre-write confirmation, and can
  back-fill a missing coverage contract for schemas with explicit,
  unambiguous roots.
- Historical full-page suggestions are reported after light treatment
  rather than interrupting the run.
- New or changed finalized artifacts refresh
  [unresolved-verification](../unresolved-verification.md) items;
  represented-and-unchanged legacy sources are not backfilled
  (forward-only). An adjacent disposition marker suppresses
  deliberately unticked items on later syncs.
- `finalize-session` gained a current-workspace evidence
  reconciliation checkpoint: it checks the workspace wiki by default
  and directly ticks proven artifact checkboxes (with a change-log
  entry) only when concrete current-session evidence supports them.
  Its run order was later reordered to `session-name ->
  reconciliation -> session-summary -> cleanup` so a summary contains
  any reconciliation event on its first write; no-match runs fall
  through without manufacturing an event.

Locked decisions and out-of-scope items (retrospective backfill,
hub-wide searches, federation, Git publication, a scheduler) are
recorded in the plan. Global synchronization to all five platforms
with recursive byte parity was completed and evidenced in the plan's
Phase D. See also [idea-inboxes](idea-inboxes.md): Wiki idea 1
proposed the unresolved-verification design this plan implemented
(inference); its finalized record is
[Finalized Ideas (Wiki Subject)](../history/finalized-ideas-wiki.md).

Folded lessons from the finalized session record (2026-08-20):

- The prose schema explains policy for humans; the version-1
  `coverage-contract.json` gives the reconciliation helper an exact
  machine-readable inventory contract. A wiki missing the contract is
  a migration gap, not corruption; it may be derived only from an
  unambiguous prose schema, then the sync continues.
- Forward-only behavior was proven with mock fixtures (new-unchecked,
  changed-mixed, unchanged-legacy, checked-only, structural page)
  before real use, and then by two real autonomous zCode runs in
  Workflows and Uzzy Ecosystem, both source-immutable with zero
  unresolved entries.
- The wider authoring/finalizing family carries the verification-tier
  distinction: in-pass evidence blocks completion; deferred real-world
  evidence stays unticked and never blocks finalization (see
  [durable-artifact-skill-registry](durable-artifact-skill-registry.md)).

## Coverage reconciliation (why the contract exists)

A real hub omission (the Paul Lipsky bundle, added 2026-08-04 after the
July 15 full ingest but never given wiki provenance by the 2026-08-12 sync)
proved that prose requiring complete enumeration is not enough: the sync's
approved three-batch manifest simply never reconciled eligible sources against
existing provenance. The 2026-08-13 hardening (Prompt 20) added the mandatory
pre-synthesis reconciliation gate behind the version-1 coverage contract:
explicit `workspace-full` / `root-full` / `named-source` scope semantics,
every eligible identity classified as represented/new/changed/uncertain or
explicitly skipped with a schema-supported reason, stale-provenance
detection, scoped runs barred from claiming full coverage, and the
schema-driven `scripts/reconcile_wiki_sources.py` helper that exits nonzero
on unexplained omissions. The helper takes roots, exclusions, identity
granularity, and provenance rules from the active schema -- never a hardcoded
workspace taxonomy. See
[Wiki Sync Coverage Reconciliation Hardening](../history/wiki-sync-coverage-reconciliation-hardening.md).

## Schema authority

The workspace schema, not the skill, defines source roots, taxonomy, folders, naming, page formats, citations, index, log, and federation. When schema text and skill contract disagree, the run **stops** — that is a declared failure condition on both sides. A schema still carrying pre-2026-08-12 ask-first history wording must be amended, with user approval, before a sync can proceed.

## Safety boundaries

- Never infer permission for destructive, global, or unrelated changes.
- Preserve user changes and source-of-truth files.
- Declared source roots are strictly read-only; any source mutation is a hard failure.
- Keep local creation, global distribution, and lifecycle finalization distinct
  unless the owning skill explicitly combines them.

## Affected skills

- [wiki-this](../skills/wiki-this.md)
- [wiki-sync](../skills/wiki-sync.md)
- [finalize-session](../skills/finalize-session.md)

## Verification

Use the validation sections of the linked skills and retain concrete before/after
or artifact-state evidence. A sync must capture a source-state baseline before
writing, re-capture it afterward, and confirm zero source mutations. The run
report names every detected historical group with the treatment applied, and any
group where the default was displaced by a permitted exception.

## Durable comparison baseline (2026-10-30)

The successful full-run comparison state now lives at `Archive/Historical/Evidence/Wiki Syncs/current-baseline.json` relative to the workspace. It stores versioned workspace and policy metadata, source and bundle hashes, and verified reconciliation state rather than source contents. The entire directory is excluded from source discovery and ingestion even when Archive is a source root. Scratch scripts and run evidence remain disposable in `tmp/`.

Load and validate the baseline before classifying sources. Missing, corrupt, incompatible, partial-scope, wrong-workspace, or stale-policy state requires conservative review; matching hashes do not waive current provenance or schema checks. Publish only after a verified workspace-full pass: before-state evidence and bound parent expectations are mandatory, unchanged claims must match the valid parent, and atomic replacement preserves one current baseline. Recovery preserves active publisher locks and candidates. Partial, failed, or unverified runs cannot advance it.

The retained state makes subsequent unchanged-source detection cheaper; it does not guarantee a fixed runtime or remove the need to review new and changed knowledge. See [implementation record](../history/wiki-sync-durable-baseline-retention-executed.md) and [session record](../history/84-wiki-sync-durable-baseline-retention.md).

## Agent Change Log

| Date and Time       | Agent       | Model       | Action  | Scope                          |
| ------------------- | ----------- | ----------- | ------- | ------------------------------ |
| 2026-10-30-15:57:21 | Codex Agent | GPT 6 Astra | Updated | Baseline and current procedure |
