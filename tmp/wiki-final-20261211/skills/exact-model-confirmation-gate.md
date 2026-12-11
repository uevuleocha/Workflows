---
type: skill
title: Exact Model Confirmation Gate
created: 2026-08-20
updated: 2026-12-11
status: current
tags: [skill, local-master, provenance, gate]
sources:
  - "Skills/exact-model-confirmation-gate/SKILL.md"
  - "Skills/exact-model-confirmation-gate/README.md"
  - "Skills/exact-model-confirmation-gate/references/canonical-caller-block.md"
  - "Skills/exact-model-confirmation-gate/scripts/test_model_gate_policy.py"
  - "Skills/exact-model-confirmation-gate/scripts/validate_carriers.py"
  - "Skills/exact-model-confirmation-gate/agents/openai.yaml"
---

**Summary:** Resolve and cache the exact current model identity once per stable session before a first-party durable-artifact write, block once for user confirmation when authoritative session evidence is unavailable, invalidate prospectively on context change, and guard any unavoidable file-backed lookup with tread-lightly.

## Purpose and use cases

Establish one truthful exact-model identity before the first model-attributed write to a first-party durable artifact, reuse it throughout an unchanged session, and re-resolve only when the model context changes ([SKILL.md](../../Skills/exact-model-confirmation-gate/SKILL.md)). The gate owns model resolution and session-cache behavior; the calling artifact skill retains content, provenance placement, history, lifecycle, and write ownership. It exists because agents guess their own model confidently wrong, and family/provider/agent labels are not exact identities.

This page represents the complete `Skills/exact-model-confirmation-gate/` bundle as one canonical skill; the local-master files remain authoritative.

## Invocation and selection

Invoked by durable-artifact skills before their first current-session artifact write, before any new `Original writing LLM` or Agent Change Log `Model` value, or when the model context changes. Direct triggers include `/exact-model-confirmation-gate` and clear equivalents ([SKILL.md](../../Skills/exact-model-confirmation-gate/SKILL.md)).

## Core workflow

- A **stable session** is the unchanged combination of exact model context, acting agent family, current task or thread, and execution environment. The cached identity lives only in current session context - never a file, hidden cache, or workspace record.
- Gate steps: (1) return an existing stable-session result unchanged; (2) otherwise inspect only authoritative current runtime/session metadata - a model catalog, provider label, agent name, remembered value, or configured default is not valid evidence; (3) cache and return a full identity from authoritative evidence; (4) else stop the pending write and ask the user once: "What exact model is running this chat?"; (5) if unresolvable, return `Not recorded` as the honest fallback.
- Returns the identity plus a source category: `authoritative session`, `user confirmed`, `protected current-session lookup`, or `unresolved fallback`.
- **Exact identity rules**: accept full identities (for example `GPT-5.6 Sol`, `Claude Opus 5`); reject family-only, provider-only, agent labels, and reasoning-effort or service-tier labels.
- **Invalidation** is prospective: on a reported or evidenced model change, agent change, task/thread change, or environment change. Never rewrite earlier provenance or change-log rows.
- **Sensitive lookup boundary**: no rummaging through configuration, environment, credential stores, logs, or transcripts by default - a configured model is not proof of the runtime model. Only when a platform genuinely requires a file-backed lookup, invoke `tread-lightly`, request exactly one model field, never expose surrounding contents, and reject results not tied authoritatively to the current session. Callers do not gain a blanket `tread-lightly` dependency.
- **Caller contract**: callers invoke the gate before the first write, stop while it waits for confirmation, reuse the result in the stable session, keep agent family and model separate, preserve history, and fail closed if the gate is unavailable. Copying or global synchronization is transport, not a new authorship event.

## Inputs and outputs

Inputs: current session context and platform-supplied runtime metadata, or one user answer. Output: the exact model identity plus source category, or `Not recorded` ([SKILL.md](../../Skills/exact-model-confirmation-gate/SKILL.md)).

## Safety boundaries and approval gates

The gate narrows model discovery and never authorizes a durable-artifact write the caller could not otherwise perform. It never substitutes an agent label for the model, never asks repeatedly in an unchanged session, never persists a cross-session cache, and never rewrites historical attribution ([SKILL.md](../../Skills/exact-model-confirmation-gate/SKILL.md)).

## Dependencies and related skills

- [tread-lightly](../skills/tread-lightly.md) - required only on the rare field-minimized sensitive lookup branch ([README.md](../../Skills/exact-model-confirmation-gate/README.md))
- [global-skills-creator](../skills/global-skills-creator.md) and [global-skills-creator-auto](../skills/global-skills-creator-auto.md) - enforce adoption by future model-writing skills ([README.md](../../Skills/exact-model-confirmation-gate/README.md))
- Carrier skills carrying the canonical caller block include [github-file-this](../skills/github-file-this.md), [github-involvement](../skills/github-involvement.md), and [terminology-this](../skills/terminology-this.md)

## Platform considerations

Platform-neutral in design; the authoritative-evidence sources differ per platform, which is why only current-session metadata counts (inference). Ties into the workspace's provenance discipline described in [artifact-integrity-standards](../patterns/artifact-integrity-standards.md) and [evidence-first-verification](../patterns/evidence-first-verification.md).

## Validation and failure conditions

Deterministic validation runs `python -X utf8 scripts/test_model_gate_policy.py` and `python -X utf8 scripts/validate_carriers.py --workspace-root <Workflows-root>`; both must exit 0 ([SKILL.md](../../Skills/exact-model-confirmation-gate/SKILL.md)). The carrier validator confirms every expected carrier uses the byte-identical canonical caller block from `references/canonical-caller-block.md` and names the dependency. Failure conditions include: inferring an identity from an agent/provider/family/effort/catalog/default, repeated asking in a stable session, a persisted cross-session cache, exposure of more than one protected field, or rewritten historical attribution. Callers fail closed when the gate is unavailable and no verified result exists.

## OpenBot mode

Inside OpenBot, the fallback evidence is the agent's own record read with `openbot.read_agent` and no agent ID -- only its model is kept. A set `usageLimitReturn` means a backup model, so it is not evidence; a missing or family-only model still asks the user.

## Bundle provenance

- Canonical bundle: [`Skills/exact-model-confirmation-gate/`](../../Skills/exact-model-confirmation-gate/)
- Primary procedure: [SKILL.md](../../Skills/exact-model-confirmation-gate/SKILL.md)
- Bundle files represented: 6
