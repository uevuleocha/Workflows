# Wiki Sync

Maintains an existing schema-driven workspace wiki autonomously. A plain invocation runs `workspace-full`; narrower runs require an explicit user scope. It loads and validates the workspace's single durable comparison baseline at `Archive/Historical/Evidence/Wiki Syncs/1.) current-baseline.json` (and safely migrates any legacy `current-baseline.json`), reuses verified source and bundle hashes so deleting disposable `tmp/` files does not force unnecessary rereads, reconciles every declared source identity, bridges a missing coverage contract only from unambiguous roots already written in the schema, synthesizes safely without routine approval stops, refreshes navigation and logs, maintains a forward-only unresolved-verification page, verifies that sources stayed unchanged, and atomically replaces `1.) current-baseline.json` after verified `workspace-full` completion.

The bundled Python standard-library helper supports file identities, semantic immediate-directory bundles, and excluded durable baseline storage (`Archive/Historical/Evidence/Wiki Syncs/`) without guessing roots, page types, or taxonomy. Historical groups always receive mine-and-fold plus light provenance; any full-page suggestion is reported after completion and requires a later explicit user instruction.

## Related skills

- `wiki-this` — creates the initial wiki, schema, source-root declaration, and workspace pointers.
- `markdown-table-aligner` — validates Markdown tables at the file-ownership boundary.
- `sync-this` — runs `wiki-sync` then `github-sync all` for one workspace, or from the hub for named workspaces with the hub last.

## Deterministic table dependency

Adopt `markdown-table-aligner` with this skill. It supplies the deterministic final padding pass for file-based Markdown tables; the portable rule remains the content and fallback contract.

## Exact model dependency

- Requires `exact-model-confirmation-gate` before the first model-attributed durable-artifact write in each stable session.
