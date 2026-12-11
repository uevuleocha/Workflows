---
type: skill
title: Delegate This
created: 2026-07-16
updated: 2026-12-11
status: current
tags: [skill, local-master]
sources:
  - "Archive/Live/Documentation/Personal/Skills/3.) Delegate-This Retired References.md"
  - "Skills/delegate-this/agents/openai.yaml"
  - "Skills/delegate-this/README.md"
  - "Skills/delegate-this/references/assignment-packet-template.md"
  - "Skills/delegate-this/references/mode-a-delegation-template.md"
  - "Skills/delegate-this/references/routing-and-cost-policy.md"
  - "Skills/delegate-this/SKILL.md"
---

**Summary:** Orchestrate and route a substantial objective, plan, task, build, or backlog across multiple agents. Resolves an execution workspace, then creates the whole delegation artifact family (parent, delegation, mini artifacts, session-summary/return-report family) inside it using lowercase child numbering (N.), Na.), Nb.) ...). Mode A writes a durable cross-platform delegation record with one self-contained assignment packet per platform (Claude Code, Codex, zCode, Hermes, Antigravity); Mode B directly coordinates native in-platform subagents. Supports serial, parallel, and mixed execution waves, one-editor-per-file ownership, centrally reserved child prefixes, mandatory return reports with append-only feedback ledgers, per-packet checkpoint policy, provider-neutral Hermes routing, and cost and trust constraints. Use when the user invokes /delegate-this, delegate-this, delegate this, help me delegate this, split this between agents, or clear equivalents asking for this named delegation workflow.

## Purpose and use cases

Orchestrate and route a substantial objective, plan, task, build, or backlog across multiple agents. Resolves an execution workspace, then creates the whole delegation artifact family (parent, delegation, mini artifacts, session-summary/return-report family) inside it using lowercase child numbering (N.), Na.), Nb.) ...). Mode A writes a durable cross-platform delegation record with one self-contained assignment packet per platform (Claude Code, Codex, zCode, Hermes, Antigravity); Mode B directly coordinates native in-platform subagents. Supports serial, parallel, and mixed execution waves, one-editor-per-file ownership, centrally reserved child prefixes, mandatory return reports with append-only feedback ledgers, per-packet checkpoint policy, provider-neutral Hermes routing, and cost and trust constraints. Use when the user invokes /delegate-this, delegate-this, delegate this, help me delegate this, split this between agents, or clear equivalents asking for this named delegation workflow.

This page represents the complete `Skills/delegate-this/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/delegate-this/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **UTF-8 Rule** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **The Compulsory Parent Rule (Mode A only)** — a defined stage or concern in the skill procedure.
- **The Execution Workspace** — a defined stage or concern in the skill procedure.
- **Artifact Family and Lowercase Child Numbering** — a defined stage or concern in the skill procedure.
- **Modes** — a defined stage or concern in the skill procedure.
- **Delegation Record — Location and Lifecycle** — a defined stage or concern in the skill procedure.
- **Main Plans, Main Tasks, and Mini Artifacts** — a defined stage or concern in the skill procedure.
- **Delegated Return Reports** — a defined stage or concern in the skill procedure.
- **Delegation Ledger** — a defined stage or concern in the skill procedure.
- **Checkpoint Policy (every packet)** — a defined stage or concern in the skill procedure.
- **Centralized Synchronization (multi-agent skill work)** — a defined stage or concern in the skill procedure.
- **Provider-Neutral Hermes Routing** — a defined stage or concern in the skill procedure.
- **Assignment Packets** — a defined stage or concern in the skill procedure.
- **Assignment Overview** — a defined stage or concern in the skill procedure.
- **Supported Platforms and Run-Time Authorization** — a defined stage or concern in the skill procedure.
- **Delegation Hierarchy** — a defined stage or concern in the skill procedure.
- **Serial, Parallel, and Mixed Execution** — a defined stage or concern in the skill procedure.
- **Ownership, Review, and Integration Safety** — a defined stage or concern in the skill procedure.
- **Backlog Reconciliation** — a defined stage or concern in the skill procedure.
- **Required Intake** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
- **Checklist Tick Discipline** — a defined stage or concern in the skill procedure.
- **No Invented Sync Constraints** — a defined stage or concern in the skill procedure.
- **Non-Blocking Wiki And Git Items** — a defined stage or concern in the skill procedure.
- **In-Pass And Deferred Real-World Verification** — classifies every verification
  item before saving or finalizing: in-pass evidence the executing agent can safely
  produce now stays blocking, while genuine later-use items move to a separate
  non-blocking `## Deferred Real-World Verification` checklist with a stated future
  trigger and required evidence.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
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
  session (README.md, Exact model dependency)
- [finalize-delegation](../skills/finalize-delegation.md)
- [finalize-plan](../skills/finalize-plan.md)
- [finalize-task](../skills/finalize-task.md)
- [global-sync](../skills/global-sync.md)
- [html-this](../skills/html-this.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [pdf-this](../skills/pdf-this.md)
- [plan-this](../skills/plan-this.md)
- [session-summary](../skills/session-summary.md)
- [task-this](../skills/task-this.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## OpenBot mode

Inside OpenBot the platform pair is **OpenBot Chain** (the default in OpenBot) and **OpenBot Project**, each a separate mode. Routes come from the OpenBot Agent Roster doc, handoffs still require Uzo's sign-off, and the publish/stage loop matches Buzz Chain.

## Bundle provenance

- Canonical bundle: [`Skills/delegate-this/`](../../Skills/delegate-this/)
- Primary procedure: [SKILL.md](../../Skills/delegate-this/SKILL.md)
- Bundle files represented: 6
