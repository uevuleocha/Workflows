# Wiki Schema - Workflows

This is the rulebook for the Workflows workspace's LLM-maintained wiki. Root
`CLAUDE.md` remains the canonical safety and operating contract; this schema
governs wiki structure, source handling, synthesis, navigation, and maintenance.

> Status: INITIAL INGEST COMPLETE - created and fully ingested 2026-07-16.

## 1. Purpose and readers

`wiki/` is a synthesized, cross-linked map of the Workflows workspace: its
local-master skills, shared workflow patterns, operational practices, supported
agent platforms, and durable history. It serves the user and agents that need to
understand, choose, maintain, inspect, or extend these workflows safely.

The wiki is the map. `Archive/` and `Skills/` remain the territory. Wiki pages
explain and connect source knowledge rather than copying it wholesale.

## 2. Declared source roots

- `Skills/` - canonical local-master reusable skill bundles.
- `Archive/` - documentation, plans, prompts, tasks, summaries, manifests,
  delegations, decisions, and operational history at every existing tier.

Both roots are recursively inspectable at any depth, subject to the exclusions
and workspace boundaries below.

### Skills policy

- Treat each immediate `Skills/<skill-name>/` directory as one semantic source.
- Create one canonical Skill page per skill bundle, never one page per file.
- `SKILL.md` is primary procedural evidence.
- `README.md` supplies concise purpose and related-skill context.
- `agents/openai.yaml` is used only when discovery or UI metadata matters.
- References, prompts, and scripts may be read to understand dependencies,
  boundaries, implementation shape, and behavior.
- Summarize scripts architecturally. Never reproduce a whole source file.
- Global installed copies are not sources. Local masters remain authoritative.

### Archive policy

- Treat every file under `Archive/` as an eligible source candidate whether it is
  top-level, under `Live/`, under `Historical/`, or in a duplicated artifact tier.
- Do not treat duplicated tiers as disposable or silently deduplicate by path.
- Consolidate knowledge by real subject while preserving provenance for every
  distinct source item.
- Current durable documentation and active work may receive normal synthesis.
- Mostly historical groups receive mine-and-fold plus light-history treatment by
  mandatory default, applied without asking. A full source page for such a group
  requires a stated strong reason and explicit user permission.
- Live-to-Historical moves are changes: later syncs repair stale provenance paths
  and lifecycle wording without modifying the source.

## 3. Wiki-maintainer read-only role

While performing wiki work, both declared source roots are strictly read-only.
Never edit, move, rename, delete, format, normalize, validate, or generate files
inside `Archive/` or `Skills/`, with the sole narrow exception that `wiki-sync`
stages and atomically replaces the workspace's single comparison baseline at
`Archive/Historical/Evidence/Wiki Syncs/1.) current-baseline.json` after a verified
successful `workspace-full` sync (and migrates any legacy unnumbered
`current-baseline.json` to `1.) current-baseline.json` without creating duplicate
authorities). Never globally sync a skill during wiki work.

Before and after each sync pass, capture proportional source-state evidence
excluding `Archive/Historical/Evidence/Wiki Syncs/`. Use inventory metadata plus
content hashes for broad or higher-risk passes. Any source mutation is a hard
failure.

## 4. Workspace scope and exclusions

- Scope is exactly the workspace root containing this schema.
- Never select or ingest a parent, sibling, or child workspace implicitly.
- Never descend into a nested workspace. Prune descendant directories containing
  `CLAUDE.md`, `AGENTS.md`, or another canonical workspace marker.
- Never treat `wiki/` as a source.
- Exclude `tmp/`, `.git/`, `.agents/`, `.antigravity/`, `.claude/`, `.codex/`,
  `.obsidian/`, `Archive/Historical/Evidence/Wiki Syncs/`, caches, bytecode,
  build output, generated logs, scratch exports, `latest.json`, and transient
  diagnostics unless unique durable knowledge is explicitly approved.
- Exclude secrets, credentials, tokens, private account identifiers, and
  machine-local configuration from synthesized prose.
- Never place a workspace marker inside `wiki/`.
- The wiki is plain Markdown. Do not create or configure an Obsidian vault;
  Obsidian may be used only as an optional viewer.

