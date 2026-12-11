---
type: skill
title: Ltney
created: 2026-07-16
updated: 2026-08-12
status: current
tags: [skill, local-master]
sources:
  - "Skills/ltney/agents/openai.yaml"
  - "Skills/ltney/README.md"
  - "Skills/ltney/SKILL.md"
---

**Summary:** Enter LTNEY mode, meaning LETS TALK NO EXECUTIONS YET. Use when the user explicitly invokes /ltney, $ltney, LTNEY, LETS TALK NO EXECUTIONS YET, or asks to answer questions and stand by without mutating commands, creating files, editing files, generating product-code snippets, running validation/build/test workflows, or making workspace changes. Reading and inspecting files is never blocked unless the user explicitly says so, including transitive reads of files referenced inside other user-provided files. When combined with another explicitly invoked skill, perform that skill under LTNEY's diligent/no-execution discipline unless green-light supersedes LTNEY for a named task.

## Purpose and use cases

Enter LTNEY mode, meaning LETS TALK NO EXECUTIONS YET. Use when the user explicitly invokes /ltney, $ltney, LTNEY, LETS TALK NO EXECUTIONS YET, or asks to answer questions and stand by without mutating commands, creating files, editing files, generating product-code snippets, running validation/build/test workflows, or making workspace changes. Reading and inspecting files is never blocked unless the user explicitly says so, including transitive reads of files referenced inside other user-provided files. When combined with another explicitly invoked skill, perform that skill under LTNEY's diligent/no-execution discipline unless green-light supersedes LTNEY for a named task.

This page represents the complete `Skills/ltney/` bundle as one canonical skill. It is a
navigation and synthesis layer; the local-master files remain authoritative.

## Invocation and selection

Use this skill when the request matches the invocation signals and scope declared
in [SKILL.md](../../Skills/ltney/SKILL.md). Exact trigger wording and
edge cases remain in that source.

## Core workflow

- **Project Contract** — a defined stage or concern in the skill procedure.
- **UTF-8 Rule** — a defined stage or concern in the skill procedure.
- **Invocation** — a defined stage or concern in the skill procedure.
- **Reading And Inspection Are Never Blocked** — a defined stage or concern in the skill procedure.
- **LTNEY And Green-Light** — a defined stage or concern in the skill procedure.
- **LTNEY Mode Contract** — a defined stage or concern in the skill procedure.
- **LTNEY Behavioral Contract** — a defined stage or concern in the skill procedure.
- **Allowed Output** — a defined stage or concern in the skill procedure.
- **Forbidden Output** — a defined stage or concern in the skill procedure.
- **Diligence Rule** — a defined stage or concern in the skill procedure.
- **Relationship To Other Skills** — a defined stage or concern in the skill procedure.
- **Standby Behavior** — a defined stage or concern in the skill procedure.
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

- [green-light](../skills/green-light.md)

## Platform considerations

- Platform-neutral unless the local master states otherwise.

## Validation and failure conditions

Use the validation and failure-condition sections in the local master. Completion
requires evidence appropriate to the skill rather than a plausible-looking output.

## Bundle provenance

- Canonical bundle: [`Skills/ltney/`](../../Skills/ltney/)
- Primary procedure: [SKILL.md](../../Skills/ltney/SKILL.md)
- Bundle files represented: 3
