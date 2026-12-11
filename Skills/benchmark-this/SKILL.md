---
name: benchmark-this
description: Compare active Buzz or OpenBot models and effort levels and optional candidates against Artificial Analysis, preserve dated native charts and an Excel, PowerPoint, and Markdown benchmark package, and report subscription-aware seat recommendations. Use for /benchmark-this, benchmark this, run benchmarks, compare Buzz models, check Artificial Analysis, and equivalent benchmark requests.
---

# Benchmark This

## Intake and source discovery

1. Read the execution workspace's contracts. Resolve the Buzz hub from workspace context (on Uzo's machine, `C:\Users\Admin\Uzzys Universe`). Load `Archive/Live/Documentation/Personal/Buzz/3.) Buzz Agent Instructions.md` (Doc 3). Read the current roster table under **Current Roster State**, using Seat, Agent, Model, Effort, and Lab. Preserve the exact configured Model and Effort fields, including provider model identifiers that contain a suffix. Exclude explicitly designated seatless test agents. Never read credential stores or infer active seats from narrative history. Use the generator's `--roster` to check the manifest covers every active seat without a count assumption.
2. Collect optional exact candidate model/effort pairs. A saved Artificial Analysis list, such as Uzzy 1, is optional when already signed in. Check it read-only and reconcile it to Doc 3 and requested candidates. Offer a concise list of major newly published frontier variants since the prior run when useful. Keep inactive candidates distinct from incumbent seats.
3. Read the dated subscription/quota evidence relevant to the evaluated models in `Archive/Live/Documentation/Personal/Buzz/4.) Buzz Logistics.md` (Doc 4). Avoid credential instructions and values. Confirm missing, conflicting, or stale plan, pool and refresh-window evidence with the user before recommending a change. Until confirmed record it as unverified. Check separately for Google AI Pro's Gemini, Claude/GPT, and Argon pools, ChatGPT Plus's weekly Codex allowance, and Claude Pro's five-hour and weekly caps where relevant. Treat these as examples to verify per run. Record the source and as-of date for each pool. Do not convert Artificial Analysis USD/task into subscription burn, limits, or a user's cash cost. Capture measured quota deltas separately if available.

## OpenBot Mode

Runs when this skill is invoked inside OpenBot. The intake steps above are Buzz Mode and stay unchanged; everything after them is the same in both modes except these three points:

1. **Seats:** read the `## Roster` table of `Archive/Live/Documentation/Personal/OpenBot/2.) OpenBot Agent Roster.md` in place of Doc 3, using Agent, Seat, Provider, and MxEL (`<model> <effort>`). Provider is the Lab, because subscription pools are per provider: an Antigravity seat running a Claude model draws on Antigravity's pool. Pass that file to `--list-roster` and `--roster`; the generator recognizes it. Never read `openbot.db` or credentials for this.
2. **Quota evidence:** OpenBot seats use the same subscriptions as Buzz, so read Doc 4 under the same rules (dated, unverified until confirmed). The OpenBot Logistics doc holds no quota evidence.
3. **Labels:** set `"platform": "openbot"` in the run manifest, so the workbook's seat sheet, the deck name, and the seat-verdict headings say OpenBot. Without it they say Buzz, as before.

## Collect benchmark evidence

Prefer the host's in-app browser when available and use its normal controls on [Artificial Analysis](https://artificialanalysis.ai/) to read metrics and export native PNGs. Browser capability, sign-in, and saved lists are optional. If an access gate or lack of capability prevents collection, use attributable first-party source pages, web fetch/search or user-provided CSV/PNG exports. Ask for missing exports when needed and continue with sourced partial data if useful. Never bypass CAPTCHA, rate limits, or other access controls. Do not pass off a generated plot or screenshot as a native export.

Use the following order for chart exports. Use the actual published version in the run data. Preserve gaps and identify retired or replaced chart slots without silently substituting a different version.

1. FrontierCode-AA 2.0
2. Terminal-Bench 4.0
3. AA-AnalystAgent
4. Artificial Analysis Intelligence Index
5. Intelligence Index vs. Cost per Task
6. AA-Briefcase v1.1
7. AutomationBench-AA
8. AA-Omniscience v1.1
9. GDP.pdf

