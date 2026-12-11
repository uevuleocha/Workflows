# Ingest This -- Durable Artifact Templates

Use these four templates when creating or updating files under `<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\`. Keep every Markdown table aligned (`align_markdown_tables.py check` exit `0`), use ASCII-only punctuation inside table cells (`->`, `--`, `...`), keep cells `<= 80` characters, and keep table width near 160 display columns (`<= 175` passes).

---

## 1. Template: `0.) Run Stamp.md`

```markdown
---
title: <Topic> Runs -- Stamp
tags: [ingest, process-run, stamp]
status: active
created: YYYY-MM-DD
---

# <Topic> Runs -- Stamp

> Read this first on every Process Run. It records where each run stopped. Update it after every batch is saved, never before.

## Agent Provenance

| Field                  | Value                                              |
| ---------------------- | -------------------------------------------------- |
| Content owner          | <User>                                             |
| Original writing agent | <Agent Name>                                       |
| Original writing LLM   | <exact-model-id>                                   |
| Created                | YYYY-MM-DD                                         |
| Artifact role          | Resumable ingestion stamp and batch ledger         |

## Current Position

| Field                               | Value                                              |
| ----------------------------------- | -------------------------------------------------- |
| Source type                         | <Buzz thread / OpenBot channel / Document folder / Single file> |
| Source location                     | <Channel + UUID + thread root, or relative path>   |
| Local snapshot path                 | <tmp path or N/A>                                  |
| Dated ingest folder                 | `<YYYY-MM-DD> <Topic>`                             |
| Run mode                            | Single-run (default)                               |
| Active run                          | Run A                                              |
| Run status                          | In progress (1/2 batches)                          |
| Last batch saved                    | `A/a.) Batch A - <range>.md`                       |
| Last item/message processed (no.)   | 2                                                  |
| Last item/message processed (ID)    | `<event-id or relative-path or line-range>`        |
| Last item/message processed time    | `YYYY-MM-DDTHH:MM:SSZ`                             |
| Next item/message to process        | 3                                                  |

## Run A Batch Plan

| Batch | Items / Scope                | File                                    | Status  | Reread |
| ----- | ---------------------------- | --------------------------------------- | ------- | ------ |
| A     | Items 1 to 2 (<topic>)       | `A/a.) Batch A - Items 1 To 2.md`       | Done    | OPEN   |
| B     | Item 3 and trigger questions | `A/b.) Batch B - Item 3 And Answers.md` | Pending | OPEN   |

## Reading Level Summary

| Source / File                      | Reading Level           | Scope / Notes                           |
| ---------------------------------- | ----------------------- | --------------------------------------- |
| `<source item 1>`                  | Read end to end         | Full text read in Batch A               |
| `<referenced file or attachment>`  | Searched / sampled only | Checked headings / deferred image       |

## Agent Change Log

| Date       | Agent        | Model            | Change                       | Reason                    |
| ---------- | ------------ | ---------------- | ---------------------------- | ------------------------- |
| YYYY-MM-DD | <Agent Name> | <exact-model-id> | Created stamp; logged A/a.   | Checkpoint after Batch A  |
```

---

## 2. Template: `1.) Process Run Prompt.md`

```markdown
---
title: <Topic> -- Process Run Prompt
tags: [ingest, process-run, prompt]
status: active
created: YYYY-MM-DD
---

# <Topic> -- Process Run Prompt

> Point an agent at this file and say `do a Process Run`, `continue Run <Letter>`, or `new run`. The agent follows the steps below without needing prior chat history.

## Agent Provenance

| Field                  | Value                                              |
| ---------------------- | -------------------------------------------------- |
| Content owner          | <User>                                             |
| Original writing agent | <Agent Name>                                       |
| Original writing LLM   | <exact-model-id>                                   |
| Created                | YYYY-MM-DD                                         |
| Artifact role          | Standing cold-start re-entry prompt for <Topic>    |

## Folder Layout

