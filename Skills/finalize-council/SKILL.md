---
name: finalize-council
description: Close one exact active Buzz or OpenBot Council Record after its outcome and flags are resolved, moving it from _convened in Live to _adjourned in Historical through the council state helper. Use only when the user explicitly invokes /finalize-council or asks to finalize a named council.
---

# Finalize Council

Close one exact Council Record only on the user's explicit request. This skill pairs with `council-this` and uses its `../council-this/scripts/council_state.py` helper. There is no native, subagent, or API fallback.

## Resolve And Check

Use the exact `_convened.md` path supplied by the user, or a unique active record established in the current thread. If several match, ask which one. Read the channel workspace's `CLAUDE.md` and `AGENTS.md`; the user may have named another workspace for this run. Do not infer a location from your nest. Confirm the record is under `Archive/Live/Council Records/<Subject>/`, has the permanent `N.)` number, and is readable by the helper. Never edit the record manually.

Read the whole record. Require a substantive Outcome, explicit disposition of every Open Flag, all expected Debate rounds or Poll votes, and the user's acceptance of closure. For an early-stopped Debate, confirm every seat explicitly said `Nothing new` in its final round reply, the objective was answered, and the user agreed; at the cap preserve remaining dissent verbatim. Open Flags contains only unresolved items. For each flag the user explicitly disposes, preserve its original text verbatim and its disposition in the existing Outcome through `set-outcome` without replacing earlier Outcome text; then remove only that disposed flag through `set-flags`. After every flag is disposed, set Open Flags to `None.` through `set-flags`. Complete this sequence before `adjourn`. If any flag remains unresolved, leave it in Open Flags and block closure. For a Poll, inspect the Vote Checks and ensure every flagged start has a disposition, each seat has one vote, the tally exists, and no child file remains under `<workspace>/tmp/Council/<Subject>/<N>/`. A missing vote, unresolved flag, or child file blocks closure. When the record has second-class seats, also require the chair's Red Team Answers (written with `council-this`'s `set-red-team`); `adjourn` refuses while they read `Pending.`. Do not silently fill gaps or mark the council complete because the chat appears quiet. Deferred Real-World Verification items remain non-blocking and are reported, not changed.

## Close Through The Helper

Run `exact-model-confirmation-gate` before the first model-attributed durable write in this stable session. Use the exact current model and acting agent sign-off. Preflight the Historical destination for a collision, then call:

```text
python -X utf8 ../council-this/scripts/council_state.py adjourn --artifact <exact-live-path> --workspace <workspace> --reason <user-accepted-reason> --agent <acting-agent> --model <exact-model>
```

The helper preserves the number, transcript/votes, provenance, feedback and change log, appends a lifecycle entry, and moves to `Archive/Historical/Council Records/<Subject>/N.) <Topic>_adjourned.md`. Verify the Live source is gone, the exact Historical destination exists, and its content is readable by the helper. Report the destination and outcome in the current thread. Do not globally sync, publish, or commit as a closure condition.

If the user later resumes this council, invoke `council-this`; its helper `reopen` command moves the exact record back to Live as `_convened` with the same number and history. This finalizer does not reopen it.

## OpenBot Mode

Runs when this skill is invoked inside OpenBot; the sections above stay the Buzz behaviour. The checks, the gate, the helper call, and the closing rules are the same. Two things differ: a unique active record established in the current OpenBot channel task counts as "established in the current thread", and the destination and outcome are reported with `openbot.channel_result` when answering an assigned channel task, or in the chat answer otherwise. The record's platform was set by `council-this` at `create`, and `adjourn` and `reopen` treat both platforms the same.

## Artifact Integrity

Preserve the original Content owner, Original writing agent, Original writing LLM and Created fields. The helper appends the current acting agent and model to the Agent Change Log with a machine-clock timestamp. Preserve every previous Feedback entry and an empty Feedback Section. Checklist Tick Discipline applies: an unticked in-pass item remains incomplete; only genuinely later real-world checks belong in Deferred Real-World Verification. Wiki and Git publication do not block closure.

## Markdown Table Alignment

Every Markdown table this skill writes, in a record or chat, must be visually pipe-aligned. Cap each cell at 80 characters; if longer, truncate at a word boundary with `-> see note [row-id]` and put the full text in a keyed note below the table. Pad for monospaced rendered alignment; Unicode display width is authoritative over raw pipe indices. Prefer ASCII inside cells and keep total width near 160 columns (anything up to 175 passes). After closure, run `python -X utf8 <markdown-table-aligner>/scripts/align_markdown_tables.py check <record> --json` and require exit 0. If it fails, return the record to `council-this` for corrected helper input; do not hand-edit the record.

## Validation

Run `python -X utf8 ../council-this/scripts/verify_council_state.py` to check adjourn/reopen and destination collisions, and the official folder-style `quick_validate.py` for this skill. A blocked gate leaves the `_convened` record in Live and reports the smallest unresolved set.
