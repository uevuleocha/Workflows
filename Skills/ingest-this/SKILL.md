---
name: ingest-this
description: Read, batch-digest, and synthesize any long source (a Buzz thread or OpenBot channel, a folder of documents, or a single long file/transcript) into durable batch checkpoints with per-batch Reread markers, a resumable run stamp, a standing re-entry prompt, and a plain-language Run Report under a dated ingest folder Archive\Live\Ingest\Subject\YYYY-MM-DD Topic\. Defaults to a single run (Run A) per ingest, with multi-run (B, C, ...) on request, and pairs with finalize-ingest to close and move the dated ingest folder to Archive\Historical\Ingest\Subject\. Use when the user invokes /ingest-this, $ingest-this, ingest this, do a process run, continue Run X, new run, make this multi-run, slash ingest this, or asks to resume or run a batched ingestion pass across a long thread, document folder, or transcript.
---

# Ingest This

Batch-read a long source end to end without losing context, saving durable batch checkpoints (each carrying a `**Reread:** SETTLED|OPEN` marker) after every batch, updating a self-sufficient run stamp immediately after each save, and producing a plain-language Run Report (the brief) with an honest reading-level ledger inside a dated ingest folder.

`ingest-this` defaults to **one run (`Run A`) per ingest** so the user gets batches, a brief (`A\1.) Run A Report.md`), and safe resumable context in one clean pass, then can invoke `/finalize-ingest` to move the dated folder from `Archive\Live\Ingest\<Subject>\` to `Archive\Historical\Ingest\<Subject>\`. Multi-run (`Run B`, `Run C`, ...) happens only when the user asks for it at the start or later (`make this multi-run`, `new run`, `start Run B`).

## When To Use

Invoke `ingest-this` when the user says:
- `/ingest-this` or `$ingest-this`
- `ingest this` or `slash ingest this`
- `do a process run`
- `continue Run X` (for example, `continue Run A` or `continue Run B`)
- `new run`, `start a new run`, or `make this multi-run`
- Any clear request to digest a long Buzz thread, a folder of documents, or a single long file/transcript in resumable batches with a run stamp and report.

If the user asks to finalize, close, or move a completed ingest folder to `Archive\Historical\Ingest\<Subject>\`, stop and direct them to `finalize-ingest`.

## Relationship To Sibling Skills

| Skill             | Primary Role                             | How `ingest-this` Differs                           |
| ----------------- | ---------------------------------------- | --------------------------------------------------- |
| `session-summary` | Summarizes the current live chat session | Ingests a long external source across saved batches |
| `inspect`         | Bounded read-only intake or file audit   | Writes durable batch files, stamp, and Run Report   |
| `doc-this`        | Writes reference docs in `Documentation` | Tracks batch progress and resume state in `Ingest`  |
| `finalize-ingest` | Closes a completed dated ingest folder   | Creates, resumes, and updates live ingest runs      |

`ingest-this` may call `markdown-table-aligner`, `exact-model-confirmation-gate`, and, when running inside Buzz, the Buzz CLI (`buzz-cli`). Inside OpenBot it uses the OpenBot Mode below instead.

## Supported v1 Sources And Image Safety Rule

`ingest-this` supports three source types in v1:
1. **A Buzz thread** -- export the full thread via `buzz messages thread --channel <CHANNEL_UUID> --event <THREAD_ROOT_ID>` into `<Workspace>\tmp\` first, sort messages chronologically by `created_at`, and number them sequentially starting at `1`. Never re-fetch the thread per batch.
2. **A folder of documents** -- inventory all target text/Markdown files in deterministic path order, number each document (or deterministic section chunk) sequentially starting at `1`, and record path + byte/line counts in the batch plan.
3. **A single long file or transcript** -- segment the file into deterministic line ranges or numbered logical turns/entries starting at `1`.

### Hard Stop On Orchestrator Image Reading

- **Never read image files directly in the orchestrator or main ingestion pass.**
- Reading raw screenshots or image attachments inside a long-context orchestrator burns massive token budgets (a single multi-image ingestion pass on 2026-11-15 burned ~20M tokens on screenshots).
- If a source contains or references images, log each image path or attachment ID in the batch file and Run Report under **Searched / sampled or deferred attachments**, and route any required image reading to transcription by a cheap/fast model in fresh isolated sessions first, then ingest the resulting text transcripts.

## Durable Layout

Every ingest gets its own **dated folder** under an unnumbered broad `<Subject>` folder in `<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\`:

```text
<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\
  0.) Run Stamp.md
  1.) Process Run Prompt.md
  A\
    1.) Run A Report.md
    a.) Batch A - <range>.md
    b.) Batch B - <range>.md
    ...
