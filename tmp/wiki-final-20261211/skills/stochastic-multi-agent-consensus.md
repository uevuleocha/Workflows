---
type: skill
title: Stochastic Multi Agent Consensus
created: 2026-07-16
updated: 2026-11-28
status: historical
tags: [skill, local-master]
sources:
---

**Summary:** Poll independent agents with controlled framing variations, aggregate their structured answers, and report consensus, divergence, uncertainty, and outliers. Use only when the user explicitly invokes /stochastic-multi-agent-consensus.

## Purpose and use cases

Poll independent agents with controlled framing variations, aggregate their structured answers, and report consensus, divergence, uncertainty, and outliers. Use only when the user explicitly invokes /stochastic-multi-agent-consensus.

This page represents the complete `Skills/stochastic-multi-agent-consensus/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/stochastic-multi-agent-consensus/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Configuration** — a defined stage or concern in the skill procedure.
- **Capability Check** — a defined stage or concern in the skill procedure.
- **Workflow** — a defined stage or concern in the skill procedure.
- **Output** — a defined stage or concern in the skill procedure.
- **Consensus** — a defined stage or concern in the skill procedure.
- **Divergences** — a defined stage or concern in the skill procedure.
- **Minority And Outliers** — a defined stage or concern in the skill procedure.
- **Aggregated Results** — a defined stage or concern in the skill procedure.
- **Confidence And Variance** — a defined stage or concern in the skill procedure.
- **Shared Assumptions** — a defined stage or concern in the skill procedure.
- **Evidence Gaps** — a defined stage or concern in the skill procedure.
- **Individual Response Summary** — a defined stage or concern in the skill procedure.
- **Recommended Interpretation** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
- **Edge Cases** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — now requires [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) before the first model-attributed durable-artifact write of a stable session; reuses the gate's verified identity for later writes, asks the user once when runtime evidence cannot establish the model, fails closed when the gate is unavailable, and never rewrites historical provenance or change-log rows.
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

- [agent-chatrooms](../skills/agent-chatrooms.md)
- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md)
- [html-this](../skills/html-this.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [model-chat](../skills/model-chat.md)
- [pdf-this](../skills/pdf-this.md)
- [subagent-verification-loops](../skills/subagent-verification-loops.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/stochastic-multi-agent-consensus/`](../../Skills/stochastic-multi-agent-consensus/)
- Primary procedure: [SKILL.md](../../Skills/stochastic-multi-agent-consensus/SKILL.md)
- Bundle files represented: 3

## Retirement Note

- Local-master skill `Skills/stochastic-multi-agent-consensus/` was removed from `Skills/`; retained here as historical reference.
