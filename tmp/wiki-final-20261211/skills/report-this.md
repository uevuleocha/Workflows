---
type: skill
title: Report This
created: 2026-07-16
updated: 2026-08-20
status: current
tags: [skill, local-master]
sources:
  - "Skills/report-this/agents/openai.yaml"
  - "Skills/report-this/README.md"
  - "Skills/report-this/references/dismissible-footer.md"
  - "Skills/report-this/references/mode-a-template.md"
  - "Skills/report-this/references/mode-b-template.md"
  - "Skills/report-this/SKILL.md"
---

**Summary:** "Create, update, reopen, or stage durable reports in two modes, including evidence-first issue reports and source-backed analytical reports. Saves pending reports with permanent numbering and a dismissible lifecycle footer, and can produce send-ready, stripped copies for external delivery. Use when the user invokes /report-this, asks to report a bug, asks for a durable report on a subject, or asks for send-ready, clean, or stripped copies of existing reports."

## Purpose and use cases

"Create, update, reopen, or stage durable reports in two modes, including evidence-first issue reports and source-backed analytical reports. Saves pending reports with permanent numbering and a dismissible lifecycle footer, and can produce send-ready, stripped copies for external delivery. Use when the user invokes /report-this, asks to report a bug, asks for a durable report on a subject, or asks for send-ready, clean, or stripped copies of existing reports."

This page represents the complete `Skills/report-this/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/report-this/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Two Report Modes** — a defined stage or concern in the skill procedure.
- **Required Inputs** — a defined stage or concern in the skill procedure.
- **Create, Update, Or Reopen** — a defined stage or concern in the skill procedure.
- **Send-Ready Staging** — a defined stage or concern in the skill procedure.
- **Location And Permanent Numbering** — a defined stage or concern in the skill procedure.
- **Mode A Body** — a defined stage or concern in the skill procedure.
- **Mode B Body** — a defined stage or concern in the skill procedure.
- **Contract And Effort Controls** — a defined stage or concern in the skill procedure.
- **Dismissible Footer** — a defined stage or concern in the skill procedure.
- **Workflow** — a defined stage or concern in the skill procedure.
- **Boundaries** — a defined stage or concern in the skill procedure.
- **Agent Provenance For Durable Artifacts** — a defined stage or concern in the skill procedure.
- **Durable Artifact Format Handling** — a defined stage or concern in the skill procedure.
- **Deterministic Markdown Table Aligner Integration** — a defined stage or concern in the skill procedure.
- **Markdown Table Alignment** — a defined stage or concern in the skill procedure.
- **Feedback Section** — a defined stage or concern in the skill procedure.
- **Exact Model Attribution** — now requires [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) before the first model-attributed durable-artifact write of a stable session; reuses the gate's verified identity for later writes, asks the user once when runtime evidence cannot establish the model, fails closed when the gate is unavailable, and never rewrites historical provenance or change-log rows.
- **Validation** — a defined stage or concern in the skill procedure.

Footer and staging behavior changed on 2026-08-20. The dismissible
footer is now strictly the final block of every report, with the required
trailing order: report body, `## Feedback Section`, `## Agent Change Log`,
then the footer. External delivery now cuts everything from
`## Feedback Section` to the end of the file, which removes the feedback
entries, change log, and footer in one clean cut. Send-ready staging also
strips the `## Feedback Section` and its entries, and the Prompt Contract
workspace-only section sits above `## Feedback Section` rather than above
the footer.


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

- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md)
- [finalize-report](../skills/finalize-report.md)
- [html-this](../skills/html-this.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [pdf-this](../skills/pdf-this.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/report-this/`](../../Skills/report-this/)
- Primary procedure: [SKILL.md](../../Skills/report-this/SKILL.md)
- Bundle files represented: 6