```

When the user explicitly requests additional runs on the same dated ingest folder (`new run`, `make this multi-run`), add `B\`, `C\`, ... beside `A\`:

```text
  B\
    1.) Run B Report.md
    a.) Batch A - <range>.md
    ...
```

### Layout Rules

- **`<Subject>`** is an unnumbered broad subject folder in Title Case (for example, `Trader Uzzy`, `Buzz Relay`, `Onboarding Transcripts`), matching `Prompts\<Subject>\` and `Plans\<Subject>\`.
- **`<YYYY-MM-DD> <Topic>`** is the dated ingest folder in Title Case (for example, `2026-11-19 Work Thread Intake`), using the date the ingest is created.
- **One ingest = one run (`A\`) by default.** Always keep the `A\` run folder even for a single-run ingest so that if the user later says `new run` or `make this multi-run`, `B\` can be added alongside `A\` with zero folder restructuring. Multi-run setups (like Trader Uzzy's ongoing `Runs\A\` and `Runs\B\`) are an explicit multi-run opt-in, not the default.
- **Root files inside `<YYYY-MM-DD> <Topic>\` (created on the first invocation)**:
  - `0.) Run Stamp.md` -- single source of truth for where each run stopped, what batches exist, each batch's `Reread` status (`SETTLED` or `OPEN`), and what item/message comes next.
  - `1.) Process Run Prompt.md` -- standing re-entry instructions for any agent asked to continue or add a run inside `<YYYY-MM-DD> <Topic>\`. Created automatically on the first run along with `0.) Run Stamp.md`.
- **Per-run subfolders**:
  - Uppercase letter folders (`A\`, and if multi-run is requested, `B\`, `C\`, ...).
  - Inside `<Letter>\`, batch files use lowercase letter prefixes: `a.) Batch A - <range>.md`, `b.) Batch B - <range>.md`, through `z.) Batch Z - <range>.md` (continuing with `aa.)`, `ab.)` if needed).
  - The synthesis report (brief) for `<Letter>\` is always named `1.) Run <Letter> Report.md`.
- **Historical lifecycle (`finalize-ingest`)**:
  - Once all planned batches and `1.) Run <Letter> Report.md` are complete and the user invokes `/finalize-ingest`, the companion `finalize-ingest` skill verifies completion and `Reread` state, records the closure in `0.) Run Stamp.md` and its `## Agent Change Log`, and moves the entire dated folder `<YYYY-MM-DD> <Topic>\` from `<Workspace>\Archive\Live\Ingest\<Subject>\` to `<Workspace>\Archive\Historical\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\` with all file and folder names unchanged.
  - `ingest-this` never performs the Live -> Historical move itself; `finalize-ingest` owns finalization.

## Ten Required Behaviours

### 1. Cold-Start And Resume From The Stamp And `OPEN` Batches Only

On every invocation, check whether `<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\0.) Run Stamp.md` already exists:
- **No stamp exists yet (First Run)**: create `<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\` and `A\`, write `1.) Process Run Prompt.md` and the initial `0.) Run Stamp.md` (with `Run mode: Single-run (default)` unless the user asked for multi-run, `Active run: Run A`, `Run status: In progress`), and begin Run A.
- **Stamp exists + user says `continue Run X` (or invokes `/ingest-this` while Run X is `In progress`)**:
  1. Read `0.) Run Stamp.md` first.
  2. Inspect the `Reread` column in `## Run <Letter> Batch Plan`. **Read only previous batch files marked `OPEN`; never reread batch files marked `SETTLED`.**
  3. Resume source ingestion strictly from `Next item/message to process` in Run X. **Never re-process source items already covered by saved batches** unless the user explicitly asks to re-audit an earlier batch.
