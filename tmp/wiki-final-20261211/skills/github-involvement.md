---
type: skill
title: GitHub Involvement
created: 2026-08-20
updated: 2026-08-20
status: current
tags: [skill, local-master, github, tracking]
sources:
  - "Skills/github-involvement/SKILL.md"
  - "Skills/github-involvement/README.md"
  - "Skills/github-involvement/agents/openai.yaml"
---

**Summary:** Own the workspace GitHub Involvements document after creation - check tracked items (active and passive) for updates, report what changed since the last check, move closed items to the Done section, and run a bounded retroactive sweep for involvements predating the system; it never files anything.

## Purpose and use cases

Publication belongs to `github-file-this`; this skill is the document's after-creation owner. The two skills read and write the same document, but only this skill may touch the Done section, and only `github-file-this` publishes ([SKILL.md](../../Skills/github-involvement/SKILL.md)).

This page represents the complete `Skills/github-involvement/` bundle as one canonical skill; the local-master files remain authoritative.

## Invocation and selection

Direct triggers: `/github-involvement`, `$github-involvement`, "check my GitHub involvements", "sync the involvements list", "mark an involvement done", "sweep GitHub history into the document", and clear equivalents. Filing, commenting, or tracking requests are out of scope and route to `github-file-this` ([SKILL.md](../../Skills/github-involvement/SKILL.md)).

## Core workflow

- Resolve inputs: the workspace (from the channel description or working context), the specific entry for a closure (section and ordinal, or full URL), and for a sweep the GitHub account (`@me` by default). Never invent a repository, number, or URL.
- **Check for updates**: for each open entry, active or passive, query GitHub (`gh issue view` / `gh pr view` with `--json`) for new comments, status changes, merges, or closures; compare against the recorded state; do not re-check Done items unless told to. Every entry actually checked in the run - changed or not - is re-stamped with the run's clock time in ` --- YYYY-MM-DD-HH:mm:ss` form; scoped checks re-stamp only the named entries, leaving every other open entry's timestamp honestly untouched, while whole-document checks re-stamp all open entries; pre-field entries simply gain their first timestamp.
- **Report what changed**: only deltas since the last check, each with its entry reference and full URL; say plainly when nothing changed.
- **Move to Done**: on evidence of closure or merge - or the user's declaration, for a discussion - move the row into the Done section preserving its section ordinal, real GitHub number, and last-checked timestamp (now frozen, since Done is never re-checked), using Done's own finalization-order sequence. Discussions move to Done only when the user says so; never infer from staleness.
- **Retroactive sweep**: populate from history via global searches - `gh search issues --author @me`, `gh search issues --commenter @me`, `gh search prs --author @me`; sweep finds are `active` and carry a last-checked timestamp stamped at sweep time, because the sweep observes each find's state while enumerating it. Coverage is deliberately partial: active involvements only; passive items are never retroactive, and discussions are not recoverable through these searches (weak CLI support). State these limits plainly rather than implying completeness.

## Inputs and outputs

Inputs: the workspace, the entry to close (when applicable), and the sweep account. Outputs: a change report, updated document entries, rows moved to Done, and sweep-appended `active` entries ([SKILL.md](../../Skills/github-involvement/SKILL.md)).

## Safety boundaries and approval gates

Never file, comment, or publish anything; never move a row to Done without closure evidence or the user's declaration; never renumber entries or conflate the section ordinal with the real GitHub number; never emit a bare `#NNNN`; never imply the sweep recovered discussions or passive items; never hardcode the document's `N` number; and never backfill an invented last-checked timestamp or write one with a zone suffix ([SKILL.md](../../Skills/github-involvement/SKILL.md)). Like the filing skill, it carries the canonical `exact-model-confirmation-gate` caller block before delegated model-attributed document writes, failing closed when the gate is unavailable. The document itself lives at `Archive/Live/Documentation/Personal/GitHub/N.) GitHub Involvements.md`, created by `doc-this` with five fixed sections (Issues - Bugs, Issues - Enhancements, Discussions, Pull Requests, Done), per-section numbering restarting at 1, Done last in finalization order, and every entry carrying both numbers plus the full URL and a last-checked timestamp tail while open.

## Dependencies and related skills

- [github-file-this](../skills/github-file-this.md) - the paired publisher; document contract must match it identically ([README.md](../../Skills/github-involvement/README.md))
- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) - before delegated model-attributed document writes ([README.md](../../Skills/github-involvement/README.md))
- [doc-this](../skills/doc-this.md) - owns document creation, placement, and numbering (inference from the ownership contract)
- Pattern context: [evidence-first-verification](../patterns/evidence-first-verification.md)

## Platform considerations

Depends on the authenticated `gh` CLI for update checks and sweeps; discussions have weak CLI coverage and are out of sweep scope. Otherwise platform-neutral.

## Validation and failure conditions

Before synchronization or handoff: official `quick_validate.py` passes under `python -X utf8`; the exact-model carrier validator confirms a byte-identical canonical block; the skill contains no `gh issue create`, `gh pr create`, or comment commands; the Involvements document contract matches `github-file-this` identically; the sweep states its three working methods with active-only coverage; and the timestamp mechanics hold - scoped checks re-stamp only entries actually checked, whole-document checks re-stamp every open entry, pre-field entries gain their first timestamp at next check, sweep finds are stamped at sweep time, Done rows stay frozen, and no timestamp is ever backfilled or written with a zone suffix ([SKILL.md](../../Skills/github-involvement/SKILL.md)). Failure conditions include a Done move without evidence, an inferred discussion closure, a conflated ordinal and GitHub number, or an implied-complete sweep.

## Bundle provenance

- Canonical bundle: [`Skills/github-involvement/`](../../Skills/github-involvement/)
- Primary procedure: [SKILL.md](../../Skills/github-involvement/SKILL.md)
- Bundle files represented: 3
