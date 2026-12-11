---
type: history
title: "Exact Model Confirmation Gate (North Star 23)"
created: 2026-08-20
updated: 2026-08-20
status: historical
tags: [history, north-star, provenance]
sources:
  - Archive/Historical/North Stars/Skills/23.) Exact Model Confirmation Gate_finalized.md
---

# Exact Model Confirmation Gate (North Star 23)

**Date:** 2026-08-13 (FINALIZED; run 20260813T043920-0400-cb33c9)
**Source:** `Archive/Historical/North Stars/Skills/23.) Exact Model Confirmation Gate_finalized.md`
**Treatment:** mine-and-fold + light history (mandatory default)

## Key decisions and outcomes

- Pursuit: build the smallest shared canonical gate, integrate all 34
  carriers by boundary, test every resolution and invalidation scenario,
  validate, sync through global-sync, then update durable records and
  finalize when the contract is proven.
- Two completed pursuits (30m 18s total): full implementation, then a
  terminal model-attribution repair after a final integrity read found North
  Star's direct finalize/end/reopen paths dropping `--acting-llm` before
  change-log writing.
- Evidence: ten policy cases, HTML/PDF provenance, protected lookup, 259/259
  North Star checks, 35 local validators, 70 table checks, and 175 global
  validation/parity pairs passed; Prompt 21 and Skills manifest 4 carry
  truthful evidence.
- Reopened once after a terminal state (mode permanently Full to Batch),
  preserving the defective historical row and appending its exact-model
  correction rather than rewriting history.

## What worked and what failed

- What worked: reopening preserved the append-only ledger -- the defective
  row stayed, the correction was appended.
- All DEFINITION OF DONE items ticked with evidence; unticked items appear
  only in the FAILURE conditions section, which is its expected shape.

## Durable knowledge folded into

- [Artifact Integrity Standards](../patterns/artifact-integrity-standards.md)

## Related

- [Exact Model Confirmation Gate For Durable Artifacts](exact-model-confirmation-gate-for-durable-artifacts.md)
- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md)

*Light history provenance page; the full record lives at the source path.*