- **Stamp exists + user says `new run` or `make this multi-run` (after the previous run is `Complete`)**: update `Run mode` in `0.) Run Stamp.md` to `Multi-run`, open the next uppercase letter folder (`B\`, `C\`, ...), read only `0.) Run Stamp.md` and any earlier batch files still marked `OPEN`, and start from `Next item/message to process`.

### 2. Per-Batch Reread Marker (`**Reread:** SETTLED | OPEN`)

To prevent cold sessions from re-reading every historical batch file:
- Every batch file must carry a `**Reread:**` line immediately under its `# Run <Letter> -- Batch <Upper> (<range>)` title:
  - `**Reread:** OPEN -- <short reason what still needs carry-forward or durable recording>`
  - `**Reread:** SETTLED (<YYYY-MM-DD>, <Agent Name>) -- <where decisions and open items were recorded/carried forward>`
- Mirror each batch's `SETTLED` or `OPEN` status in the `Reread` column of `## Run <Letter> Batch Plan` inside `0.) Run Stamp.md`.
- **Strict rule for marking `SETTLED`**: mark a batch `SETTLED` **only when**:
  1. Every decision locked in that batch is recorded in a named durable artifact (including the completed Run Report or a named plan/doc), **and**
  2. Every open item from `## 5. Open At End Of Batch` has been copied forward into a named later batch or into `1.) Run <Letter> Report.md`.
- **If in doubt, leave it `OPEN`**, because a false `SETTLED` hides uncarried work from cold-resuming sessions.
- When a later batch or `1.) Run <Letter> Report.md` absorbs all decisions and open items from earlier `OPEN` batches, update those earlier batches' `**Reread:**` lines (and their `Reread` cells in `0.) Run Stamp.md`) from `OPEN` to `SETTLED (<YYYY-MM-DD>, <Agent Name>) -- carried into <target file>` and append a row to each updated file's `## Agent Change Log`.

### 3. Batch Planning Before Reading

Before reading the body of the source in detail:
1. Measure the remaining unread scope (total messages, documents, or line ranges from `Next item/message to process` to the end of the current source snapshot).
2. Group the unread scope into a concrete batch plan using these overridable defaults:
   - **Buzz threads / message feeds**: ~35 to 45 messages per batch (or ~130,000 characters when chunking a rendered thread dump, adjusting boundaries slightly so a tight exchange is not split mid-thought).
   - **Document folders / long transcripts**: ~40 to 60 KB of prose (or ~800 to 1,200 lines) per batch.
3. Write the planned batches into `0.) Run Stamp.md` under `## Run <Letter> Batch Plan` with `Status = Pending` and `Reread = OPEN`.
4. **Announce the batch plan to the user before starting Batch A** (in Buzz, post a short reply in the active thread/channel; outside Buzz, state the batch plan in chat unless running a non-interactive single-turn batch pass).

### 4. Per-Batch Read -> Save -> Stamp Order

Execute each planned batch one at a time in strict order:
1. **Read** only the items/messages assigned to the current batch end to end (plus any targeted workspace files named in those items that need existence or state verification).
2. **Save** the batch file `<Letter>\<lower>.) Batch <Upper> - <range>.md` (including its `**Reread:**` line) using the schema in `references/templates.md`.
3. **Update `0.) Run Stamp.md` immediately after the batch file is saved on disk -- never before.** Update `Last batch saved`, `Last item/message processed (no.)`, `Last item/message processed (ID)`, `Last item/message processed time`, `Next item/message to process`, the batch's `Status` and `Reread` columns in `## Run <Letter> Batch Plan`, and `## Agent Change Log`.

If a session crashes or hits a context limit mid-turn, the stamp always reflects the last durably written batch file on disk.

### 5. Progress Reporting