For each exact model/effort and evaluation collect the score and unit, USD/task, output tokens, and time/task in minutes together where published. Keep the source URL, version, and observation date. Use an explicit runtime-variant to publisher-variant mapping only when supported by evidence. Use null / `N/A` for unavailable metrics and leave unverified matches unscored. The cost scatter uses the comparable Intelligence Index observation. Do not mix per-evaluation cost, time, or score units with index aggregates. Check for evaluation drift against the previous run and `Archive/Live/Documentation/Personal/Buzz/1.) AI Model Benchmark Terminology.md` (or the hub's maintained terminology reference). Flag a major undocumented evaluation and offer `/terminology-this`.

## Analyze and recommend

Use the five baseline-derived, editable profiles in `references/run-data.md`. Normalize within the current cohort and only within a benchmark's matching version and unit. Missing positively weighted scores leave that role unranked. A tied measured cohort maps to 50. Rank the chat summary by Daily descending with unranked rows last. Flag mixed effort prominently, and prefer same-effort comparisons for recommendations. Treat roughly one percentage point on percentage-based scores as a noise heuristic, not a statistical interval. Consult publisher uncertainty or repeated observations when available. Do not convert that heuristic to one point on unrelated scales. State the compared cohort and why variants were excluded.

For each active seat use its relevant role profile, comparable quality, API cost and latency, and current subscription pool evidence. Record a source-backed reason for Keep, Upgrade, Trial, Retire, or Watchlist. Use Watchlist or qualified Keep where missing quality comparisons or missing/stale quota evidence would change the decision. Keep roster changes advisory and route separately approved changes to `team-agent-manager`. Never edit Buzz configuration, managed-agents.json, the Buzz nest AGENTS.md, or Doc 3.

Compare with the newest prior dated run when it exists. Pass its generated workbook or a sourced structured transcription (JSON) when the prior run used the legacy workbook format. Match model, effort, benchmark, version, and units, and compare raw observations. List added, removed, unavailable, or changed-version observations separately. Do not compare normalized rankings across different cohorts. If prior evidence is unavailable, state the precise limitation instead of constructing numbers.

## Generate and preserve

Complete the Exact Model Attribution gate before creating the first durable output. Prepare the UTF-8 manifest and any native exports under the execution workspace's authorized `tmp/`. Supply the resolved markdown-table-aligner helper path and truthful current-run provenance. Read `references/run-data.md` for schema, usage and validation.

Publish into matching fresh `Archive/Historical/Benchmarks/{Images,Data}/<YYYY-MM-DD - Topic>/` folders in the hub. Number each native PNG with its original slot (`1.)` through `9.)`). If the dated folder already exists in either tree, agree on a distinct run topic or use a numbered run suffix on both. Preserve every prior run. Record absent exports and their reasons in the report.

Produce these three dated deliverables:

1. `1.) AI Model x Effort Benchmark Workbook (<YYYY-MM-DD>).xlsx` with Raw Scores, Normalized, Role Scores, Cost Speed Pareto, Buzz Seat Mapping, and Run-over-Run Delta when applicable. Preserve live Excel formulas and editable role weights.
2. `2.) AI Model x Effort Analysis & Buzz Roster Deck (<YYYY-MM-DD>).pptx` with benchmark evidence, key native PNGs, a generated comparison chart when data permits, and seat recommendations.
3. `3.) AI Model x Effort Benchmark Report (<YYYY-MM-DD>).md` with sources, coverage, the comparison table, seat verdicts, changes, and provenance.

The report opens with the title, date and topic, followed immediately by `Agent Provenance` (Field/Value in order: Content owner, Original writing agent, Original writing LLM, Created, Artifact role). Its final section is the append-only `Agent Change Log` with Date and Time, Agent, Model, Action, Scope. Use a machine clock reading in `YYYY-MM-DD-HH:mm:ss`. Never rewrite historical rows. A report that adds a completion checklist must carry an initially empty `## Feedback Section` immediately before the log, then append numbered `### Feedback N - date - agent - descriptor` entries as needed. Workbook and deck include the same origin metadata and creation event in their native formats.

## Send the summary

Send the visible Markdown table as chat content, not as a screenshot or attachment. Use, in order, **Model x Effort | Daily | Coder | Ops / COO | Research | Briefcase | $/Task | Min**. Use the generator's printed summary, sorted by Daily (highest first), single-decimal 0-100 role scores, two-decimal API dollars, single-decimal minutes, and N/A for missing numbers. Lead with the cohort and short comparison caveats. Beneath the table, include dated, sourced quota notes for associated models or pools, then one verdict per seat and key comparable changes since the previous run. Link the full dated outputs and note missing evidence. Send through the current Buzz thread when invoked there.

## Deterministic Markdown Table Aligner Integration

Require `markdown-table-aligner`. At the Markdown file ownership boundary, run its read-only `check` on the semantic report before publishing. The generator exits on a nonzero result. For only safe padding findings, invoke `format` into a distinct nonexistent staged path, review and adopt it, and re-run `check`. Correct overflow or malformed data at the source. Never silently substitute raw pipe offsets for the check. Chat uses the same verified table as the report.

## Markdown Table Alignment

All Markdown tables must be visually pipe-aligned. Cap every cell at 80 characters, including any overflow marker. If a cell's full content would exceed 80 characters, truncate it at the nearest word boundary within the cap, append a pointer such as `-> see note [row-id]` (using that row's own identifier), and place the full original text as a plain note directly below the table, keyed by that same identifier. Pad columns so the table is aligned in a monospaced raw-text or Markdown view. Rendered visual alignment is authoritative. Raw pipe indices are diagnostic only because Unicode display width (for example emoji, arrows, or wide glyphs) can differ from raw character counts. Do not flag or rework a table solely because raw pipe indices differ when the rendered table is visually aligned. Visibly uneven columns, malformed separators, or cells above 80 characters still fail. Prefer ASCII-only characters (`->`, `--`, `...`) inside table cells. When a table exceeds approximately 160 characters in total width (anything up to 175 passes), narrow the columns and move detail into notes so the table renders on a single line without word-wrapping.

