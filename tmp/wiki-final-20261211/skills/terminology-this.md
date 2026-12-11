---
type: skill
title: Terminology This
created: 2026-08-20
updated: 2026-08-20
status: current
tags: [skill, local-master, documentation, terminology]
sources:
  - "Skills/terminology-this/SKILL.md"
  - "Skills/terminology-this/README.md"
  - "Skills/terminology-this/agents/openai.yaml"
---

**Summary:** Create or extend durable Terminology documents where every term receives a canonical three-pass explanation - a real definition, an analogy, and a for-dummies explanation - while `doc-this` owns the durable write, placement, numbering, and house style.

## Purpose and use cases

Build new Terminology documents and add terms to existing ones while keeping the opening term list, term sections, and One-Line Summary consistent ([SKILL.md](../../Skills/terminology-this/SKILL.md)). Terminology documents are born under `Archive/Live/Documentation/` and deliberately have no finalizer or Historical move.

This page represents the complete `Skills/terminology-this/` bundle as one canonical skill; the local-master files remain authoritative.

## Invocation and selection

Direct triggers: `/terminology-this`, `$terminology-this`, "make a terminology document for <subject>", "add <term> to the <subject> terminology document", and `terminology-this: <term>` when the conversational subject identifies the target. Mode A creates a new document; Mode B adds terms to an existing one ([SKILL.md](../../Skills/terminology-this/SKILL.md)).

## Core workflow

- **Target resolution** happens before asking: use an explicitly named document or subject, else infer the discussed platform/tool/domain, else search the relevant documentation subject, and ask one short question only when no document exists for the inferred subject, two plausibly match, or the subject is genuinely ambiguous. In Mode B, state the inferred target path before writing.
- **Canonical structure** (new documents): title; a `What this is:` paragraph naming every covered term and the three-pass promise; a divider; `Agent Provenance` in the five-row workspace schema; one `## <Term>` section per term, each carrying `What it means:`, `Analogy:`, and `For dummies:` in fixed order; a bold one-sentence `One-Line Summary` recapping every term; a `Feedback Section` (present even when empty); and an append-only five-column `Agent Change Log` last. Structural sections never receive the three passes.
- A term may carry genuinely useful extra material (etymology, distinctions, caveats, worked examples) ahead of its three passes; preserve precedents, never strip them to normalize. Optional grouping headers (for example `PART ONE`) may appear at roughly fifteen terms or more.
- **Naming**: category defaults to `Personal`; subject is the unnumbered platform/tool/domain folder; both `N.) <Subject> Terminology.md` and `N.) Terminology.md` are valid, subject-prefixed preferred for named products; `N` is always computed by `doc-this`, never hardcoded, and existing documents are never renamed for conformity.
- **Mode A - Create**: establish subject/category/term list, research each term enough for an accurate definition (never invent facts to fill the shape), use `analogy` and `for-dummies` when available, compose the complete document, and hand it to `doc-this` for placement, numbering, and the write. An explicit create-now request, including an active `green-light`, satisfies `doc-this`'s creation-choice gate.
- **Mode B - Add a word**: infer and state the target, read it in full, check for existing equivalents (offer revision rather than duplication), author the three passes, place the new term naturally (or before the One-Line Summary), update the opening term list, rewrite the One-Line Summary to recap every term, and hand the complete update to `doc-this`; then re-read the saved document to confirm consistency.
- Updates to legacy documents preserve historical content and attribution exactly, without guessing missing historical model identities.

## Inputs and outputs

Inputs: the subject (explicit or inferred), the term or term list, and optionally an explicit category. Outputs: a complete Terminology document (Mode A) or a consistent extension (Mode B), written by `doc-this` at the resolved documentation path ([SKILL.md](../../Skills/terminology-this/SKILL.md)).

## Safety boundaries and approval gates

Do not reimplement `doc-this` numbering, path resolution, or house style; hardcode `N`; treat either filename form as defective; rename or renumber existing documents; leave the term list or One-Line Summary stale; apply the three-pass rule to structural sections; create a Terminology finalizer or lifecycle; modify unrelated Terminology documents; or guess missing historical attribution ([SKILL.md](../../Skills/terminology-this/SKILL.md)). Like other durable-artifact authors, it carries the canonical `exact-model-confirmation-gate` block before the first model-attributed write, failing closed if the gate is unavailable.

## Dependencies and related skills

| Skill                                                                       | Requirement | Role                                          |
| --------------------------------------------------------------------------- | ----------- | --------------------------------------------- |
| [doc-this](../skills/doc-this.md)                                           | Hard        | Owns every documentation create/update write  |
| [analogy](../skills/analogy.md)                                             | Preferred   | Authors each `Analogy` pass                   |
| [for-dummies](../skills/for-dummies.md)                                     | Preferred   | Authors each `For dummies` pass               |
| [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) | Hard        | Resolves model attribution before first write |
| [markdown-table-aligner](../skills/markdown-table-aligner.md)               | Via owner   | `doc-this` runs it at the file-write boundary |

Soft dependencies fall back inline (an everyday comparison; a literal jargon-free beginner explanation) rather than blocking ([SKILL.md](../../Skills/terminology-this/SKILL.md)).

## Platform considerations

Platform-neutral; targets the workspace's durable documentation tree. Its provenance and change-log sections follow the workspace schema described in [artifact-integrity-standards](../patterns/artifact-integrity-standards.md).

## Validation and failure conditions

Run `quick_validate.py` under `python -X utf8`; confirm Mode A delegates placement/numbering/style/write to `doc-this`; confirm Mode B states its inferred target and updates the term list and One-Line Summary; confirm both filename forms valid with `N` never hardcoded; confirm the three-pass rule with structural exemptions and preserved extra passes; confirm dependency requirements and the byte-identical canonical model block passing the shared carrier validator ([SKILL.md](../../Skills/terminology-this/SKILL.md)). Failure conditions include a stale term list or summary, a duplicated term, a hardcoded `N`, a renamed legacy document, or a `doc-this` write performed inline instead of delegated.

## Bundle provenance

- Canonical bundle: [`Skills/terminology-this/`](../../Skills/terminology-this/)
- Primary procedure: [SKILL.md](../../Skills/terminology-this/SKILL.md)
- Bundle files represented: 3
