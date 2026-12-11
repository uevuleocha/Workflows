---
type: skill
title: GitHub File This
created: 2026-08-20
updated: 2026-08-20
status: current
tags: [skill, local-master, github, publication, approval-gate]
sources:
  - "Skills/github-file-this/SKILL.md"
  - "Skills/github-file-this/README.md"
  - "Skills/github-file-this/references/issue-and-review-templates.md"
  - "Skills/github-file-this/scripts/test_policy.py"
  - "Skills/github-file-this/agents/openai.yaml"
---

**Summary:** Publish any GitHub involvement - bug or enhancement issues, pull requests, discussions, and comments - through a mandatory evidence-currency check, open-and-closed duplicate search, in-chat draft review, explicit approval gate, redaction pass, and `gh` CLI, then record every publication (and approved passive track) to the workspace GitHub Involvements document in the same pass.

## Purpose and use cases

Take a GitHub involvement from evidence to an approved public outcome, and record it so it is never lost ([SKILL.md](../../Skills/github-file-this/SKILL.md)). This skill supersedes `github-issue-this`, widening scope from issues to every involvement type and adding the recording obligation - "a filing skill that does not record produces exactly the untracked backlog this system exists to end".

This page represents the complete `Skills/github-file-this/` bundle as one canonical skill; the local-master files remain authoritative.

## Invocation and selection

Direct triggers: `/github-file-this`, `$github-file-this`, "file an issue", "open a GitHub issue", "open a pull request", "comment on this", "track this", "follow this", "raise this upstream", and clear equivalents. A neutral request to draft without publishing may use the drafting portions but authorizes nothing ([SKILL.md](../../Skills/github-file-this/SKILL.md)).

## Core workflow

Ten ordered stages per proposed involvement; a multi-repository run advances each independently, but none skips a stage ([SKILL.md](../../Skills/github-file-this/SKILL.md)):

1. Establish targets - explicit `OWNER/REPO`, one self-contained involvement per repo, cross-project mentions as one-line references only.
2. Verify evidence currency - record when evidence was produced and the exact version/build/config/platform boundary; if anything later could have altered the behavior, run the cheapest confirming test before drafting. Stage exists because the reference workflow nearly published a claim from a superseded build.
3. Search duplicates - open and closed, titles and bodies, surfacing near-matches; the user decides.
4. Draft in chat - one draft per target using `references/issue-and-review-templates.md`; unknowns marked honestly.
5. Stop for explicit review - the exact public text must be explicitly approved; ambiguous enthusiasm does not count, and nothing is posted during the presenting turn.
6. Redact before publishing - remove secrets, private identifiers, internal paths, and unneeded community identifiers; invoke `tread-lightly` when credential-adjacent; materially changed text returns to stage 5.
7. Publish through `gh` - body written to a uniquely named UTF-8 file under the workspace's `tmp/github-file-this/`, then `gh issue create`, `gh pr create`, `gh issue comment`, or the `gh api` discussion mutation. URLs come only from actual stdout; the temp body file is removed either way. On failure: preserve the draft, report safely, stop that item - never retry or switch mechanisms silently.
8. Record in the Involvements document - append to the owning section with the section ordinal, real GitHub number, marker `active`, status `pending`, the full URL, and a last-checked timestamp (` --- YYYY-MM-DD-HH:mm:ss`, machine clock at write time, 24-hour, no zone suffix) stamped at recording time because publishing observes the entry's state; a comment on an already-tracked thread instead sets that entry's status to `updated` and refreshes its timestamp in the same write. The document is created via `doc-this` at `Archive/Live/Documentation/Personal/GitHub/N.) GitHub Involvements.md` with five fixed sections; this skill appends only and never touches Done.
9. Create the durable outcome report - invoke `report-this` Mode A once per successful public outcome; no public action, no report.
10. Finalize the report in the same pass - invoke `finalize-report` immediately, the named **Public Outcome Same-Pass Finalization Exception** (the public item already exists, so the report is born already reported).

