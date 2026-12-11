---
type: operation
title: Markdown Table Alignment
created: 2026-07-16
updated: 2026-08-12
status: current
tags: [archive-current, operation, tooling]
sources:
  - "Archive/Historical/Prompts/Skills/3.) Table Alignment_executed.md"
  - "Archive/Historical/Plans/Skills/4b.) Deterministic Markdown Table Aligner_mini_finalized.md"
  - "Archive/Historical/Manifests/Pipeline Alignment/1.) Pipe Alignment Rule Update Manifest and Prompt.md"
  - "Skills/markdown-table-aligner/SKILL.md"
---

**Summary:** Markdown tables must remain visually pipe-aligned, keep cells within the workspace cap, and move overflow into keyed notes -- now enforced by a deterministic helper rather than by eye.

## Purpose

Every Markdown table an agent writes, in a durable artifact or in chat, must be
visually pipe-aligned in a monospaced view. The rule exists because misaligned
raw tables are unreadable in the editors and viewers this workspace actually uses.

## The rule

- Cap every cell at 80 characters, including any overflow marker.
- If a cell would exceed the cap, truncate at the nearest word boundary, append a
  pointer such as `-> see note [row-id]` keyed to that row's own identifier, and
  place the full text as a plain note directly below the table.
- Pad columns so the table aligns in a monospaced raw-text or Markdown view.
- **Rendered visual alignment is authoritative.** Raw `|` indices are diagnostic
  only, because Unicode display width (emoji, arrows, wide glyphs) can differ from
  raw character counts. Do not rework a table solely because raw indices differ
  when the rendered table is visually aligned.
- Prefer ASCII-only characters (`->`, `--`, `...`) inside cells. Unicode glyphs
  render wider than one column in most viewers and silently break alignment even
  when raw counts match.
- When a table exceeds roughly 160 characters total width, narrow the columns and
  move detail into notes so it renders on one line without wrapping. Widths from 161
  to 175 pass with no finding; above 175 is a finding. The aim is 160 because Uzo's
  editor fits about 210 characters on one line.

## Deterministic enforcement

Counting by eye fails precisely in the range these caps occupy. The
[markdown-table-aligner](../skills/markdown-table-aligner.md) skill supplies a
deterministic Unicode-display-width pass and is now a declared dependency of every
skill that creates or materially edits a file containing tables.

Procedure at a file-ownership boundary, after semantic content is complete and
before handoff or Markdown-to-HTML/PDF serialization:

1. Run the read-only `check`. Exit `0` is authoritative for monospaced alignment.
2. For safe padding-only findings, run `format` to a distinct nonexistent staged path.
3. Review the diff, adopt it, and rerun `check`.
4. Resolve overflow, malformed, or ambiguous findings manually; stop on operational failure.
5. Delete the staged file.

Chat-only output, pure serializers, and helper-owned schema artifacts are exempt
from a redundant call, but the portable rule still binds wherever a skill writes
tables. Renderer-specific pixel offsets are not defects.

## Portability requirement

Every table-writing skill must carry the complete alignment rule **inside its own
`SKILL.md`**, plus a validation check that enforces it, so the rule survives global
installation instead of depending on the workspace contract being present. There is
no grandfather clause; a skill that writes no tables anywhere is exempt from
carrying the section and must not have it added as boilerplate.

## Related pages

- [artifact-integrity-standards](../patterns/artifact-integrity-standards.md)
- [evidence-first-verification](../patterns/evidence-first-verification.md)
- [markdown-table-aligner](../skills/markdown-table-aligner.md)
- [skill-portability-and-dependency-adoption](skill-portability-and-dependency-adoption.md)

## Evidence and status

Source paths were repaired on 2026-08-12: the Table Alignment prompt has moved from
`Archive/Live/` to `Archive/Historical/` and now carries the `_executed` suffix.
The deterministic helper landed via mini-plan `4b.)` under the Artifact Standards
Sweep. See
[Deterministic Markdown Table Aligner](../history/deterministic-markdown-table-aligner-mini-51bcbd9a.md).
