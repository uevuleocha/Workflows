---
name: finalize-ingest
description: Finalize a completed dated ingest folder under Archive\Live\Ingest\Subject\YYYY-MM-DD Topic\ by verifying that every run is Complete, every planned batch file and Run Report exists on disk, and every batch carries Reread SETTLED (or has explicit user acceptance for any remaining OPEN items), recording the closure in 0.) Run Stamp.md and its Agent Change Log, and moving the entire dated folder to Archive\Historical\Ingest\Subject\YYYY-MM-DD Topic\ with all folder and file names unchanged. Use when the user asks for /finalize-ingest, $finalize-ingest, finalize ingest, close this ingest, mark ingest complete, move the ingest to historical, or clear equivalents. This skill never creates, updates, or reopens an ingest run; ingest-this owns that.
---

# Finalize Ingest

Close an existing **completed** dated ingest folder after verifying that all runs, batch checkpoints, Run Reports, and `Reread` markers are complete, and move the dated folder from `Archive\Live\Ingest\<Subject>\` to `Archive\Historical\Ingest\<Subject>\` with all names unchanged.

This skill only closes live dated ingest folders. It does not create, resume, or extend an ingest run -- use `ingest-this` for that.

An ingest's lifecycle is expressed by **its location (`Live` vs `Historical`) and its in-file `status:` and `Run status` fields in `0.) Run Stamp.md`**:

```text
Live:        <Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\
Historical:  <Workspace>\Archive\Historical\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\
```

**This skill is the only thing that may mark a dated ingest folder finalized in `0.) Run Stamp.md` or move an ingest folder from `Archive\Live\Ingest\<Subject>\` to `Archive\Historical\Ingest\<Subject>\`.**

## Project Contract

This skill operates under the project's canonical contract (`CLAUDE.md`, `AGENTS.md`, or `GEMINI.md`). Safety rules, path scope, and approval gates defined there apply unchanged.

## UTF-8 Rule

Preserve UTF-8 when reading, updating, and moving ingest files. Never rely on the Windows default encoding.

## Invocation

Treat these as direct invocation and begin the workflow:
- `/finalize-ingest` or `$finalize-ingest`
- `use finalize-ingest`
- `finalize ingest` or `finalize this ingest`
- `close this ingest`
- `mark ingest complete` or `this ingest is done`
- `move the ingest to historical`
- Clear equivalents where the user asks to finalize or archive a completed dated ingest folder.

If the user asks to start a new ingest, continue an in-progress run (`continue Run A`), or add another run (`new run`, `make this multi-run`), stop and direct them to `ingest-this`.

## Target Ingest Selection

**Use the dated ingest folder the user references.** When the user names `<Subject>\<YYYY-MM-DD> <Topic>` or the active session makes it obvious, use that exact folder.

Only when neither holds, scan for live dated ingest folders:
- **Scan recursively two levels deep** under `<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\` for folders containing `0.) Run Stamp.md`.
- If exactly one live dated ingest folder exists, use it.
- If exactly one clearly matches the user's Subject/Topic/request, use it.
- If several are plausible, **stop and ask** which dated ingest folder to finalize.
- If none exists, stop and report that there is no live ingest folder to finalize.

**Never finalize an ingest folder already under `Archive\Historical\Ingest\`.**

## Required Completion And Reread Verification (Mandatory)

Before modifying `0.) Run Stamp.md` or moving the folder, inspect `0.) Run Stamp.md`, `1.) Process Run Prompt.md`, and every run folder (`A\`, and `B\`, `C\`, ... if multi-run) inside `<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\`:

1. **Root files exist**: confirm both `0.) Run Stamp.md` and `1.) Process Run Prompt.md` exist at the root of the dated ingest folder.
2. **Every run is `Complete`**: confirm `Run status` in `0.) Run Stamp.md` is `Complete (...)` and that no planned batch in any `## Run <Letter> Batch Plan` table has `Status = Pending` or `In progress`.
3. **Every batch file and Run Report exists on disk**:
   - Confirm every batch listed in `## Run <Letter> Batch Plan` exists at `<Letter>\<lower>.) Batch <Upper> - <range>.md`.
   - Confirm `<Letter>\1.) Run <Letter> Report.md` exists for every run folder (`A\`, `B\`, ...) and carries all eight required sections (`## 1. Goal` through `## 8. Artifacts Map`).
4. **Every batch is `Reread: SETTLED` (or explicitly user-waived)**:
   - Check the `Reread` column in every `## Run <Letter> Batch Plan` table in `0.) Run Stamp.md` **and** the `**Reread:**` line at the top of every batch file on disk.
   - Verify that both match and that every batch is `SETTLED`.
   - If a batch's decisions and open items were already carried into `1.) Run <Letter> Report.md` (or a named later batch/artifact) during the run, its marker must be `SETTLED`.
   - If any batch is still `Reread: OPEN` with uncarried items or unresolved user decisions, **do not silently mark it `SETTLED`**. Either confirm the user explicitly accepted/waived the listed `OPEN` items for closure, or stop and ask the user using `Required Prompt For Unsettled Or Incomplete Ingest` below.

## Finalized Stamp Presentation

Once all verification gates pass, update `0.) Run Stamp.md` inside the dated ingest folder before moving the folder:

1. In YAML frontmatter (if present), change `status: active` to `status: finalized` and add `finalized: YYYY-MM-DD`.
2. In `## Current Position`:
   - Set `Run status` to `Finalized (<YYYY-MM-DD>) -- moved to Archive/Historical/Ingest/<Subject>/<YYYY-MM-DD> <Topic>/`.
   - If the user explicitly waived any `OPEN` items at closure, record a brief note under `## Current Position` or `## Run <Letter> Batch Plan` stating which `OPEN` item was accepted/waived by the user.
3. Preserve `## Agent Provenance` untouched (never alter `Original writing agent` or `Original writing LLM`).
4. Append a new row to `## Agent Change Log` in `0.) Run Stamp.md` recording the finalization and move (`Finalized ingest and moved to Historical`).
5. Run `markdown-table-aligner` `check` on `0.) Run Stamp.md` (and `format --output` then `check` if padding changed) and confirm exit code `0`.

Do **not** rewrite the narrative body of `1.) Process Run Prompt.md`, any batch file, or `1.) Run <Letter> Report.md` during finalization.

## Folder Move Rules

Move the entire dated ingest folder across the Archive lifecycle boundary:

```text
From:  <Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\
To:    <Workspace>\Archive\Historical\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\
```

Rules:
- **Preserve `<Subject>` and `<YYYY-MM-DD> <Topic>` and every inner file/folder name (`0.) Run Stamp.md`, `1.) Process Run Prompt.md`, `A\`, `A\1.) Run A Report.md`, `A\a.) Batch A - ...`) byte-for-byte unchanged.**
- **Never number `<Subject>`.** Subject folders are broad and unnumbered in both `Live` and `Historical`.
- Create `<Workspace>\Archive\Historical\Ingest\<Subject>\` if it does not already exist.
- **Collision gate**: if `<Workspace>\Archive\Historical\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\` already exists, **stop and ask the user**. Never overwrite, merge, delete, or silently rename an existing Historical ingest folder.
- Confirm the source folder under `Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\` no longer exists after the move and that all files exist at the destination under `Archive\Historical\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\`.
- If `<Workspace>\Archive\Live\Ingest\<Subject>\` is left empty after the move, leave the empty `<Subject>` folder in place unless the user explicitly asks to remove it.

## No Manual Fallback

**Only `finalize-ingest` may mark an ingest finalized or move a dated ingest folder from `Archive\Live\Ingest\<Subject>\` to `Archive\Historical\Ingest\<Subject>\`.**

If this skill is unavailable, stop and leave the folder in `Archive\Live\Ingest\<Subject>\`. Never perform an unverified manual move that skips the `Run status = Complete` check, the `1.) Run <Letter> Report.md` check, or the `Reread: SETTLED` verification gate.

## Required Prompt For Unsettled Or Incomplete Ingest

When a run is not `Complete`, a report or batch file is missing, or one or more batches remain `Reread: OPEN` without prior user acceptance:

```text
This ingest folder is not yet ready to finalize. Before I close it, please confirm:

1. Which pending batches or missing Run Report sections should be completed first via /ingest-this?
2. For any batch still marked Reread: OPEN, should its open items be carried forward first, or do you accept/waive those OPEN items for closure now?
```

## Agent Provenance And Exact Model Gate

Before writing the finalization update to `0.) Run Stamp.md`:
1. Run `exact-model-confirmation-gate` once per stable session to resolve the exact active model identifier (`Model` column in `## Agent Change Log`).
2. If runtime-log fallback is required in Buzz, protect the log read with `tread-lightly` (`buzz_log_model.py --pubkey <64-hex>`) and include `Mode = Tread Lightly (re-armed: runtime log)` in the turn footer.
   In OpenBot Mode (this skill invoked inside OpenBot) there is no runtime log: the gate's OpenBot own-record lookup (`openbot.read_agent` with no agent ID, model only) is the fallback, so `buzz_log_model.py` and the runtime-log `tread-lightly` re-arm are not used. Everything else in this skill is the same in both apps.
3. Preserve `## Agent Provenance` verbatim and append one row to `## Agent Change Log` using the acting agent identity (including any `Acting Agent (for Scheduled Agent)` substitution attribution) and the gate-verified model string.

## Checklist Tick Discipline

**Checklist Tick Discipline.** As a finalizer, read any unticked **in-pass** checkbox inside an ingest artifact as **not done**. Never supply missing execution ticks to make an incomplete run look finished. Unticked items isolated under `## Deferred Real-World Verification` (or open user decisions explicitly waived by the user for closure) are reported plainly and do not block finalization once the user confirms closure.