**Validation check.** Inspect the produced table's column order, ASCII alignment, cell cap, note pointers and width. Validate table-bearing files with the deterministic helper. Confirm the report's provenance and change log and workbook/deck origin records. Validate the folder with `quick_validate.py` using `python -X utf8` and separate stdout/stderr, taking success from exit 0. Run the bundled deterministic fixture under the workspace's `tmp/` using the commands in the reference before handoff.

## Exact Model Attribution

Before this skill creates or materially edits the first first-party durable artifact in a session, invoke `exact-model-confirmation-gate`. The gate must finish before any new `Original writing LLM` or current-run Agent Change Log `Model` value is written.

- Reuse the gate's verified identity for later durable-artifact writes while the exact model context, acting agent, task or thread, and execution environment remain unchanged. Do not ask again during that stable session.
- If authoritative current runtime or session evidence cannot establish the exact model, stop before the first write and ask the user once. Cache a valid answer only for the current stable session.
- Invalidate prospectively when the user reports a model change or authoritative evidence shows that the model, agent, task or thread, or execution environment changed. Never rewrite historical provenance or change-log rows.
- Keep reasoning effort, service tier, provider, model family, and agent family separate from exact identity. Reject labels such as `Medium`, `Priority`, `OpenAI`, `GPT-5`, and `Codex Agent` as substitutes for a full model identity.
- Do not inspect configuration, environment data, credentials, logs, transcripts, or unrelated files by default. Only the gate's genuinely unavoidable file-backed branch may invoke `tread-lightly`, request one model field, and accept it only when it authoritatively identifies the current session. This skill does not gain a blanket `tread-lightly` dependency.
- Use `Not recorded` only when no interactive user is available, the user cannot identify the model, or exact identity remains safely unresolvable after the permitted attempt.

If `exact-model-confirmation-gate` is unavailable and no verified stable-session result already exists, fail closed before the artifact write rather than guessing, silently using `Not recorded`, or performing broader discovery.

**Validation check:** Confirm the dependency is named in this skill and its README; the canonical caller block is byte-identical to `exact-model-confirmation-gate/references/canonical-caller-block.md`; first-write blocking, one-time confirmation, stable-session reuse, proactive change, context invalidation, identity separation, targeted lookup, unresolved fallback, and append-only history pass the shared deterministic suite; and no historical row was rewritten.
