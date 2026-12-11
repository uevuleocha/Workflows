---
type: history
title: "Exact Model Confirmation Gate For Durable Artifacts (Prompt 21)"
created: 2026-08-20
updated: 2026-08-20
status: historical
tags: [history, prompts, provenance]
sources:
  - Archive/Historical/Prompts/Skills/21.) Exact Model Confirmation Gate For Durable Artifacts_executed.md
---

# Exact Model Confirmation Gate For Durable Artifacts (Prompt 21)

**Date:** 2026-08-13 (executed and finalized same day)
**Source:** `Archive/Historical/Prompts/Skills/21.) Exact Model Confirmation Gate For Durable Artifacts_executed.md`
**Treatment:** mine-and-fold + light history (mandatory default)

## Key decisions and outcomes

- Established a pre-first-write confirmation gate for exact-model attribution:
  resolve the exact model from authoritative current runtime/session metadata,
  otherwise ask the user once before the first durable-artifact write.
- The confirmed identity is a session-scoped cache: reused for the stable
  session, invalidated prospectively when model, agent, task/thread, or
  execution environment changes; history is never rewritten.
- Reasoning effort, provider, service tier, model family, and agent label are
  never substitutes for exact model identity (e.g. `Medium` is not part of
  `GPT-5.6 Sol`). `Not recorded` remains only the honest unattended fallback.
- Sensitive-file discovery is refused by default; any unavoidable file-backed
  lookup is field-minimized under `tread-lightly`, with no blanket
  `tread-lightly` dependency across artifact skills.
- Implementation: the shared [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md)
  skill plus 34 byte-identical canonical caller blocks; ten-case policy suite;
  175 global copies validated with recursive byte parity.
- A final integrity read caught North Star dropping `--acting-llm` on its
  direct finalize/end/reopen paths; repaired and re-synchronized.

## What worked and what failed

- What worked: centralizing one canonical rule instead of 34 divergent copies;
  independent verification returned READY with the 35-skill count confirmed.
- Failure avoided by design: silent `Not recorded` in an interactive session
  where one user question could resolve the identity.

## Durable knowledge folded into

- [Artifact Integrity Standards](../patterns/artifact-integrity-standards.md)
  (standard 1 evolution)

## Related

- [Exact Model Confirmation Gate North Star](exact-model-confirmation-gate-north-star.md)
- [Exact Model Confirmation Gate Rollout and Prompt 21 Finalization](exact-model-confirmation-gate-rollout-and-prompt-21-finalization.md)
- [Exact Model Confirmation Gate Skill Coverage Manifest](exact-model-confirmation-gate-skill-coverage-manifest.md)

*Light history provenance page; the full record lives at the source path.*