- **In Buzz**: post a one-line progress note to the user after every 1 to 2 completed batches (for example: `Run A progress: saved Batches A-B (messages 1-74); moving to Batch C (75-115).`).
- **Outside Buzz**: report progress in chat at batch checkpoints or upon completing the requested run/slice.

### 6. Answers Batch For Triggering Questions

When the user's triggering message or prompt includes specific questions to answer alongside the ingestion:
- Do not guess answers before the relevant history is read.
- Reserve the final batch of the run (for example, `h.) Batch H - Answers To Trigger Questions.md` or `a.) Batch A - Answers To 22 Points.md`) to answer each user question directly against the evidence gathered across the run and targeted read-only workspace checks.

### 7. Plain-Language Run Report (The Brief) With Fixed Sections

Once all planned batches in Run `<Letter>` are saved and stamped, write `<Letter>\1.) Run <Letter> Report.md` (or update it if a resumed run added batches).
- Write for the user in **plain language first** -- clear story, explicit decisions, zero unexplained jargon.
- Include all eight fixed numbered sections in exact order:
  1. `## 1. Goal` (what the source/project is trying to achieve in plain words)
  2. `## 2. Timeline` (table mapping batches/dates to what happened)
  3. `## 3. Done` (decisions locked and items verified as built/completed)
  4. `## 4. Not Done` (items still open, unbuilt, or waiting on implementation)
  5. `## 5. Open Decisions For The User` (questions only the user can decide, with clear options)
  6. `## 6. Conflicts Found` (every contradiction between early vs late messages, or between the source and actual workspace files, showing both sides clearly)
  7. `## 7. Recommended Next Steps` (ordered, concrete actions)
  8. `## 8. Artifacts Map` (table of every durable file, plan, prompt, doc, or code path touched or named, plus the Reading Level Honesty Ledger)
- Once `1.) Run <Letter> Report.md` carries forward every decision and open item from the run's batches, settle any eligible `OPEN` batches to `SETTLED` (see Behaviour 2), then update `0.) Run Stamp.md` to set `Run status` to `Complete (<count> batches + report)`, update `Last batch saved` to include `+ 1.) Run <Letter> Report.md`, and sync the `Reread` column in `## Run <Letter> Batch Plan`.

### 8. Honest Reading Levels

Never claim a referenced workspace file or attachment was "read" if it was only grepped, header-sampled, or existence-checked.
- In every batch file, in `0.) Run Stamp.md`, and in Section 8 of `1.) Run <Letter> Report.md`, explicitly classify every inspected source under two distinct categories:
  - **`Read end to end`** -- the agent read every line/message of that source across the batch or run.
  - **`Searched / sampled only`** -- the agent checked file existence, grepped for specific symbols/headings, or read only a targeted slice (state the exact lines or search scope). Deferred images must also be listed here as `Deferred (image safety rule)`.

### 9. Provenance, Frontmatter, Feedback Section, And Change Log

Every file created or updated by `ingest-this` (`0.) Run Stamp.md`, `1.) Process Run Prompt.md`, every batch file, and every `1.) Run <Letter> Report.md`) must follow the workspace durable-artifact contract:
- **YAML Frontmatter**: include `title`, `tags`, `status`, and `created` at the top of the file.
- **`## Agent Provenance`**: place the canonical 5-row table (`Content owner`, `Original writing agent`, `Original writing LLM`, `Created`, `Artifact role`) immediately after the title, `**Reread:**` line (on batch files), and opening callout block. Never mutate `Original writing agent` or `Original writing LLM` on later edits.
- **`## Feedback Section`**: include `## Feedback Section` immediately above `## Agent Change Log` on `1.) Run <Letter> Report.md` and on any ingest artifact that carries review/verification checkboxes.
- **`## Agent Change Log`**: place the canonical 5-column append-only table (`Date and Time | Agent | Model | Action | Scope` or `Date | Agent | Model | Change | Reason`) at the bottom of every file, appending one row per write pass.

### 10. Self-Sufficient Stamp Schema