All run files for this ingest live in `<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\`:
- `0.) Run Stamp.md` -- where each run stopped, each batch's `Reread` status (`SETTLED` or `OPEN`), and what batch is next.
- `1.) Process Run Prompt.md` -- this standing instruction file.
- `A\` (and `B\`, `C\`, ... only if multi-run is requested) -- one uppercase letter folder per run.
  - `<Letter>\1.) Run <Letter> Report.md` -- plain-language synthesis report (brief) for that run.
  - `<Letter>\a.) Batch A - <range>.md`, `b.) Batch B - <range>.md`, ... -- sequential batch notes.

## Source

- **Source type**: <Buzz thread / OpenBot channel / Document folder / Single file>
- **Source location**: <Channel + UUID + thread root, or workspace-relative path>
- **Image rule**: Never read raw image files in the orchestrator session. Log images as `Searched / sampled only (deferred image)` and route to cheap-model transcription in fresh sessions if text extraction is needed.

## Procedure On Every Run

1. **Read `0.) Run Stamp.md` first, then only `OPEN` batches.** Determine whether you are continuing an in-progress run (`Continue Run <Letter>`) or starting the next uppercase run folder (`New run`). Read previous batch files only if their `Reread` column in `0.) Run Stamp.md` is `OPEN`; skip `SETTLED` batches.
2. **Snapshot or inventory the source.** For a Buzz thread, dump `buzz messages thread` to `<Workspace>\tmp\` once, sort by `created_at`, and number from `1`. Never re-process items already covered by saved batches unless explicitly asked.
3. **Plan batches before reading.** Group remaining unread items (~35-45 thread messages or ~40-60 KB of text per batch), write the plan into `0.) Run Stamp.md`, and post the batch plan to the user.
4. **Process one batch at a time.** Read the batch items end to end, save `<Letter>\<lower>.) Batch <Upper> - <range>.md` with its `**Reread:** SETTLED|OPEN` line under the title, and **update `0.) Run Stamp.md` immediately after saving, never before**.
5. **Maintain the `Reread` marker.** Mark a batch `SETTLED` only when every decision in that batch is recorded in a named durable artifact and every open item is copied forward to a named later batch or Run Report. If in doubt, leave it `OPEN`.
6. **Post progress.** In Buzz, send a 1-line progress update after every 1-2 batches.
7. **Answer triggering questions in the final batch.** If the user asked questions in the run trigger, dedicate the final batch to answering them after reading the history.
8. **Write `<Letter>\1.) Run <Letter> Report.md`.** Synthesize all batches in plain language using the 8 fixed sections (`Goal`, `Timeline`, `Done`, `Not Done`, `Open Decisions For The User`, `Conflicts Found`, `Recommended Next Steps`, `Artifacts Map`), settle eligible `OPEN` batches whose decisions and open items are now carried in the report, and update `0.) Run Stamp.md` to `Complete`.
9. **Align and validate tables.** Run `markdown-table-aligner` `check` across all created/updated files and ensure exit code `0`.

## Agent Change Log

| Date       | Agent        | Model            | Change                   | Reason                    |
| ---------- | ------------ | ---------------- | ------------------------ | ------------------------- |
| YYYY-MM-DD | <Agent Name> | <exact-model-id> | Created standing prompt  | Enable cold-start resume  |
```

---

## 3. Template: `<Letter>\<lower>.) Batch <Upper> - <range>.md`

