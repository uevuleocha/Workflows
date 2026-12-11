---
type: pattern
title: Artifact Integrity Standards
created: 2026-08-12
updated: 2026-08-20
status: current
tags: [pattern, artifacts, provenance, governance]
sources:
  - "Archive/Historical/Plans/Skills/4.) Artifact Standards Sweep_finalized.md"
  - "Archive/Historical/Plans/Skills/4a.) Artifact Standards Sweep Verification Repairs_mini_finalized.md"
  - "Archive/Historical/Plans/Skills/4c.) Exact Model Attribution Hardening_mini_finalized.md"
  - "Archive/Historical/Prompts/Skills/18.) Checklist Tick Discipline Across Artifact-Bearing Skills_executed.md"
  - "Archive/Historical/Prompts/Skills/19.) Codex Independent Verification Of The Artifact Standards Sweep_executed.md"
  - "Archive/Historical/Summaries/Skills/54.) Artifact Standards Sweep, Contract Alignment and Five-Platform Sync.md"
  - "Archive/Historical/Prompts/Skills/21.) Exact Model Confirmation Gate For Durable Artifacts_executed.md"
  - "Archive/Historical/North Stars/Skills/23.) Exact Model Confirmation Gate_finalized.md"
  - "Archive/Historical/Manifests/Skills/3.) Artifact Standards Sweep - Provenance V2, Feedback Sections and Contract Opt-In.html"
  - "Archive/Historical/Manifests/Skills/4.) Exact Model Confirmation Gate Skill Coverage Manifest.html"
---

**Summary:** The cross-cutting rules every durable-artifact-writing skill carries — provenance, change logs, cross-agent feedback, checklist honesty, and two anti-pattern bans — so an artifact stays trustworthy across agents, platforms, and sessions.

## Definition

A durable artifact in this workspace is not just its content. It carries a fixed
set of integrity structures that let a *different* agent, on a *different*
platform, in a *different* session, trust what it reads and hand work back. These
standards were rolled out as a single sweep across every artifact-bearing skill
and are now propagated into each skill's own `SKILL.md`, so they survive global
installation rather than depending on the workspace contract being loaded.

## The five standards

### 1. Agent Provenance

A two-column `Field | Value` table placed **immediately after the opening block**
(title, status, lifecycle lines), carrying exactly five rows in order:
`Content owner`, `Original writing agent`, `Original writing LLM`, `Created`,
`Artifact role`.

The critical distinction — and the one that required a dedicated hardening pass —
is that **the agent family and the model are different facts in different rows**.
`Claude Agent` is an agent family; `Claude Opus 5` is an LLM. Neither substitutes
for the other. Where the model was never captured, the honest value is
`Not recorded`; inferring it from the agent label is fabrication wearing the
costume of a record. Historical values are never backfilled.

**The exact-model confirmation gate (2026-08-13)** upgraded this rule from a
passive honest-fallback into a pre-first-write gate enforced by the shared
[exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md)
skill across all carriers (27 direct, 5 delegated, 2 governance, per Skills
manifest 4). Before the first durable-artifact write in a stable session the
agent resolves the exact model from authoritative current runtime/session
metadata, or asks the user once and caches the answer for the session.
The cache invalidates prospectively when the model, agent, task/thread, or
execution environment changes; provenance history stays append-only.
Reasoning effort, provider, service tier, model family, and agent label are
never substitutes for exact identity. Sensitive-file discovery is refused by
default -- any unavoidable file-backed lookup is field-minimized under
`tread-lightly`, with no blanket `tread-lightly` dependency on artifact skills.
`Not recorded` remains only for unattended, user-unknown, or safely
unresolvable cases. See
[Prompt 21](../history/exact-model-confirmation-gate-for-durable-artifacts.md)
and [North Star 23](../history/exact-model-confirmation-gate-north-star.md).

### 2. Agent Change Log

