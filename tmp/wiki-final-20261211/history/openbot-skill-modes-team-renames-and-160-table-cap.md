---
type: history
title: "OpenBot Skill Modes, Team Renames, And The 160 Table Cap (Plan 15)"
created: 2026-12-11
updated: 2026-12-11
status: historical
tags: [history, openbot, skills]
sources:
  - "Archive/Historical/Plans/Skills/15.) OpenBot Skill Modes And Table Cap_finalized.md"
---

**Summary:** Finalized plan 15 records one combined pass over the skill library: the 120-to-160 table-width change with grace to 175, the two `team-` renames with a two-script roster checker, and a separate OpenBot mode for every skill that had Buzz-specific steps.

## Agent Provenance

| Field                  | Value               |
| ---------------------- | ------------------- |
| Content owner          | Uzo                 |
| Original writing agent | Hermes Agent        |
| Original writing LLM   | deepseek-flash      |
| Created                | 2026-12-11          |
| Artifact role          | Wiki history page   |

## Date and source

2026-12-09 to 2026-12-10. [Authoritative source](<../../Archive/Historical/Plans/Skills/15.) OpenBot Skill Modes And Table Cap_finalized.md>).
Original writing agent on the source: Nmes OpenBot Agent, claude-opus-5-5.

## Decisions and outcomes

Uzo moved his agents from Buzz to OpenBot and approved two coupled changes in one
plan because they touch the same files: raise the Markdown table-width guide from
about 120 to 160 characters with anything up to 175 passing, because his editor fits
roughly 210 characters on one line; and give every skill with Buzz-specific steps a
separate OpenBot mode. Nineteen skills mentioned Buzz -- fifteen needed a mode or an
OpenBot evidence source, two needed wording only, two needed nothing.

The parity principle governed the modes: add to OpenBot only what Buzz does unless
Uzo asks, each OpenBot mode stays a separate mode even where it matches Buzz today,
and Buzz behaviour stays unchanged apart from the renames. `buzz-agent-manager` became
`team-agent-manager` with one mode per platform and two roster checkers over a shared
`roster_common.py`; `buzz-channel-description` became `team-channel-setup`. Uzo
approved deleting the old folders locally, then on all five platform copies.

Seven batches ran through a builder, an independent reviewer, and a tester, and the
plan closed on 2026-12-10 with seven deferred live checks left open by design.

## What worked and failed

Splitting the work into batches with one Feedback entry each kept a large sweep
reviewable. The failure mode the plan guarded against was an OpenBot mode inventing
behaviour Buzz does not have, and a table-width rule left at 120 anywhere in scope;
the Definition of Done rejected both. Budget pressure came from the same files being
touched by both changes, which is why they were not run as two passes.

## Folded knowledge

- The raised cap and grace window live in
  [markdown-table-alignment](../operations/markdown-table-alignment.md) and in
  [markdown-table-aligner](../skills/markdown-table-aligner.md).
- The platform relationship lives in [openbot](../platforms/openbot.md).
- The renames live in [team-agent-manager](../skills/team-agent-manager.md) and
  [team-channel-setup](../skills/team-channel-setup.md); the registry note lives in
  [durable-artifact-skill-registry](../operations/durable-artifact-skill-registry.md).
- Seven unticked Deferred Real-World Verification items were recorded on
  [unresolved-verification](../unresolved-verification.md).
