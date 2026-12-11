---
type: operation
title: Universal Workspace Setup and Parity Standards
created: 2026-08-20
updated: 2026-10-29
status: current
tags: [operation, workspace-setup, parity, standards]
sources:
  - "Skills/new-workspace/SKILL.md"
  - "Archive/Live/Documentation/Personal/AI OS & Knowledge Bases/1.) Universal Workspace Standards + Setup & Parity Checklist_Workflows Clone.md"
---

**Summary:** A hub-authored standard defines the compulsory structure, contracts, coordination settings, and safety baseline for every workspace, and turns them into a trackable setup and parity checklist that also applies to existing workspaces.

## Agent Provenance

| Field                  | Value               |
| ---------------------- | ------------------- |
| Content owner          | Uzo                 |
| Original writing agent | Not recorded        |
| Original writing LLM   | Not recorded        |
| Created                | 2026-08-20          |
| Artifact role          | Wiki knowledge page |

## Purpose

The Workflows clone of the hub master document is the canonical
universal-workspace standard for creating, auditing, and updating every
workspace in Uzzy's AI OS. Its scope is deliberately broader than
`CLAUDE.md` or folder structure: any behavior, structure, rule, file,
safety control, or operating convention intended to apply across all
workspaces belongs here, and the document doubles as the checklist used
to establish a new workspace or restore an existing one to parity. The
[workspace-setup](../skills/workspace-setup.md) skill transports this
standard into target workspaces.

## What the standard establishes

Every requirement classifies as one of three kinds, and the distinction
is enforced:

- **Universal** - required in every workspace.
- **Conditional** - required only when the named feature applies
  (Git, hub/nested workspaces, an LLM wiki, `.env`).
- **Workspace-specific** - owned by the target workspace and preserved
  unless it conflicts with a higher-priority instruction.

Key universal requirements (summarized; the source remains
authoritative):

- **Root structure:** `CLAUDE.md` (canonical contract), `AGENTS.md`
  (compatibility wrapper), `README.md`, `Archive\`, `tmp\`, a root
  `.agents\` directory with `.antigravity\`, `.hermes\`, and `.zcode\`
  settings homes, plus root `.codex\settings.local.json` beside the
  harness-owned `config.toml`. Hub-only rules (cosmology, nested-workspace
  discovery, submodules) must not be copied into ordinary workspaces.
- **Settings consistency:** the four platform settings files are
  template-equivalent by platform across all workspaces, never
  byte-for-byte; deviations must be explained in `notes` and never weaken
  `CLAUDE.md`. A hub template change is a fleet-wide coordination pass.
  Secrets are never stored in coordination settings.
- **`CLAUDE.md` content staples:** workspace identity with a verbatim
  hub-alias one-liner, the Workflows-Agents-Tools operating model, the
  voice-to-text glossary with an exact-parity canonical hub list,
  file/numbering/UTF-8/provenance conventions, Markdown table alignment,
  safety and instruction precedence, secret-safe inspection,
  anti-sycophancy, the agent loop, Definition of Done, Glossary and Mode
  footers, a verbatim North Star timing paragraph, skills routing,
  task/plan lifecycle, self-improvement, and a lean layout schema.
- **Verbatim-copy rule:** authoritative supplied instruction text is
  copied exactly; adaptation only where a source expressly permits it,
  and conflicts are surfaced rather than silently rewritten.
- **Durable-artifact provenance:** first-party durable artifacts carry
  the five-row provenance table, append-only change log, and (when
  checkbox-bearing) an empty-by-default Feedback Section. Wiki sync,
  pushes, and submodule bumps are never completion criteria, with a
  carve-out for artifacts whose subject is that work.
- **Wiki pointer:** workspaces with a wiki keep the rulebook at
  `wiki/wiki-schema.md` and carry a pointer in both `CLAUDE.md` and
  `AGENTS.md`; no workspace markers inside `wiki\`.

## Parity checklist

The A-J checklist covers assessment, root structure, `CLAUDE.md`
standards, `AGENTS.md` wrapper parity, platform settings, README and
artifact handling, Git and secret safety, wiki requirements, hub and
nested-workspace requirements, and verification/user handoff. Runs are
classified as full setup, updates required, or already aligned, and
already-satisfied items are reported rather than removed.

Per the source's own Workflows parity status, the 2026-08-04 verdict was
**Existing workspace - Already aligned**, with four provenance-related
checklist items in section F left open at that pass (inference from the
unticked boxes: full five-row provenance, provenance/change-log
placement, Feedback Section presence, and publication-gate wording still
awaited verification).

## Related pages

- [workspace-setup](../skills/workspace-setup.md)
- [global-skill-synchronization](../operations/global-skill-synchronization.md)
- [workspace-repository-architecture](../operations/workspace-repository-architecture.md)
- [prompt-contracts-and-definition-of-done](../patterns/prompt-contracts-and-definition-of-done.md)

## Evidence and status

The source is a current Live documentation clone, synchronized from the
hub master and annotated with Workflows-local execution state. The hub
master itself is outside this workspace's declared source roots and is
described only as the source document describes it.

## Lightweight bootstrap versus parity

[New Workspace](../skills/new-workspace.md) now owns the minimal fresh-folder bootstrap. It requires target/identity confirmation, preserves existing files, creates only the small approved skeleton, and isolates its local Git commit. Full standards parity remains with workspace-setup. The executed bootstrap prompt retains real sidebar-grouping and subsequent hub-coverage checks; Git validation alone does not establish either outcome.

## Bootstrap history

- [new-workspace-skill-execution-42cc698d](../history/new-workspace-skill-execution-42cc698d.md)
- [new-workspace-build-verification-and-release-469a4d85](../history/new-workspace-build-verification-and-release-469a4d85.md)

## Agent Change Log

| Date and Time       | Agent       | Model       | Action  | Scope                 |
| ------------------- | ----------- | ----------- | ------- | --------------------- |
| 2026-10-29-19:36:08 | Codex Agent | GPT 6 Astra | Updated | Bootstrap distinction |
