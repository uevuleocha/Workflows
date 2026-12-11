---
type: history
title: "Wiki Sync Coverage Reconciliation Hardening (Prompt 20)"
created: 2026-08-20
updated: 2026-08-20
status: historical
tags: [history, prompts, wiki-sync]
sources:
  - Archive/Historical/Prompts/Skills/20.) Wiki Sync Coverage Reconciliation Hardening_executed.md
---

# Wiki Sync Coverage Reconciliation Hardening (Prompt 20)

**Date:** 2026-08-13 (executed and finalized same day)
**Source:** `Archive/Historical/Prompts/Skills/20.) Wiki Sync Coverage Reconciliation Hardening_executed.md`
**Treatment:** mine-and-fold + light history (mandatory default)

## Key decisions and outcomes

- An independent evidence review traced a missed hub source (the Paul Lipsky
  prompt bundle, added after the 2026-07-15 full ingest) to an execution
  failure: the 2026-08-12 skill already required complete enumeration, but the
  hub sync's three-batch 15-source manifest never reconciled eligible sources
  against wiki provenance.
- Verdict delivered: agree, with a design adjustment requiring machine-readable
  schema identity/provenance rules and scope claims more precise than a binary
  full-root/named-source flag.
- The hardening added `workspace-full`, `root-full`, and `named-source` scope
  semantics, a mandatory pre-confirmation reconciliation gate, a post-synthesis
  gate against over-broad status claims, the schema-driven
  `scripts/reconcile_wiki_sources.py` helper, a versioned coverage-reconciliation
  contract reference, and 16 deterministic regressions.
- Synchronized to all five platforms with validation and recursive byte parity.

## What worked and what failed

- What worked: independent verification forced a scope correction (Feedback 4)
  after Feedback 3 wrongly demanded a Workflows schema migration inside prompt
  verification; the append-only feedback mechanism absorbed the correction.
- Failure lesson: a skill requiring complete enumeration is not the same as a
  deterministic gate that fails on unexplained omissions -- prose compliance can
  still miss sources added after the last full sync.

## Durable knowledge folded into

- [Wiki Setup and Maintenance](../operations/wiki-setup-and-maintenance.md)
  (coverage reconciliation gate and scope semantics)

## Related

- [Wiki-Sync Historical Default Mandate](wiki-sync-and-wiki-this-historical-default-mandate-and-five-platform-s-6da56ee8.md)
- [Prompt 20 Finalization and Exact Model Confirmation Gate](prompt-20-finalization-and-exact-model-confirmation-gate.md)

*Light history provenance page; the full record lives at the source path.*
