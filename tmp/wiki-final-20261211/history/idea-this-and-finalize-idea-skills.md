---
type: history
title: "Idea This and Finalize Idea Skills (Prompt 28)"
created: 2026-08-20
updated: 2026-08-20
status: historical
tags: [history, prompts, ideas]
sources:
  - Archive/Historical/Prompts/Skills/28.) Idea This and Finalize Idea Skills_executed.md
---

# Idea This and Finalize Idea Skills (Prompt 28)

**Date:** 2026-08-17 created; executed 2026-08-18, reopened 2026-08-18,
finalized 2026-08-19
**Source:** `Archive/Historical/Prompts/Skills/28.) Idea This and Finalize Idea Skills_executed.md`
**Treatment:** mine-and-fold + light history (mandatory default)

## Key decisions and outcomes

- Built the paired [idea-this](../skills/idea-this.md) and
  [finalize-idea](../skills/finalize-idea.md) skills. Ideas are an inbox that
  feeds work, not a record of work: the idea file holds the idea, and
  everything it produces lives in its own artifact type elsewhere.
- Ideas live in `Archive/` (already a declared wiki source root), never in
  `wiki/` -- the wiki must not be both author and synthesiser of the same
  content. Two files per workspace per subject: `Ideas.md` (open) and
  `Finalized Ideas.md`, one page each with numbered entries; finalizing moves
  an entry, not a file. Numbers are permanent and never reused.
- Reopened to add subject folders (idea 49): per-subject numbering, subject
  determination, and migration handling for legacy flat files and mirrors.
- Entries stay deliberately unstructured (a number and the idea) because the
  user writes most by hand; acting on an idea never happens implicitly even
  though agents have shells and authenticated `gh`.
- Buzz Mode C verified mechanics: sessions keyed by channel, cross-channel
  posts cost no context, agents can only edit their own messages, so the agent
  posts the idea and later marks it done by editing that post.

## What worked and what failed

- Documented supersession: `finalize-idea` now also reconciles `Next idea
  number` upward when a hand edit leaves it stale (never decrements) -- the
  original DoD wording is preserved with the supersession explained.
- Live verification closed every checklist item by real runs across three
  workspaces and both native and Buzz harnesses, not by inference.
- Open follow-up carried in the record: whether a Buzz agent records
  `Buzz Agent` in provenance rows regardless of backing model is still
  convention-by-example, not a written rule.

## Related

- [Idea This and Finalize Idea Build, Live Verification](idea-this-and-finalize-idea-build-live-verification.md)
- [Idea Inboxes](../operations/idea-inboxes.md)

*Light history provenance page; the full record lives at the source path.*