## 5. Federation

Federation to the Uzzys Universe hub was approved by the user on 2026-09-25.

- Link this child wiki's index up to the hub wiki index. The link is local while `wiki/` remains gitignored.
- The hub may link down to this child wiki for local navigation under the same approval.
- Do not ingest hub, installed-skill, or sibling-workspace sources.
- Federation does not change the Git policy in section 15: publishing this wiki requires a separate public-safety audit and approval.

## 6. Taxonomy and folders

| Type      | Folder        | Holds                                                  |
| --------- | ------------- | ------------------------------------------------------ |
| Skill     | `skills/`     | One canonical local-master skill bundle                |
| Pattern   | `patterns/`   | A reusable lifecycle, safety, control, or design idea  |
| Operation | `operations/` | A creation, validation, sync, migration, or upkeep SOP |
| Platform  | `platforms/`  | An agent platform and its compatibility relationship   |
| History   | `history/`    | Light provenance for approved historical treatment     |

Keep the hierarchy flat. Prefer links and `index.md` over nested category trees.

## 7. Common page format

Every knowledge page begins with YAML frontmatter:

```yaml
---
type: skill | pattern | operation | platform | history
title: Human Readable Title
created: YYYY-MM-DD
updated: YYYY-MM-DD
status: current | historical | uncertain
tags: []
sources: []
---
```

Then include a one-line summary and the relevant sections:

- Skill: purpose, invocation, workflow, inputs/outputs, boundaries, dependencies,
  related skills, platforms, validation, failure conditions, bundle provenance.
- Pattern: definition, participating skills, lifecycle or flow, safety, evidence.
- Operation: purpose, prerequisites, procedure, safety, verification, evidence.
- Platform: role, install/compatibility model, integrations, limits, operations.
- History: date, source identity, decisions, outcomes, worked/failed, folded links.

## 8. Naming and page identity

- Page filenames use lowercase kebab-case.
- `wiki-schema.md`, `coverage-contract.json`, `unresolved-verification.md`,
  `index.md`, and `log.md` retain fixed structural names.
- The workspace-wide `N.)` prefix does not apply to wiki-generated pages.
- Maintain one page per real skill, pattern, operation, platform, or history item.
- Reuse canonical pages when several sources discuss the same real thing.
- Do not silently delete stale or orphaned pages; report them for review.

## 9. Citations, inference, conflicts, and public safety

- Every factual claim resolves to a declared source path through frontmatter or a
  direct Markdown link.
- Skill-behavior claims cite the relevant local-master bundle path.
- Agent-derived synthesis is marked `(inference)`.
- Unsupported intent is not presented as current behavior.
- Conflicting evidence remains visible under a `**Conflict:**` note.
- Never synthesize secrets, credentials, private account information, unnecessary
  absolute machine paths, or private configuration.
- Because `Archive/` is private and gitignored, `wiki/` is also gitignored.

## 10. Index conventions

- `index.md` is the front door and is updated on every sync.
- List every current knowledge page exactly once, grouped by the five schema types,
  with a one-line summary.
- Link structural files separately; do not count them as knowledge pages.

## 11. Log conventions

- `log.md` is append-only and chronological.
- Use `YYYY-MM-DD <op> | <what>` where `<op>` is `init`, `sync`, `query`, or `lint`.
- A sync entry records scope, processed/skipped/uncertain sources, affected pages,
  history choices, and source-immutability result.

## 12. Sync operation

Sync coverage is governed by the machine-readable version-1 contract at
`wiki/coverage-contract.json`. The contract mirrors this schema's declared source
roots, identity boundaries, exclusions, nested-workspace markers, exact-case path
comparison, wiki-page globs, structural-page exclusions, and canonical `sources`
provenance field. Every sync runs the `wiki-sync` coverage reconciliation helper
before and after synthesis. A mechanical contract repair may represent existing
unambiguous schema policy, but it may never infer or change a source root.

`wiki/unresolved-verification.md` is a structural discovery view maintained only
from new or changed finalized durable artifacts processed after this feature was
introduced. Each entry records the source artifact path, owning section, and
unticked item text. Represented-and-unchanged artifacts are not backfilled. The
adjacent marker `Verification disposition: intentionally left unchecked --
<reason>.` suppresses that exact item on later syncs. The source artifact remains
authoritative; the structural page itself is never the checklist to edit.

