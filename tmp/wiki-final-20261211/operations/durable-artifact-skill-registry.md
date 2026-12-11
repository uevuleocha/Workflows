---
type: operation
title: Durable Artifact Skill Registry
created: 2026-08-20
updated: 2026-12-11
status: current
tags: [operation, skills, verification, registry]
sources:
  - "Archive/Live/Documentation/Personal/Skills/1.) Durable Artifact Skill Registry.md"
---

**Summary:** A maintained registry records which of the 71 local-master skills create, edit, orchestrate, or govern durable artifacts, and which of them must split blocking In-Pass Verification from non-blocking Deferred Real-World Verification.

## Agent Provenance

| Field                  | Value               |
| ---------------------- | ------------------- |
| Content owner          | Uzo                 |
| Original writing agent | Not recorded        |
| Original writing LLM   | Not recorded        |
| Created                | 2026-08-20          |
| Artifact role          | Wiki knowledge page |


## Purpose

The registry is the Workflows inventory of local-master skills that
create, materially edit, move, convert, orchestrate, or govern
first-party durable artifacts, plus a maintenance checkpoint for the
next audit. It exists so verification obligations can be traced to the
specific skills that carry them, instead of being inferred from folder
scans.

## Audit snapshot (2026-12-10)

| Measure                                | Count |
| -------------------------------------- | ----- |
| Local-master skill folders w/ SKILL.md | 71    |
| Durable-artifact workflow participants | 43    |
| Embedded / creator-governance skills   | 3     |
| In-Pass / Deferred rule carriers       | 16    |

The initial audit reconciled older Skills manifests (55-57 skills) against 65
local masters; later updates brought the count to 67. The 2026-08-20 count includes `github-sync`,
which coordinates Git workflows but does not create or materially edit
a first-party durable artifact. The participant list spans direct writers
(`doc-this`, `idea-this`, `plan-this`, `wiki-sync`, ...), delegated
migration-manifest writers (the four `*-workspace-chat-migration`
skills), finalizers (`finalize-plan`, `finalize-task`, ...), converters
(`html-this`, `pdf-this`), orchestration/transport
(`finalize-session`, `workspace-setup`), and editors like
`verify-this`. `Tier rule = Yes` marks the 16 skills that directly
author, verify, or finalize completion checklists and therefore carry
the In-Pass/Deferred split.

Three non-writer skills are listed for governance: `prompt-contracts`
(shapes the embedded completion contract) and
`global-skills-creator` / `global-skills-creator-auto` (require the
rule in future applicable skills). The full per-skill table lives in
the source; it is not reproduced here.

## Verification classification rule

- **In-Pass Verification** - evidence the executing agent can safely
  produce during the current pass (deterministic tests, fixtures,
  simulations, mocks). These remain blocking completion criteria.
- **Deferred Real-World Verification** - evidence that genuinely
  requires later live use, elapsed time, adoption, or an external
  event. It belongs in a separate `## Deferred Real-World Verification`
  checklist, states the future trigger and required evidence, may stay
  unticked, and never blocks finalization.

Moving a safely testable item into the deferred section to claim
completion is prohibited, and the deferred section is omitted when no
genuine deferred item exists.

## Maintenance

At the next audit, count `Skills/` child folders containing
`SKILL.md` and compare against 71: reconcile additions (audit each for
durable-artifact involvement), removals, and renames, and refresh the
43/3/16 tallies. The count is a drift signal, not proof by itself,
since one added and one removed skill can leave it unchanged.

## Related pages

- [prompt-contracts-and-definition-of-done](../patterns/prompt-contracts-and-definition-of-done.md)
- [evidence-first-verification](../patterns/evidence-first-verification.md)
- [artifact-lifecycle](../patterns/artifact-lifecycle.md)
- [skill-creation-and-adoption](../operations/skill-creation-and-adoption.md)
- [skill-maintenance-history](../operations/skill-maintenance-history.md)

## Evidence and status

The source is a current Live registry created 2026-08-19 and updated
2026-10-17. Skill pages
under [wiki/skills](../skills/) remain the canonical per-skill
knowledge; this page records what the registry establishes and how it
is maintained.

## Current source update

The December 10 refresh records 71 skills and 43 participants. `new-workspace` is exempt from durable-artifact authorship because it creates operational bootstrap files; Two skills were renamed on 2026-12-09 (`buzz-agent-manager` to `team-agent-manager`, `buzz-channel-description` to `team-channel-setup`) and each gained an OpenBot mode; `team-agent-manager` keeps the direct-participant role, `team-channel-setup` stays a non-participant. The old local and platform folders were deleted on Uzo's approval, and `everyday-people`, `ecosystem-parameter-save`, and the two renamed skills bring the counts to 71 masters, 43 participants, 3 governance skills, and 16 verification carriers. ([source](<../../Archive/Live/Documentation/Personal/Skills/1.) Durable Artifact Skill Registry.md>)).

## Agent Change Log

| Date and Time       | Agent       | Model       | Action  | Scope                  |
| ------------------- | ----------- | ----------- | ------- | ---------------------- |
| 2026-09-25-20:41:11 | Codex Agent | GPT 6 Sol   | Updated | durable-artifact-skill |
| 2026-10-29-19:36:08 | Codex Agent | GPT 6 Astra | Updated | 67-skill registry      |
| 2026-12-11-04:52:00 | Hermes Agent | deepseek-flash | Updated | 71 masters, renames, OpenBot |
