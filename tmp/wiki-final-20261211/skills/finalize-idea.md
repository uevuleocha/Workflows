---
type: skill
title: Finalize Idea
created: 2026-08-20
updated: 2026-12-11
status: current
tags: [skill, local-master, ideas, finalizer, buzz]
sources:
  - "Skills/finalize-idea/SKILL.md"
  - "Skills/finalize-idea/README.md"
  - "Skills/finalize-idea/agents/openai.yaml"
---

**Summary:** Move a completed idea entry from a subject's `1.) Ideas.md` to `1.) Finalized Ideas.md` with its number unchanged, cleaning hand-written entries for readability and reconciling the `Next idea number` counter upward; in Buzz mode, also mark the idea's mirrored Ideas-channel message done with a fixed set of ten reactions, never by editing it.

## Purpose and use cases

Finalizing moves an entry, not a file, and on the way tidies hand-written entries (which never passed intake cleaning) and repairs a counter that hand edits leave stale ([SKILL.md](../../Skills/finalize-idea/SKILL.md)). Mirrors the create/finalize separation used by `plan-this` and `finalize-plan`: `finalize-idea` never creates ideas; `idea-this` never finalizes.

This page represents the complete `Skills/finalize-idea/` bundle as one canonical skill; the local-master files remain authoritative.

## Invocation and selection

Direct triggers: `/finalize-idea`, `use finalize-idea`, `finalize idea N`, `mark idea N done`, `close out idea N`. The user must state the harness (native or Buzz) because the Buzz reaction step applies only there; auto-detection may be suggested but never decides ([SKILL.md](../../Skills/finalize-idea/SKILL.md)).

## Core workflow

- Files per workspace, per subject: `Archive/Live/Ideas/<Subject>/1.) Ideas.md` (open) and `Archive/Historical/Ideas/<Subject>/1.) Finalized Ideas.md` (finalized). Subject folders are broad and unnumbered; only the files inside carry the `x.)` prefix. Unprefixed `Ideas.md` files are strays to report; a correctly prefixed but flat `1.) Ideas.md` directly under `Archive/Live/Ideas/` is a legacy inbox - never silently create a second inbox while it holds the ideas; migrate only when authorized.
- Steps: determine the subject (inferred or stated, never interrogated); clean the entry if hand-written; move it with its number unchanged; reconcile the counter; in Buzz mode mark the mirror done; report what moved, whether cleaning was applied, and whether the counter was corrected.
- **Cleaning on move** applies the same voice rule as `idea-this` intake: readability only, preserve embedded paths/URLs/code/embeds exactly, never rewrite or editorialize, and never re-clean an already-clean entry.
- **Counter reconciliation**: recompute `Next idea number` as one above the highest number across both of that subject's files. The normal case leaves it unchanged; it is corrected only when already stale, never decremented - numbers are permanent identifiers, not slots.
- **Leaving the file clean**: no dangling or doubled `---` separators in either file; read back after the write to confirm.
- **Marking done in Buzz**: find the mirror message by exact number plus `Subject:` line (legacy pre-subject mirrors match on number alone, only when exactly one exists; stop on zero matches or duplicates). Take the Ideas channel UUID from the current channel's description. Add all ten fixed reactions, one call per emoji; the full set is the unambiguous "finalized" marker. Never edit the message - an edit replaces the body and destroys the verbatim mirror. Heed the private-channel warning: `[]` reads can mean no access, not no messages.

## Inputs and outputs

Inputs: the idea number (or numbers for a batch), the subject (stated or inferred), and the harness. Output: the moved entry in the finalized file, a reconciled counter, optionally the ten-reaction marker on the Buzz mirror, and a plain report ([SKILL.md](../../Skills/finalize-idea/SKILL.md)).

## Safety boundaries and approval gates

Never modify `wiki-schema.md` or write into `wiki/`; never renumber an idea; never create ideas; never decrement or otherwise alter the counter except the upward reconcile; never edit a mirrored message; never mark a message whose number and subject do not match exactly; never guess between duplicates; never invent a channel UUID ([SKILL.md](../../Skills/finalize-idea/SKILL.md)). Unnumbered entries get the next number via the recompute rule, are reported for confirmation, and are never acted on - numbering identifies, it does not authorize.

## Dependencies and related skills

- [idea-this](../skills/idea-this.md) - the paired intake/creation skill ([README.md](../../Skills/finalize-idea/README.md))
- [finalize-plan](../skills/finalize-plan.md) - the same create/finalize separation in the plan domain (inference from the shared design note)
- Lifecycle shape follows [artifact-lifecycle](../patterns/artifact-lifecycle.md)

## Platform considerations

Native mode moves the entry only; Buzz mode adds channel mirroring and reaction marking via the Buzz CLI. Channel UUIDs come only from channel descriptions, tying routing back to [buzz-channel-description](../skills/buzz-channel-description.md) (inference from both skills' UUID rule).

## Validation and failure conditions

Skill self-validation uses `quick_validate.py` under `python -X utf8` ([SKILL.md](../../Skills/finalize-idea/SKILL.md)). Failure conditions include a dangling separator after the move, a decremented counter, an edited mirror message, a prefix-match on numbers, or picking between duplicate mirrors instead of stopping.

## OpenBot mode

OpenBot channels have no reactions and agents cannot edit channel messages, so the Buzz ten-reaction marker is replaced by a posted `DONE` line naming the idea's number and subject. The entry move and counter reconciliation are unchanged.

## Bundle provenance

- Canonical bundle: [`Skills/finalize-idea/`](../../Skills/finalize-idea/)
- Primary procedure: [SKILL.md](../../Skills/finalize-idea/SKILL.md)
- Bundle files represented: 3
