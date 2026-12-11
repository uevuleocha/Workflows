---
type: skill
title: Agent Chatrooms
created: 2026-07-16
updated: 2026-11-28
status: historical
tags: [skill, local-master]
sources:
---

**Summary:** Run a structured discussion among independent agents with distinct roles, then synthesize consensus, disagreements, and a recommended decision. Use only when the user explicitly invokes /agent-chatrooms.

## Purpose and use cases

Run a structured discussion among independent agents with distinct roles, then synthesize consensus, disagreements, and a recommended decision. Use only when the user explicitly invokes /agent-chatrooms.

This page represents the complete `Skills/agent-chatrooms/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/agent-chatrooms/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Capability Check** — a defined stage or concern in the skill procedure.
- **Role Selection** — a defined stage or concern in the skill procedure.
- **Configuration** — a defined stage or concern in the skill procedure.
- **Workflow** — a defined stage or concern in the skill procedure.
- **Output** — a defined stage or concern in the skill procedure.
- **Participants** — a defined stage or concern in the skill procedure.
- **Consensus** — a defined stage or concern in the skill procedure.
- **Key Disagreements** — a defined stage or concern in the skill procedure.
- **Recommended Action** — a defined stage or concern in the skill procedure.
- **Unresolved Risks** — a defined stage or concern in the skill procedure.
- **Debate Highlights** — a defined stage or concern in the skill procedure.
- **User Decisions Required** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
- **Edge Cases** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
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
- [html-this](../skills/html-this.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [model-chat](../skills/model-chat.md)
- [pdf-this](../skills/pdf-this.md)
- [stochastic-multi-agent-consensus](../skills/stochastic-multi-agent-consensus.md)
- [subagent-verification-loops](../skills/subagent-verification-loops.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/agent-chatrooms/`](../../Skills/agent-chatrooms/)
- Primary procedure: [SKILL.md](../../Skills/agent-chatrooms/SKILL.md)
- Bundle files represented: 3

## Retirement Note

- Local-master skill `Skills/agent-chatrooms/` was removed from `Skills/`; retained here as historical reference.