## In-Pass And Deferred Real-World Verification

- **In-Pass Verification**: `0.) Run Stamp.md` and `1.) Process Run Prompt.md` exist, every run has `1.) Run <Letter> Report.md` and all planned batch files on disk, every batch is `Reread: SETTLED` (or explicitly user-waived), `0.) Run Stamp.md` passes `markdown-table-aligner check` with exit `0`, the Live dated folder is gone, and the Historical dated folder exists with all files intact.
- **Deferred Real-World Verification**: downstream implementation of recommendations or plans created from the Run Report.

## No Invented Sync Constraints

Do not treat wiki sync, Git commit/push, or global skill sync as a prerequisite for finalizing an ingest folder.

## Non-Blocking Wiki And Git Items

A `wiki-sync` pass or `stage-commit-push` run never blocks `finalize-ingest`. Those publication steps belong after the dated ingest folder reaches its final `Archive\Historical\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\` path.

## Deterministic Markdown Table Aligner Integration

After updating `0.) Run Stamp.md` (and before or immediately after moving the dated folder to `Archive\Historical\Ingest\<Subject>\`), run `markdown-table-aligner` in `check` mode on `0.) Run Stamp.md`:

```powershell
python -X utf8 "<path-to-markdown-table-aligner>\scripts\align_markdown_tables.py" check "<path-to-0.) Run Stamp.md>" --json
```

If any table reports misalignment, run `format --output "<tmp-file>" "<path-to-0.) Run Stamp.md>"`, replace the file, and re-run `check` until exit code `0`.

## Markdown Table Alignment

Every Markdown table touched by this skill must obey the workspace pipe-alignment rule:
- Pad cells with spaces so every `|` column delimiter aligns vertically across header, separator, and data rows.
- Use ASCII-only characters (`->`, `--`, `...`) inside table cells.
- Cap every cell at **80 characters** and keep total table width within **~160 display columns (up to 175 passes)**.
- **Validation check**: `align_markdown_tables.py check` on `0.) Run Stamp.md` must exit `0` with zero issues.

## Output Rules

After finalizing an ingest folder, report:
- The original Live dated folder path (`<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\`).
- The final Historical dated folder path (`<Workspace>\Archive\Historical\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\`).
- Run and batch verification summary (runs verified `Complete`, batch count, `Reread: SETTLED` confirmation, and any user-accepted `OPEN` waivers).
- Table-aligner check confirmation on `0.) Run Stamp.md`.

## Validation

After running `finalize-ingest`, confirm:
1. The Live dated folder path no longer exists.
2. The Historical dated folder path exists under `Archive\Historical\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\` with `0.) Run Stamp.md`, `1.) Process Run Prompt.md`, and every `<Letter>\` run folder, batch file, and `1.) Run <Letter> Report.md` intact and unrenamed.
3. `0.) Run Stamp.md` shows `status: finalized`, `Run status: Finalized (<YYYY-MM-DD>) ...`, preserved `## Agent Provenance`, and the new `## Agent Change Log` row.
4. `align_markdown_tables.py check` exits `0` on the finalized `0.) Run Stamp.md`.
5. When validating this skill folder itself, run `quick_validate.py` under `python -X utf8` with stdout and stderr captured separately and require exit code `0` with empty stderr.