Supporting procedures: a GitHub preflight (`gh auth status`, `gh repo view`) before the user invests review effort; duplicate classification that resolves the **OG Bug Report** by type first (only genuine defect reports, never fix tickets or trackers), then earliest-created, with a four-part duplicate-found stop offering exactly two choices - `file it anyway` or `post the comment` - both drafts already visible; and a passive **tracking** path (record a `passive` marker entry after explicit approval, nothing posted, no report).

## Inputs and outputs

Inputs: explicit repo target(s), the involvement statement and evidence, tested version/build/config/platform context for defects, and intended public scope. Outputs: the approved public item (via `gh`), its recorded entry in the Involvements document, and a finalized `report-this` outcome report ([SKILL.md](../../Skills/github-file-this/SKILL.md)).

## Safety boundaries and approval gates

Treat issue, PR, discussion, and comment creation as consequential external writes: only the explicitly approved repository and exact approved text; no close/edit/label/assign/subscribe mutations unless separately requested; no browser-automation fallback for `gh`; no secrets or unnecessary private identifiers; never claim success without successful `gh` output. Involvements-document rules: per-section numbering restarting at 1, Done last in finalization order, every entry carrying both its section ordinal and the real GitHub number plus the full URL (never a bare `#NNNN`), `active`/`passive` as per-entry markers, and discussions moved to Done only on user declaration. Before the first delegated model-attributed artifact write, invoke `exact-model-confirmation-gate` and fail closed if unavailable ([SKILL.md](../../Skills/github-file-this/SKILL.md)).

## Dependencies and related skills

- [report-this](../skills/report-this.md) and [finalize-report](../skills/finalize-report.md) - durable outcome reporting and same-pass finalization ([README.md](../../Skills/github-file-this/README.md))
- [github-involvement](../skills/github-involvement.md) - owns the Involvements document after creation and never files ([README.md](../../Skills/github-file-this/README.md))
- [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md) - before delegated model-attributed report writes ([README.md](../../Skills/github-file-this/README.md))
- [tread-lightly](../skills/tread-lightly.md) - whenever evidence or targets are credential-adjacent ([README.md](../../Skills/github-file-this/README.md))
- [doc-this](../skills/doc-this.md) - owns Involvements document creation, placement, and numbering (inference from the document-ownership contract)
- Pattern context: [approval-gates-and-greenlight](../patterns/approval-gates-and-greenlight.md) and [evidence-first-verification](../patterns/evidence-first-verification.md)

## Platform considerations

Requires the authenticated `gh` CLI for all publication; discussions need `gh api` GraphQL/REST rather than first-class commands. Otherwise platform-neutral.

## Validation and failure conditions

Before synchronization or handoff: `python -X utf8 scripts/test_policy.py` must exit 0; official `quick_validate.py` passes; the shared exact-model carrier validator confirms a byte-identical canonical block; template checks confirm separate multi-repository drafts and the four-part duplicate stop; no test creates a real GitHub item without a disposable repository and explicit approval; reaction publication fully removed in favor of `active`/`passive` tracking; and every recorded entry - publication, comment refresh, or passive track - carries the ` --- YYYY-MM-DD-HH:mm:ss` last-checked tail stamped at recording time, agreeing with `github-involvement`'s document contract exactly ([SKILL.md](../../Skills/github-file-this/SKILL.md)). Failure conditions include publishing or recording without explicit approval, skipping evidence-currency or duplicate search, fabricating repos/numbers/URLs, leaking secrets or private paths, touching Done, or finalizing a report for a failed action.

## Bundle provenance

- Canonical bundle: [`Skills/github-file-this/`](../../Skills/github-file-this/)
- Primary procedure: [SKILL.md](../../Skills/github-file-this/SKILL.md)
- Bundle files represented: 5
