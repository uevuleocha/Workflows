# finalize-ingest

Finalize a completed dated ingest folder (`<Workspace>\Archive\Live\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\`) by verifying that every run is `Complete`, every planned batch file and `1.) Run <Letter> Report.md` exists on disk, and every batch carries `Reread: SETTLED` (or has explicit user acceptance for any remaining `OPEN` items), recording closure in `0.) Run Stamp.md` and its `## Agent Change Log`, and moving the entire dated folder to `<Workspace>\Archive\Historical\Ingest\<Subject>\<YYYY-MM-DD> <Topic>\` with all names unchanged.

## Relationship To Sibling Skills

- **`ingest-this`**: creates, resumes, and updates live dated ingest folders, batch checkpoints, stamps, and Run Reports; `finalize-ingest` closes a completed dated ingest folder and moves it from `Live` to `Historical`.
- **`finalize-prompt`**: closes a single pending prompt (`_pending.md` -> `_executed.md`); `finalize-ingest` closes a whole dated ingest folder (`<YYYY-MM-DD> <Topic>\`) while keeping inner file and folder names unchanged.

## Related Skills

- `ingest-this` -- partner skill that owns creating and running dated ingest folders.
- `markdown-table-aligner` -- deterministically checks and aligns Markdown tables in `0.) Run Stamp.md` on closure.
- `exact-model-confirmation-gate` -- resolves and confirms the exact active model before writing the finalization row to `0.) Run Stamp.md`.
