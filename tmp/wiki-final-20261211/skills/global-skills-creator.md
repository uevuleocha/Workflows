---
type: skill
title: Global Skills Creator
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/global-skills-creator/agents/openai.yaml"
  - "Skills/global-skills-creator/README.md"
  - "Skills/global-skills-creator/SKILL.md"
---

**Summary:** Guided creation of reusable skills from a local master, with user questions, prompt/style collection, a proposed design checkpoint, and then optional sync across Codex, Claude, Antigravity, Hermes, and zCode global skill or workflow locations. Use when the user asks to create, design, promote, validate, or globally install a reusable skill and should be consulted before files are written.

## Purpose and use cases

Guided creation of reusable skills from a local master, with user questions, prompt/style collection, a proposed design checkpoint, and then optional sync across Codex, Claude, Antigravity, Hermes, and zCode global skill or workflow locations. Use when the user asks to create, design, promote, validate, or globally install a reusable skill and should be consulted before files are written.

This page represents the complete `Skills/global-skills-creator/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/global-skills-creator/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Global Sync Integration (Mandatory)** — a defined stage or concern in the skill procedure.
- **Project Contract** — a defined stage or concern in the skill procedure.
- **UTF-8 Rule** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Guided Design Rule** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Default Path Stack** — a defined stage or concern in the skill procedure.
- **Path Handling** — a defined stage or concern in the skill procedure.
- **Creation Workflow** — a defined stage or concern in the skill procedure.
- **Permission Behavior** — a defined stage or concern in the skill procedure.
- **Sync Rules** — a defined stage or concern in the skill procedure.
- **Validation Rules** — a defined stage or concern in the skill procedure.
- **Skill Writing Guidelines** — a defined stage or concern in the skill procedure.
- **Final Status Format** — a defined stage or concern in the skill procedure.
- **Checklist Tick Discipline** — a defined stage or concern in the skill procedure.
- **No Invented Sync Constraints** — a defined stage or concern in the skill procedure.
- **Non-Blocking Wiki And Git Items** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Required Exact-Model Confirmation Gate** — every new or materially updated
  model-writing skill must be classified as direct, delegated, governance, or
  exempt; direct and delegated carriers embed the canonical caller block from
  `exact-model-confirmation-gate` byte-for-byte and name the gate in their README,
  and the gate itself ships with any dependent skill instead of duplicated session
  caches.
- **In-Pass And Deferred Real-World Verification** — classifies every verification
  item before saving or finalizing: in-pass evidence stays blocking, while genuine
  later-use items live in a separate non-blocking `## Deferred Real-World
  Verification` checklist with a stated future trigger and required evidence.
- **Exact Model Attribution** — before the first first-party durable-artifact write
  in a stable session the skill now invokes `exact-model-confirmation-gate`, reuses
  the verified identity for the rest of that stable session, and fails closed if
  the gate is unavailable rather than guessing a model identity.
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

- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) -
  required before the first model-attributed durable-artifact write in each stable
  session, and mandated for every dependent model-writing skill it creates
  (README.md, Exact model dependency)
- [global-sync](../skills/global-sync.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

Generated skills now carry four canonical artifact-integrity rules (Checklist Tick
Discipline; In-Pass And Deferred Real-World Verification; No Invented Sync
Constraints; Non-Blocking Wiki And Git Items), and model-writing carriers must pass
the gate's shared deterministic suite and carrier validator (README.md and
SKILL.md, Validation Rules).

## Bundle provenance

- Canonical bundle: [`Skills/global-skills-creator/`](../../Skills/global-skills-creator/)
- Primary procedure: [SKILL.md](../../Skills/global-skills-creator/SKILL.md)
- Bundle files represented: 3