```markdown
---
title: Run <Letter> -- Batch <Upper> (<range>)
tags: [ingest, process-run, run-<lower-run>, batch-<lower-batch>]
status: complete
created: YYYY-MM-DD
---

# Run <Letter> -- Batch <Upper> (<range>)

**Reread:** OPEN -- open items in Section 5 await carry-forward into later batch or Run <Letter> Report.

## Agent Provenance

| Field                  | Value                                              |
| ---------------------- | -------------------------------------------------- |
| Content owner          | <User>                                             |
| Original writing agent | <Agent Name>                                       |
| Original writing LLM   | <exact-model-id>                                   |
| Created                | YYYY-MM-DD                                         |
| Artifact role          | Batch checkpoint for Run <Letter> Batch <Upper>    |

## Batch Coverage

| Field                    | Value                                              |
| ------------------------ | -------------------------------------------------- |
| Source                   | <Source location>                                  |
| Items / messages covered | <start> to <end> (<count> items)                   |
| First item ID / path     | `<first-id-or-path>` (`<timestamp-or-lines>`)      |
| Last item ID / path      | `<last-id-or-path>` (`<timestamp-or-lines>`)       |

## 1. Story In Plain Words

Write a clear, chronological narrative of what happened in this slice in everyday language.

## 2. Decisions Locked In This Batch

- **<Decision topic>**: <What was agreed, who confirmed it, and the supporting item number/ID>.

## 3. Key Findings And Evidence Details

Summarize technical findings, specifications, or workspace spot-checks verified during this batch.

### Reading Level Honesty (Batch <Upper>)

| Source / File                      | Reading Level           | Scope / Notes                           |
| ---------------------------------- | ----------------------- | --------------------------------------- |
| `<batch source items>`             | Read end to end         | Every line/message read in full         |
| `<referenced workspace file>`      | Searched / sampled only | Checked existence / lines X-Y only      |

## 4. Conflicts And Corrections

- **<Conflict or correction>**: <What earlier item said vs what later item or live workspace file shows>. (Write `None in this batch.` if none occurred.)

## 5. Open At End Of Batch

- <Items still unresolved at the end of this batch slice>.

## 6. Artifacts Created Or Named In This Batch

| Artifact / Path                    | Status In Batch         | Notes                                   |
| ---------------------------------- | ----------------------- | --------------------------------------- |
| `<relative path>`                  | Named / Verified        | <Short plain-language role>             |

## Agent Change Log

| Date       | Agent        | Model            | Change                     | Reason                    |
| ---------- | ------------ | ---------------- | -------------------------- | ------------------------- |
| YYYY-MM-DD | <Agent Name> | <exact-model-id> | Created Batch <Upper> file | Record items <start>-<end>|
```

---

## 4. Template: `<Letter>\1.) Run <Letter> Report.md`

```markdown
---
title: <Topic> -- Run <Letter> Report
tags: [ingest, process-run, run-<lower-run>, report]
status: active
created: YYYY-MM-DD
---

# <Topic> -- Run <Letter> Report

> Plain-language synthesis of Run <Letter> across `<Source location>`.

## Agent Provenance

| Field                  | Value                                              |
| ---------------------- | -------------------------------------------------- |
| Content owner          | <User>                                             |
| Original writing agent | <Agent Name>                                       |
| Original writing LLM   | <exact-model-id>                                   |
| Created                | YYYY-MM-DD                                         |
| Artifact role          | Run <Letter> synthesis report for <Topic>          |

## 1. Goal

Explain in plain words what the source/project is trying to accomplish and what scope Run <Letter> covered.

## 2. Timeline

| Batch / Slice        | Date / Window        | Items Covered | What Happened                           |
| -------------------- | -------------------- | ------------- | --------------------------------------- |
| Batch A (`a.)`)      | YYYY-MM-DD           | 1 to 2        | <Plain-language summary of Batch A>     |
| Batch B (`b.)`)      | YYYY-MM-DD           | 3 (+ answers) | <Plain-language summary of Batch B>     |

## 3. Done

- **<Completed item or locked decision>**: <Plain-language outcome and where it is recorded>.

## 4. Not Done

- **<Remaining work item>**: <What is still unbuilt or pending>.

## 5. Open Decisions For The User

1. **<Decision question in plain words>** -- <Options and why it needs the user's call>.

## 6. Conflicts Found

- **<Conflict title>**: <What Source/Item X said vs what Source/Item Y or the workspace shows, and which side currently holds>.

## 7. Recommended Next Steps

1. <First concrete next action>.
2. <Second concrete next action>.

## 8. Artifacts Map

### Artifacts Touched Or Named

| Artifact / File                    | Status                  | Plain-Language Role                     |
| ---------------------------------- | ----------------------- | --------------------------------------- |
| `0.) Run Stamp.md`                 | Updated                 | Tracks Run <Letter> completion state    |
| `A/1.) Run A Report.md`            | Created                 | This synthesis report                   |

### Reading Level Honesty Ledger

| Source / File                      | Reading Level           | Exact Scope Inspected                   |
| ---------------------------------- | ----------------------- | --------------------------------------- |
| `<Primary ingested items 1..N>`    | Read end to end         | 100% of items 1 to N read across Run A  |
| `<Secondary or sampled file>`      | Searched / sampled only | Sampled header / deferred image         |

## Feedback Section

No review feedback entries recorded yet.

## Agent Change Log

| Date       | Agent        | Model            | Change                     | Reason                    |
| ---------- | ------------ | ---------------- | -------------------------- | ------------------------- |
| YYYY-MM-DD | <Agent Name> | <exact-model-id> | Created Run <Letter> brief | Synthesize all batches    |
```