An append-only five-column table — `Date and Time | Agent | Model | Action | Scope` —
placed last, or immediately above any section the artifact reserves for the last
position (encoded machine state, a required trailer).

Timestamps are `YYYY-MM-DD-HH:mm:ss` on a 24-hour clock, **read from the machine
clock at write time and never estimated**. A log carrying both stamped rows and
older date-only rows is correct; the boundary between the two shapes is itself
information. A plausible invented timestamp is worse than a date-only one,
because it looks authoritative while being fiction in a log whose only job is
establishing sequence.

### 3. Feedback Sections

Any artifact carrying a Definition of Done, a Verification Checklist, or
checkboxes an executing agent later ticks must also carry a `## Feedback Section`,
present and **empty by default**, immediately above the change log.

Entries are append-only and numbered `### Feedback N - date - agent - descriptor`,
starting at 1 and never renumbered. Earlier entries are immutable; a correction is
a new entry, never an edit. An empty Feedback Section is correct and must never be
pruned for being empty.

This is the mechanism by which an orchestrating agent, a verifying agent, and an
implementing agent talk to each other **through the artifact** rather than through
a chat session none of them shares. See
[delegation-and-independent-verification](delegation-and-independent-verification.md).

### 4. Checklist Tick Discipline

The executing agent ticks every box its own evidence supports, in the same pass.
An unticked box means "not done" — never "done but awaiting confirmation." This
removes an ambiguity that silently converted completed work into apparent backlog.

### 5. Two bans on invented constraints

- **No Invented Sync Constraints.** Never write "local master only" or "no global
  sync in this pass" into a Definition of Done, Verification Checklist, CONSTRAINT,
  or FAILURE unless the user asked for it.
- **Non-Blocking Wiki And Git Items.** Never write a wiki sync, `stage-commit-push`
  run, GitHub push, or submodule pointer bump into those sections as a completion
  criterion, and never gate finalization on one. Publication follows finalization,
  because finalizing renames the artifact and moves it between `Live/` and
  `Historical/` — syncing first dirties the repository again immediately and leaves
  the wiki holding a synthesised copy of a path that no longer exists. The carve-out:
  an artifact *whose subject is* the wiki or Git work legitimately carries such items.

Each rule has one canonical wording carried verbatim by every skill that holds it.
Standard 4 is emitted into artifacts; standards 5 bind the authoring agent only.

## Where these apply

Every skill that creates first-party durable artifacts:
[plan-this](../skills/plan-this.md), [task-this](../skills/task-this.md),
[prompt-this](../skills/prompt-this.md), [report-this](../skills/report-this.md),
[doc-this](../skills/doc-this.md), [manifest-this](../skills/manifest-this.md),
[session-summary](../skills/session-summary.md), [north-star](../skills/north-star.md),
[delegate-this](../skills/delegate-this.md), [html-this](../skills/html-this.md),
[pdf-this](../skills/pdf-this.md), and the finalizer family.

## Where these must not be injected

Product source code, third-party files, databases, generated caches, skill
definitions, schema-sensitive or machine-consumed files, and other operational
files — unless that file's own schema explicitly supports provenance.

## Evidence

The sweep was independently verified by a second agent on a different platform
rather than self-certified, which is what surfaced the model-versus-agent-family
confusion and the checklist-tick ambiguity. See
[Codex Independent Verification](../history/codex-independent-verification-of-the-artifact-standards-sweep-d7cb7058.md)
and [Artifact Standards Sweep](../history/artifact-standards-sweep-contract-alignment-and-five-platform-sync-9d9d6476.md).

## Related

- [artifact-lifecycle](artifact-lifecycle.md)
- [prompt-contracts-and-definition-of-done](prompt-contracts-and-definition-of-done.md)
- [evidence-first-verification](evidence-first-verification.md)
- [delegation-and-independent-verification](delegation-and-independent-verification.md)
- [markdown-table-alignment](../operations/markdown-table-alignment.md)