`0.) Run Stamp.md` must contain everything a cold-started agent in a brand-new session needs to resume without reading prior chat history or `SETTLED` batches:
1. Opening rule block: `> Read this first on every Process Run. It records where each run stopped. Update it after every batch is saved, never before.`
2. `## Agent Provenance` (5-row canonical table).
3. `## Current Position` table with these mandatory fields:

| Field                               | Required Content                                                                |
| ----------------------------------- | ------------------------------------------------------------------------------- |
| `Source type`                       | `Buzz thread`, `OpenBot channel`, `Document folder`, `Single file / transcript` |
| `Source location`                   | Channel name + UUID + thread root ID, or workspace-relative path                |
| `Local snapshot path`               | Path to the cached `<Workspace>\tmp\...` dump (when applicable)                 |
| `Dated ingest folder`               | `<YYYY-MM-DD> <Topic>`                                                          |
| `Run mode`                          | `Single-run (default)` or `Multi-run`                                           |
| `Active run`                        | `Run A`, `Run B`, etc.                                                          |
| `Run status`                        | `In progress (<done>/<total> batches)` or `Complete (...)`                      |
| `Last batch saved`                  | Relative path to the last saved batch file (and report when done)               |
| `Last item/message processed (no.)` | Sequential integer index (`1`-based) of the last completed item                 |
| `Last item/message processed (ID)`  | Event ID, relative file path, or line range of the last item                    |
| `Last item/message processed time`  | ISO timestamp or file mtime of the last completed item                          |
| `Next item/message to process`      | Exact next integer index (`N+1`) or `None unless new items arrive`              |

4. `## Run <Letter> Batch Plan` table (`Batch | Items / Scope | File | Status | Reread`) for each run, where `Reread` is `SETTLED` or `OPEN`.
5. `## Reading Level Summary` table (`Source / File | Reading Level | Scope / Notes`).
6. `## Agent Change Log`.

See `references/templates.md` for copy-ready Markdown templates for all four file types.

## OpenBot Mode

Runs when this skill is invoked inside OpenBot; the Buzz steps above and below stay the Buzz Mode. Only these points differ:

- **Source type `OpenBot channel`** (in place of a Buzz thread): export the channel once with `openbot.channel_history` (page back with `beforeSequence`; read a long message in full with `messageId` and `offset` while `nextOffset` is set) into `<Workspace>\tmp\`, order by `sequence` (channel history carries no time), and number from `1`. Never re-fetch per batch. Batch sizing follows the Buzz thread rule.
- **Batch plan and progress:** announce the batch plan and post the one-line progress note after every 1 to 2 batches as plain text in the current OpenBot chat or channel task. When answering an assigned channel task, the final result goes once with `openbot.channel_result`.
- **Exact model:** see step 2 of Agent Provenance And Exact Model Gate below.
- Record `Source type` as `OpenBot channel`.

## Agent Provenance And Exact Model Gate

Before creating or updating any durable file under `Archive\Live\Ingest\` or `Archive\Historical\Ingest\`:
1. Run `exact-model-confirmation-gate` once per stable session to resolve the exact active model identifier (`Original writing LLM` / `Model` column).
2. If runtime-log fallback is required in Buzz, protect the log read with `tread-lightly` (`buzz_log_model.py --pubkey <64-hex>`) and include the `Mode = Tread Lightly (re-armed: runtime log)` footer in the turn response.
   In OpenBot Mode there is no runtime log: the gate's OpenBot own-record lookup (`openbot.read_agent` with no agent ID, model only) is the fallback, so `buzz_log_model.py` and the runtime-log `tread-lightly` re-arm are not used.
3. Populate `Original writing agent` with the acting identity (including any `Acting Agent (for Scheduled Agent)` substitution attribution) and `Original writing LLM` with the gate-verified model string.

## Checklist Tick Discipline

Whenever an `ingest-this` artifact (such as a Run Report action checklist or re-entry verification list) includes Markdown checkboxes (`- [ ]` / `- [x]`):
- Only tick `[x]` for items verified directly inside the current execution pass from tool output or saved file evidence.
- Leave any deferred, user-dependent, or out-of-session verification items unticked `[ ]` and label them `(deferred -- user/runtime verification)` so an unticked deferred box is never mistaken for an incomplete in-pass step.

## In-Pass And Deferred Real-World Verification

Separate verification into two explicit tiers:
- **Tier 1 (In-Pass Verification)**: file existence at the exact `<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\` paths, stamp consistency with saved batch files, `**Reread:** SETTLED|OPEN` consistency between batch files and `0.) Run Stamp.md`, sequential item coverage with zero unintended gaps, reading-level table accuracy, and `markdown-table-aligner` `check` exit code `0`.
- **Tier 2 (Deferred / Real-World Verification)**: user decision sign-off on `## 5. Open Decisions For The User` and future live-session continuation or `/finalize-ingest` closure.