1. Resolve this workspace and read this schema completely.
2. Capture before-state evidence for both source roots (excluding
   `Archive/Historical/Evidence/Wiki Syncs/`) and load/validate the workspace's
   durable comparison baseline at
   `Archive/Historical/Evidence/Wiki Syncs/1.) current-baseline.json`.
3. Enumerate recursively while pruning exclusions (`Archive/Historical/Evidence/Wiki Syncs/`,
   `**/latest.json`, etc.) and nested workspaces.
4. Compare current sources against the validated baseline and build the complete
   manifest of represented-unchanged, new, changed, and uncertain sources.
5. Select a deterministic order and continue without a routine pre-write
   checkpoint. Internal batching is allowed for quality but remains one
   uninterrupted invocation.
6. Detect historical groups and apply the mandatory mine-and-fold plus light
   history default. Record any full-page recommendation for the post-run report.
7. Synthesize the complete selected scope without duplication or wholesale copying.
8. Update cross-links, rebuild `index.md`, and append one log entry per pass.
9. Re-capture source evidence and verify zero mutations outside
   `Archive/Historical/Evidence/Wiki Syncs/`.
10. Review citations, duplicates, sensitive content, inference, conflicts, stale
    provenance, and index completeness.
11. After verified `workspace-full` / `workspace-synced` completion and source
    immutability verification, stage and atomically replace
    `Archive/Historical/Evidence/Wiki Syncs/1.) current-baseline.json` so only one
    current baseline is retained.

Never silently truncate, batch, or reorder a confirmed manifest.

## 13. History-aware treatment

When a coherent group appears mostly historical, apply mine-and-fold plus light
history as the compulsory default, without asking:

1. Fold durable lessons, decisions, and outcomes into the relevant current pages.
2. Preserve one light `history/` provenance page for every item.
3. Record the treatment and complete coverage in `log.md`.

If the agent has a specific strong reason that a historical item may deserve a
full schema-defined page, it still applies the light-history default and completes
the sync. It reports the exact item and reason afterward. Only a later explicit
user instruction may convert that already-represented item to a full page.
Treatment changes depth and filing, never whether a source is represented.

## 14. Query and lint operations

### Query

- Read `index.md`, then relevant pages, and answer with wiki-page citations.
- If the wiki lacks coverage, state that plainly.
- Do not write a page from a query unless authorized.

### Lint

- Check broken citations and links, duplicate real things, orphans, stale paths,
  lifecycle drift, inference, conflicts, cross-references, and sensitive content.
- Produce a punch list; do not auto-fix unless separately authorized.

## 15. Git policy

`wiki/` is ignored because it synthesizes knowledge from the intentionally private,
gitignored `Archive/` root. Do not stage or publish it. Tracking requires a future
public-safety audit and separate user approval.

## 16. Evolution

Material taxonomy, source-root, federation, history-treatment, retirement, or Git
policy changes require user approval before this schema is edited.

### Amendment 2026-08-20 - autonomous sync contract

The user authorized routine wiki synchronization to run without manifest,
batching, or historical-treatment approval checkpoints. The existing declared
source roots and taxonomy remain unchanged. This amendment declares the
machine-readable version-1 coverage contract and forward-only unresolved
verification view, makes internal batching uninterrupted, and changes a possible
historical full-page exception into post-run advice requiring a later explicit
instruction before conversion.

### Amendment 2026-10-30 - durable baseline retention

The user authorized `wiki-sync` to retain one current, reusable comparison
baseline per workspace at
`Archive/Historical/Evidence/Wiki Syncs/1.) current-baseline.json` (and to
migrate any legacy unnumbered `current-baseline.json` to that numbered
house-style filename without resetting lineage or creating duplicate
authorities), staged and atomically replaced only after a verified
`workspace-full` / `workspace-synced` run with verified source immutability.
`Archive/Historical/Evidence/Wiki Syncs/` is explicitly excluded from source
discovery, coverage enumeration, ingestion, and source-immutability hashing
across `wiki/wiki-schema.md` and `wiki/coverage-contract.json`.
