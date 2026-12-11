---
type: skill
title: Idea This
created: 2026-08-20
updated: 2026-12-11
status: current
tags: [skill, local-master, ideas, intake, buzz]
sources:
  - "Skills/idea-this/SKILL.md"
  - "Skills/idea-this/README.md"
  - "Skills/idea-this/agents/openai.yaml"
---

**Summary:** Capture and work numbered ideas in per-subject inbox files - Mode A intake appends a cleaned, glossary-corrected idea with the next number; Mode B (native) works a named idea via inspect and set-the-stage without writing; Mode C (Buzz) additionally mirrors the idea verbatim into the workspace Ideas channel before reporting.

## Purpose and use cases

Ideas are an inbox that feeds work, not a record of work: the idea file holds the idea only, and everything the idea produces lives in its own artifact type elsewhere, connected by the wiki ([SKILL.md](../../Skills/idea-this/SKILL.md)). An idea is a number and the idea - no discussion or metadata sections.

This page represents the complete `Skills/idea-this/` bundle as one canonical skill; the local-master files remain authoritative.

## Invocation and selection

Direct triggers: `/idea-this`, `use idea-this`, "capture an idea", "save this idea", "note this idea", "work idea N". The user must state the harness (native or Buzz); auto-detection may be suggested but never decides, because a silently wrong branch produces a no-op rather than an error ([SKILL.md](../../Skills/idea-this/SKILL.md)).

## Core workflow

- **Files**: per workspace, per subject, `Archive/Live/Ideas/<Subject>/1.) Ideas.md` (open) and `Archive/Historical/Ideas/<Subject>/1.) Finalized Ideas.md` (finalized). Subjects are broad, unnumbered folders; only the files carry the `x.)` prefix. Unprefixed `Ideas.md` files are strays to report; a correctly prefixed flat `1.) Ideas.md` directly under `Archive/Live/Ideas/` is a legacy inbox - never silently open a second inbox beside it; migrate only when authorized.
- **Subject determination** is inferred or stated, never interrogated; the user corrects a wrong inference and nothing is lost.
- **The header block** in each `1.) Ideas.md` carries the `Next idea number` line plus the sealed-container notice: reading the file is not authorization to act; an idea becomes work only when the user names its number.
- **Numbering** is per subject: the line lives only in that subject's `1.) Ideas.md`, increments on every intake, is never decremented on finalize (numbers are permanent identifiers, not slots), is reconciled upward by `finalize-idea` after hand edits, and recomputes as the max across the subject's two files.
- **Mode A - Intake**: apply the voice rule (clean for readability only - fix run-ons, remove filler, apply the Voice-to-Text Glossary; never rewrite, paraphrase, or improve; swearing and frustration stay), take the subject's next number, append, increment the line, and report number, subject, and file. Verbatim is explicitly not the standard, because raw dictation would preserve misrecognitions permanently.
- **Mode B - Work (native)**: read the entry by number, run `inspect`, then `set-the-stage`, and report understanding; nothing is written.
- **Mode C - Work (Buzz)**: Mode B plus mirroring - read the channel description for the workspace, post the idea into the Ideas channel as a top-level message opening with the idea's `## N.` heading and a `Subject: <Subject>` line followed by the body verbatim, then deliver `inspect` and `set-the-stage` in the invoking channel. `inspect`/`set-the-stage` output never goes to the Ideas channel.
- **Private-channel warning**: if the agent is not a member of the Ideas channel, reads return `null`/`[]` - indistinguishable from an empty accessible channel. Never report the channel as empty on a read alone; attempt the post or state that membership is unconfirmed. If refused, stop and tell the user only the channel owner can grant access. The agent posts the mirror so the agent owns the message and can later mark it done.
- **Unnumbered entries** get the next number via the recompute rule, are reported with a quoting excerpt, increment the line - and are never acted on; numbering identifies, it does not authorize.

## Inputs and outputs

Inputs: the idea dump (Mode A) or an idea number plus subject (Modes B/C), and the harness. Outputs: an appended, cleaned, numbered entry with an incremented counter (A); an understanding report with no writes (B); or a verbatim Ideas-channel mirror plus the report (C) ([SKILL.md](../../Skills/idea-this/SKILL.md)).

## Safety boundaries and approval gates

Never modify `wiki-schema.md` or write into `wiki/`; never renumber an existing idea; never act on an idea not explicitly named by number (the sealed-container notice); never invoke an agent in the Ideas channel; never invent a channel UUID; never number a subject folder ([SKILL.md](../../Skills/idea-this/SKILL.md)).

## Dependencies and related skills

- [finalize-idea](../skills/finalize-idea.md) - moves a completed idea to the finalized page ([README.md](../../Skills/idea-this/README.md))
- [inspect](../skills/inspect.md) and [set-the-stage](../skills/set-the-stage.md) - run in both work modes ([SKILL.md](../../Skills/idea-this/SKILL.md))
- [buzz-channel-description](../skills/buzz-channel-description.md) - supplies the workspace routing and Ideas channel UUID in Buzz mode (inference from both skills' UUID rule)
- Lifecycle context: [artifact-lifecycle](../patterns/artifact-lifecycle.md)

## Platform considerations

Native mode writes only to the workspace idea files; Buzz mode adds the Ideas-channel mirror via the Buzz CLI. The `Subject:` line in mirrors exists so numbers resolve across subject folders.

## Validation and failure conditions

Skill self-validation uses `quick_validate.py` under `python -X utf8` ([SKILL.md](../../Skills/idea-this/SKILL.md)). Failure conditions include acting on an unnumbered or unnamed idea, decrementing the counter, adopting a stray unprefixed inbox, silently opening a second inbox beside a legacy flat one, posting work output to the Ideas channel, or treating a `[]` read as proof of emptiness.

## OpenBot mode

Two OpenBot modes exist beside the Buzz ones: **Mode D** works a named idea with the same inspect/set-the-stage reading plus Ideas-channel mirroring, and **Mode E** captures a dictated brain-dump Uzo points at in an Ideas channel, mirrors the clean text, and asks him to delete his raw message. Mode A intake is identical on every harness.

## Bundle provenance

- Canonical bundle: [`Skills/idea-this/`](../../Skills/idea-this/)
- Primary procedure: [SKILL.md](../../Skills/idea-this/SKILL.md)
- Bundle files represented: 3