## No Invented Sync Constraints

Do not invent artificial multi-file locksteps or forbid updating `0.) Run Stamp.md` when a user adds a single addendum batch. The only ordering invariant is **save the batch or report file first, then update `0.) Run Stamp.md` immediately after**.

## Non-Blocking Wiki And Git Items

If a workspace contains a local wiki (`wiki-sync`) or uncommitted Git changes, note any relevant follow-ups under `## 7. Recommended Next Steps` in the Run Report without blocking or halting the ingestion run. Never auto-commit, auto-push, or mutate unrelated workspace artifacts during an `ingest-this` run.

## Deterministic Markdown Table Aligner Integration

After writing or updating `0.) Run Stamp.md`, `1.) Process Run Prompt.md`, any batch file, or `1.) Run <Letter> Report.md`, run the `markdown-table-aligner` script in `check` mode on each touched Markdown file before finishing the batch or run:

```powershell
python -X utf8 "<path-to-markdown-table-aligner>\scripts\align_markdown_tables.py" check "<target-markdown-file>" --json
```

If any table reports misalignment, run `format --output "<tmp-file>" "<target-markdown-file>"`, replace the target file, and re-verify with `check` until exit code `0`.

## Markdown Table Alignment

All Markdown pipe tables produced by `ingest-this` must obey the workspace table contract:
- Pad cells with spaces so every `|` column delimiter aligns vertically across the header, separator, and all data rows.
- Use ASCII-only table syntax and punctuation (`|`, `-`, `:`, `->`, `--`, `...`) inside tables so column alignment stays identical across editors and terminals.
- Keep every individual cell to **80 characters or fewer** and total table width within **~160 display columns (up to 175 passes)**. Move long prose or multi-sentence explanations into bullets below the table.
- **Validation check**: every generated or modified Markdown file containing a pipe table must pass `align_markdown_tables.py check` with `misaligned_tables = 0` and exit code `0`.

## Validation

Before declaring an `ingest-this` execution pass complete, verify:
1. `0.) Run Stamp.md` exists at `<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\0.) Run Stamp.md` and its `Last batch saved`, `Last item/message processed`, `Next item/message to process`, and `Reread` column match the actual batch files on disk.
2. `1.) Process Run Prompt.md` exists at `<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\1.) Process Run Prompt.md`.
3. Every marked-done batch file exists under `<Letter>\<lower>.) Batch <Upper> - <range>.md` with a `**Reread:** SETTLED|OPEN` line under its title, all six batch sections (`Story In Plain Words`, `Decisions Locked In This Batch`, `Key Findings And Evidence Details`, `Conflicts And Corrections`, `Open At End Of Batch`, `Artifacts Created Or Named In This Batch`), an honest reading-level breakdown, `## Agent Provenance`, and `## Agent Change Log`.
4. When a run reaches completion, `<Letter>\1.) Run <Letter> Report.md` exists with all eight required sections (`Goal`, `Timeline`, `Done`, `Not Done`, `Open Decisions For The User`, `Conflicts Found`, `Recommended Next Steps`, `Artifacts Map`), `## Agent Provenance`, `## Feedback Section`, and `## Agent Change Log`.
5. `align_markdown_tables.py check` exits `0` across all Markdown files in `<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\`.
