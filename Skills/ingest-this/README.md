# ingest-this

Batch-read, checkpoint, and synthesize any long source (a Buzz thread, a folder of documents, or a single long file/transcript) into durable batch files (each with a `**Reread:** SETTLED|OPEN` marker), a self-sufficient run stamp (`0.) Run Stamp.md`), a standing re-entry prompt (`1.) Process Run Prompt.md`), and a plain-language Run Report (`A\1.) Run A Report.md`) inside a dated ingest folder `<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\`.

Defaults to **one run (`Run A`) per ingest** (with multi-run `B\`, `C\`, ... on request) and pairs with `finalize-ingest` to verify and move the completed dated ingest folder to `<Workspace>\Archive\Historical\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\`.

## How It Differs From Sibling Skills

- **`session-summary`**: summarizes the current live chat session at wrap-up; `ingest-this` digests a large external thread, document folder, or transcript across resumable batches.
- **`inspect`**: performs a bounded read-only intake, code verification, or artifact audit; `ingest-this` writes durable batch checkpoints, a run stamp, and an 8-section synthesis report.
- **`doc-this`**: writes topical reference documentation under `Archive\Live\Documentation\`; `ingest-this` manages sequential batch ingestion state and cold-start resume pointers under `Archive\Live\Ingest\`.
- **`finalize-ingest`**: closes a completed dated ingest folder and moves it from `Archive\Live\Ingest\<Subject>\` to `Archive\Historical\Ingest\<Subject>\`; `ingest-this` creates, resumes, and updates live ingest runs.

## Related Skills

- `finalize-ingest` -- verifies that every run in a dated ingest folder is `Complete` and every batch is `Reread: SETTLED` (or user-waived), logs closure in `0.) Run Stamp.md`, and moves the dated folder to `Archive\Historical\Ingest\<Subject>\`.
- `markdown-table-aligner` -- deterministically aligns and validates every Markdown pipe table written in stamps, prompts, batch files, and Run Reports.
- `exact-model-confirmation-gate` -- resolves and confirms the exact writing model before the first durable write in a session.
- `buzz-cli` -- exports Buzz thread messages (`buzz messages thread`) to `<Workspace>\tmp\` and posts 1-line progress notes during Buzz runs.
- OpenBot Mode -- exports an OpenBot channel with `openbot.channel_history`, posts progress in the current chat, and uses the exact-model gate's `read_agent` lookup in place of the Buzz runtime log.
