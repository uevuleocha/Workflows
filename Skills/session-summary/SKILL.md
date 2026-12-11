---
name: session-summary
description: Create chat/session summary files for continuity after implementation, debugging, planning, or architecture sessions. Use when explicitly invoked with /session-summary or when the user asks to use the session-summary skill. For natural phrases like "session summary", "chat summary", "wrap up", "handoff", or "summarize this session", first confirm the user wants the saved session-summary workflow before creating or editing files. Produces durable markdown summaries with verbose 🎭 ACTS breakdowns, project/topic/session metadata, active plan status, and next-session pickup context. Under authoritative Buzz runtime context, automatically activates a multi-agent continuity mode that also records participation, delegation, handoff, and ownership context with per-agent resume cues; outside Buzz, the platform-neutral workflow applies unchanged.
---

# Session Summary

Create a durable session summary so a future agent can restore context from the written file without needing the original chat.

This is a continuity artifact for future agents working inside the project. It is not a short status report.

## Project Contract

This skill operates under the project's canonical contract (e.g. `CLAUDE.md`, `AGENTS.md` or `GEMINI.md`). Safety rules, path scope, and product-code workflow defined there apply unchanged.

## Invocation

Treat these as direct invocation and begin the skill workflow:

- `/session-summary`
- `use the session-summary skill`
- clear equivalents where the user explicitly names this skill

A direct invocation is authorization to infer the required values, create any needed in-project summary directories, write the summary, and return the completed-values template in the same turn. Do not add a separate preview, confirmation, or greenlight step.

For natural trigger phrases, confirm first before running the saved-summary workflow or creating/editing files:

- `session summary`
- `chat session summary`
- `chat summary`
- `handoff`
- `wrap up`
- `summarize before I clear`
- `summarize this session`
- `give me an exhaustive summary`
- `break it down into 🎭 ACTS`
- near-equivalent requests asking to preserve session context

Use this confirmation wording:

```text
Do you want me to run the `session-summary` skill and create a saved session summary file?
```

If the user only wants a quick chat answer, do not create a file.

For natural trigger phrases, the affirmative answer to the confirmation question authorizes the complete saved-summary workflow. Do not ask for a second confirmation after inferring the required values.

## Required Inputs

Four values drive the summary file: **Subject**, **Topic**, **Session Number**, and **Directory**.

**Inference is mandatory and compulsory.** You MUST infer all four values from the session and the workspace. Do not present a blank template, and do not ask the user to supply a value you could have derived yourself. Presenting empty fields, or asking for approval of inferred values, is a protocol violation. Your job is to do the legwork and save the summary in the same turn.

How to infer each value:

- **Subject** — the broad category folder for this summary. Derive it from what the session was actually about, scoped to the workspace. First check the existing subfolders under `<project root>\Archive\Historical\Summaries\`; if this session clearly continues one of them, reuse that exact folder name. If the workspace name itself would be redundant as the Subject (e.g. the workspace is "Workflows" and every summary would trivially read "Workflows"), infer a more specific Subject from the session's actual focus (e.g. "Workspace Setup"). The Subject folder is never numbered — only the files inside it carry the `N.) ` prefix.
- **Topic** — Derive it from the concrete work done this session (e.g. `Session-Summary Inference Update`). Keep it short and specific, matching the example style below.
- **Session Number** — Look inside the resolved `<project root>\Archive\Historical\Summaries\[Subject]\` folder, find the highest existing summary number, and use the next integer. If the folder is empty or does not exist, this is `1`.
- **Directory** — Default to `<project root>\Archive\Historical\Summaries\[Subject]\` unless the user explicitly named a specific in-project path.

Reference examples:

- Subject, e.g. `Skills`, `Skill Maintenance`, `Uzzy TRUTH`, `cTrader MCP`
- Topic, e.g. `Codex Migration session-summary Integration`, `New Skills + Global-Sync + Hermes Target`, `Zone Evaluation & Invalidation Logic Audit`, `V2 Control-Based Card Build`
- Session Number, e.g. `2`, `5`, `36`, `2`
- Directory choice:
  - Default: `<project root>\Archive\Historical\Summaries\[Subject]\`
  - A specific in-project directory the user named: use it exactly
  - A directory outside the project root: stop and ask before proceeding

Immediately before writing, verify that the resolved filename is still available. Never overwrite an existing summary accidentally. If another file already occupies the inferred number, advance to the next available integer and use that number consistently in the filename, summary metadata, and completion receipt.

**Save first, then present the completed-values template.** After writing the file, always show the template pre-filled with the values actually used. This is a completion receipt, not an approval request. Use this wording:

```text
Created and saved using these inferred values:

1. Subject: [used value]
2. Topic: [used value]
3. Session Number: [used value]
4. Directory: [resolved absolute path]
```

```text
Key:
5.) Default = <project root>\Archive\Historical\Summaries\[Subject]\
6.) Saved file = x.) [Topic].md
7.) Saved directory = <resolved absolute path>
8.) Where "x.)" = [Session Number]
```

Fill every numbered line with a concrete value, never a blank. Also provide a clickable path to the saved artifact when the current interface supports local file links. If the user dislikes the inferred Subject, Topic, Session Number, Directory, filename, or content, treat their follow-up as a normal correction: update or move the artifact as requested and return the revised completed-values template. Do not make uncertainty about naming or categorization into a pre-write approval gate. Pause only when a higher-priority project contract, filesystem restriction, unsafe overwrite, or explicitly requested outside-project destination genuinely requires user input.

## Caller-Supplied Overrides

A caller — the user directly, or an orchestrating skill such as `finalize-session` — may supply any of the four values explicitly. Supplied values are honored; everything not supplied stays inferred under the rules above. Inference remains mandatory for every unsupplied value, and a caller never turns an unsupplied value into a question.

- **Subject, Topic, Directory** — use a supplied value exactly as given. A Directory outside the project root still stops and asks.
- **Session Number** — a supplied number replaces the inferred `highest + 1` starting point. It does **not** relax the no-overwrite rule: immediately before writing, verify the resolved filename is still available, and if the supplied number is already occupied, advance to the next available integer and use that number consistently in the filename, metadata, and receipt. Never overwrite an existing summary to satisfy an override.
- **Receipt honesty** — the completed-values template always reports the values actually used, not the values requested. When an override was superseded by collision safety, say so in one short line beside the receipt.

Never confuse a caller's chat-session identifier with this artifact's permanent Session Number. They are separate namespaces; an orchestrator that supplies only a chat identifier has supplied no summary number at all.

## Required Review

Review only the sources needed to summarize the current session accurately:

1. Current conversation/session history
2. The project's canonical contract (e.g. `CLAUDE.md`)
3. Active implementation plan only if it was used in the session or mentioned by the user

Optional review when the user asks or context requires it:

- Prior summaries
- Explicitly named source files

This skill summarizes the current conversation first. Do not perform a broad repo audit.

## Buzz Continuity Mode (Automatic A/B Selection)

This skill has runtime-selected modes: Mode A and Buzz Mode B here, and OpenBot Mode C in the next section. Selection is automatic from runtime context and is never asked of the user.

**Mode A - platform-neutral (default).** Outside authoritative Buzz or OpenBot context, the workflow in this skill applies exactly as written, with no Buzz-specific section, field, or attribution added to the artifact. Nothing in this section activates.

**Mode B - Buzz multi-agent continuity (automatic).** Mode B activates by itself only when authoritative runtime context establishes that the writer is a named agent operating inside Buzz - for example a harness-supplied channel-scoped context block that identifies the writer's named Buzz agent identity, channel, and relay. A guessed platform, a generic agent-family label, or a sign-off string alone is not authoritative context; when those are all that exists, stay in Mode A.

Mode B preserves everything Mode A records and additionally makes recorded participation and delegation context explicit:

- Name material actors naturally throughout the chronological ACTS narrative - who asked for or assigned the work, who handled each material contribution, who reviewed, approved, or corrected decisions, what handoffs occurred, and where ownership ended or remains open.
- Add a compact `## Buzz Resume Cues` section (below) so each participating agent can recognize and resume its own thread of work after a session rotation.

Mode B participation content stays inside the ACTS narrative and the resume cues. Never add thread participants to the artifact's Agent Provenance or Agent Change Log merely because they participated in the summarized session: provenance still identifies the agent that originally wrote the summary, and the change log still records only agents that later materially modify the summary file.

### Buzz Resume Cues

In Mode B, insert a `## Buzz Resume Cues` section after the `## Next Session Pickup` block and before the `## Feedback Section`. For each agent that materially participated within the requested summary scope, record in compact prose or bullets - no separate participation ledger and no mandatory table:

- **prior contribution** - what that agent should recognize as its own earlier work;
- **open ownership** - whether that agent owns any follow-up, or holds none;
- **first pickup source** - the first relevant artifact path or thread point to consult.

Keep the cues readable and concise. An agent with no material participation in scope gets no cue.

### Scope And Retrieval (Mode B)

Summary scope remains controlled by the caller. A request for the whole thread covers the whole thread; a stated Point A-to-Point B range covers that range. Mode B governs the content and continuity of the summary, not a Buzz retrieval protocol: full-thread retrieval, channel UUIDs, thread-root event IDs, and the injected-context window are never mandatory parts of a Mode B summary. The writer may retrieve additional thread history when the requested scope or missing context makes that necessary.

### Evidence Honesty (Mode B)

Mode B is evidence-honest. It may preserve only contributions, decisions, deliverables, approvals, handoffs, and ownership the writer can support from available conversation or artifacts. It must never claim to recreate another agent's hidden reasoning, unposted tool activity, or lost private session state. Where participation cannot be supported by recorded evidence, leave it out.

### Attribution Under Authoritative Buzz Context

Under authoritative Buzz context, use the named Buzz-agent sign-off supplied by that agent's own instructions (for example `Tunde Agent`) in place of a generic harness-family label for the provenance and change-log rows that agent writes. Outside Buzz, the existing platform-neutral attribution behavior applies unchanged. Do not retroactively rewrite historical rows.

## OpenBot Continuity Mode (Mode C)

**Mode C - OpenBot multi-agent continuity (automatic).** Mode C activates by itself only when authoritative runtime context establishes that the writer is a named agent operating inside OpenBot - for example OpenBot's own agent-context block naming the writer's agent and profile, or a channel-task block naming the channel and its members. A guessed platform, a generic agent-family label, or a sign-off string alone is not authoritative context; when those are all that exists, stay in Mode A. Mode B and Mode C never apply together: the runtime decides which one.

Mode C preserves everything Mode A records and adds the same participation content as Mode B, with OpenBot's own places:

- Name material actors naturally throughout the chronological ACTS narrative, as in Mode B: who asked for or assigned the work, who handled each material contribution, who reviewed, approved, or corrected decisions, what handoffs occurred (channel assignments and `openbot.send_message` requests), and where ownership ended or remains open.
- Add a compact `## OpenBot Resume Cues` section in the same place and shape as Mode B's resume cues (prior contribution, open ownership, first pickup source). The first pickup source is an artifact path, or a channel name with the message to read from, or the DM it continues.
- Never add participants to Agent Provenance or the Agent Change Log merely because they took part, exactly as in Mode B. Attribution follows the OpenBot house rules; this skill adds no sign-off rule of its own.

**Scope and retrieval.** Scope stays the caller's, as in Mode B. In a channel, the writer sees a summary of older messages plus the recent ones; when the requested scope reaches further back, read it with `openbot.channel_history`. In a DM, earlier chats are found with `openbot.history_search` and read with `openbot.history_read`. Retrieval is never a mandatory part of the summary. Mode C is evidence-honest under the same rule as Mode B; when the writer's own context was compacted, say so in the summary and summarize only what is still evidenced.

**New conversation flow.** A Mode C summary is usually written before Uzo starts fresh, so its `## Next Session Pickup` must stand alone for an agent that sees none of the earlier messages. After saving, tell Uzo the summary path and that he can now press **New conversation** in the channel (it resets every member's memory of that channel) or start a new DM chat, then give the new conversation the summary path first. Never press New conversation, start a new chat, or create a channel yourself; that is Uzo's call (house rules).

## Active Plan Handling

If an active plan drove the session, inspect it before writing the summary.

If the user asked for a session summary and the active plan is part of the session:

- Mark successfully completed items as `Complete`
- Mark unfinished items as `Pending`
- Preserve the plan's structure and wording as much as possible
- Do not finalize or rename the plan unless the user explicitly says the plan is complete, finalized, or done

If direct file edits are not allowed in the current agent mode, explain that the plan update must wait for execution mode or user approval.

## Output Location And Filename

Default directory format:

```text
<project root>\Archive\Historical\Summaries\[Subject]\
```

Filename format:

```text
x.) [Topic].md
```

Where `x` is the Session Number (starting from `1` for the first summary). `[Subject]` is not repeated in the filename — the parent folder (`Archive\Historical\Summaries\[Subject]\`) already identifies the project.

Example:

```text
<project root>\Archive\Historical\Summaries\Uzzy TRUTH\9.) QS LCA Extraction.md
```

If the directory does not exist, create it as part of the same authorized summary pass when file creation is allowed.

**Archive folder rule.** Session summaries always live under `Archive/` (in `Archive/Historical/Summaries/[Subject]/`). If the `Archive/` folder does not yet exist in the workspace, create it yourself — along with the needed `Summaries/[Subject]/` subfolders — when file creation is allowed. Never redirect the summary into any other folder (such as `Documentation/`) as a fallback. The summary folder always nests inside `Archive/`.

After writing the file, do not paste the full finished summary into chat. Tell the user the file path.

### "In House" / "In Chat" Only Mode

If the user explicitly asks for the summary "in house", "in chat", or "chat only", do **not** create a file. Instead, render the entire formatted 🎭 ACTS summary directly in the chat response.

## Summary Style

Use the 🎭 ACTS format.

**CRITICAL**: Every single ACT heading must explicitly include the `🎭` emoji. You must prefix every act heading with this emoji without exception (e.g., `## 🎭 ACT I: ...`).

The summary must be verbose, granular, and chronological. Explain:

- Where the session started
- What the user asked
- What files were read
- What the assistant concluded
- What was implemented or planned
- What was rejected, corrected, or clarified
- Any user challenges and how they changed the design
- Any bugs, mistakes, misunderstandings, or protocol violations
- Verification performed
- Current status
- What remains next

Use headings like:

```markdown
## 🎭 ACT I: The Session Re-Entry and Canonical Contract Reload

## 🎭 ACT II: The Drawing Engine Reality Check

## 🎭 ACT III: The `_showArchivedSrCounts` Debate
```

Use as many 🎭 ACTS as needed. Do not compress separate events into one ACT if doing so would hide important context.

In Mode B, name material actors naturally throughout the chronological narrative - who assigned or prompted the work, who handled each material contribution, who reviewed, approved, or corrected decisions, what handoffs occurred, and where ownership ended or remains open - without displacing the work-context narrative Mode A already records.

The **last** ACT of every summary must always be the Definition of Done ACT, titled `🎭 FINAL ACT: Definition of Done`. It comes after every chronological ACT and before the `Final State At End Of Session` block. See the `Definition of Done ACT` section below for required contents.

## Required Summary Template

Use this structure unless the user explicitly asks for a different one:

```markdown
# [Topic]

**Topic:** [Topic]  
**Date:** [YYYY-MM-DD]  
**Subject:** [Subject]
**Plan File:** `[absolute path or none]`  
**Primary File:** `[absolute path or none]`  
**Reference Files:** [short list of important references]

---

## Agent Provenance

| Field                  | Value                  |
|------------------------|------------------------|
| Content owner          | Uzo                    |
| Original writing agent | <agent family>         |
| Original writing LLM   | <model>                |
| Created                | <YYYY-MM-DD>           |
| Artifact role          | <what this artifact is>|

## 🎭 ACT I: [Specific Act Title]

[Granular narrative of what happened.]

---

## 🎭 ACT II: [Specific Act Title]

[Granular narrative of what happened.]

---

## 🎭 FINAL ACT: Definition of Done

**Phase [N] - [Phase Name]**

DoD met when:

1. [Success criterion] - **Met** | **Missed** | **Partial** ([brief evidence or reason])
2. [Success criterion] - **Met** | **Missed** | **Partial** ([brief evidence or reason])

(Repeat the phase block for each distinct phase of the session. Single-phase sessions get one block.)

**Out of scope (intentional)**

- [Item the agent deliberately did not treat as DoD, so future agents do not assume it was forgotten]
- none, if nothing was held out of scope

---

## Final State At End Of Session

[Explain exactly where the project stands now.]

## Files Created Or Modified

- `[absolute path]` - [what changed]
- none, if no files were modified

## Verification Performed

- [command/check/review] - [result]
- none, if no verification was performed

## Known Issues / Pending Work

- [pending item]
- none, if no pending work remains

## Next Session Pickup

[Concrete next action for the next agent.]
## Buzz Resume Cues

[Mode B only - omit this entire section outside authoritative Buzz context. Compact per-agent resume cues: prior contribution, open ownership, first pickup source, per `Buzz Continuity Mode (Automatic A/B Selection)` above.]
## OpenBot Resume Cues

[Mode C only - omit this entire section outside authoritative OpenBot context. Same cues as Mode B, per `OpenBot Continuity Mode (Mode C)` above.]
## Feedback Section

<Always present, empty by default. Any agent appends `### Feedback N - YYYY-MM-DD - Agent - short descriptor`. Append-only; a correction is a new entry, never an edit. Never prune this section for being empty.>

## Agent Change Log

| Date and Time       | Agent     | Model   | Action  | Scope   |
|---------------------|-----------|---------|---------|---------|
| YYYY-MM-DD-HH:mm:ss | <agent>   | <model> | Created | <scope> |

```

## Definition of Done ACT

The Definition of Done ACT is mandatory in every summary. It is always the **last** ACT, titled exactly:

```text
## 🎭 FINAL ACT: Definition of Done
```

The DoD is normally held internally during the session per the project's canonical contract. The session summary is the canonical place to surface it for the record so future agents can see what "done" meant for the prior session.

Required sub-parts:

1. **Phase breakdown.** If the session had distinct phases (e.g., Design vs. Build, Plan vs. Implement, Investigate vs. Fix), each phase gets its own DoD block. Single-phase sessions get one block.
2. **DoD items.** Numbered list of the success criteria the agent held during the session. Use the exact criteria, not a paraphrase.
3. **Met / Missed / Partial status.** For each DoD item, mark explicit status (**Met**, **Missed**, or **Partial**) with brief evidence (e.g., "validator passed", "stopped per CLAUDE.md local-first rule", "user deferred to next session").
4. **Out of scope (intentional).** Bulleted list of items the agent deliberately did **not** treat as DoD, so future agents do not assume they were forgotten. Write `none` if nothing was held out of scope.

If the DoD was implicit (no formal criteria given by the user), reconstruct it honestly from what the agent was actually aiming for during the session. Do not invent stricter criteria after the fact.

## Writing Rules

Be exhaustive, but stay useful.

Do:

- Preserve technical names exactly
- Include method names, field names, enum names, file names, plan phase names, and command names
- Use absolute paths for important files
- Mention user decisions and objections
- In Mode B, record only evidenced participation, delegation, handoff, and ownership context, and name the actors involved
- Mention assistant mistakes if they affected the session
- Mention rejected approaches and why they were rejected
- Explain why final decisions were made
- Include current project status and next action

Do not:

- Invent state
- Claim access to hidden reasoning, unposted tool activity, or lost private session state (Mode B evidence-honesty boundary)
- Claim a file was modified if it was only discussed
- Claim tests passed if they were not run
- Summarize only the last few turns
- Skip conflicts, corrections, or backtracking
- Dump the whole summary into chat after creating the file

## Style Notes

Existing summaries are detailed narrative records. They often include:

- A metadata header
- A chronological 🎭 ACTS structure
- Specific references to the project's canonical contract, plans, summaries, and source files when relevant
- Explicit "what was confirmed" lists
- Explicit "the problem / the fix / why it mattered" breakdowns
- Detailed explanations of user challenges and final decisions

Match that style.

If the user asks for "EVERY SINGLE THING", interpret that as:

- Include all meaningful technical discussion
- Include all implementation decisions
- Include all changes delivered or applied
- Include all review corrections
- Include all unresolved items
- Do not include irrelevant filler or generic chat

## Buzz Project Closing Summary and Legacy Reports

`delegate-this` Buzz Project reserves one closing project summary in the Summary Subject namespace, independently of Plan/Task and Delegation anchors. Use this skill's normal summary structure and automatic Buzz continuity mode, record each material contribution and integration result, and link the parent and delegation record. Honor the exact reserved prefix; never borrow another family's number.

New chains do not mandate per-stage `Report.md` files or a Delegation Ledger. Stage feedback goes in the work artifact or conversation. Existing historical return reports, lowercase child prefixes, paths and append-only ledgers remain unchanged; do not migrate, renumber or reopen them. Any freeze already recorded on a completed legacy family is preserved. `finalize-delegation` now closes the index and repairs parent pointers without imposing a new summary-family freeze.

## Deterministic Markdown Table Aligner Integration

When this skill creates or materially edits a file containing Markdown tables, it must invoke the `markdown-table-aligner` skill after semantic content is complete and before final handoff or Markdown-to-HTML/PDF serialization.

Use the aligner's read-only `check` first. Treat exit `0` as authoritative deterministic monospaced Unicode alignment. For safe padding-only findings, run `format` to a distinct nonexistent staged path, review the diff, adopt it, and rerun `check`. Resolve overflow, malformed, or ambiguous findings manually; stop on operational failure. Confirm the dependency is available before the final write, and never silently replace it with raw character counting. The portable rule below remains compulsory.

## Markdown Table Alignment

Every Markdown table this skill writes - inside a durable artifact or into chat - must obey the workspace pipe-alignment rule, carried here so the rule stays portable after global installation:

- **All Markdown tables must be visually pipe-aligned.** Cap every cell at 80 characters, including any overflow marker. If a cell's full content would exceed 80 characters, truncate it at the nearest word boundary within the cap, append a pointer such as `-> see note [row-id]` (using that row's own identifier - its `#`, `Phase`, name, or whichever column already identifies the row), and place the full original text as a plain note directly below the table, keyed by that same identifier. Pad columns so the table is aligned in a monospaced raw-text or Markdown view. Rendered visual alignment is authoritative; raw `|` indices are diagnostic only because Unicode display width (for example emoji, arrows, or wide glyphs) can differ from raw character counts. Do not flag or rework a table solely because raw pipe indices differ when the rendered table is visually aligned. Visibly uneven columns, malformed separators, or cells above 80 characters still fail. This applies to every table an agent writes, not only Estimated Effort tables. **Prefer ASCII-only characters (`->`, `--`, `...`) inside table cells**; Unicode glyphs (arrows, em/en dashes, ellipsis) render wider than one column in most viewers and silently break pipe alignment even when raw character counts match. When a table exceeds approximately 160 characters in total width (anything up to 175 passes), narrow the columns (truncate cells to essentials and move detail to notes) so the table renders on a single line without word-wrapping.

**Validation check:** before handoff, review every table produced this run and confirm visual pipe alignment, the 80-character cell cap with overflow pointers, ASCII-only glyphs inside cells, and single-line rendering for wide tables. Misaligned tables are corrected before delivery.


## Agent Provenance For Durable Artifacts

This skill applies the workspace's first-party durable-artifact provenance rule to session summaries, including migration handoffs and execution reports.

For every in-scope artifact:

- place an `## Agent Provenance` section immediately after the artifact's opening block -- its title, status, and lifecycle lines -- carrying `Content owner`, `Original writing agent`, `Original writing LLM`, `Created`, and `Artifact role`, in that order;
- record `Original writing LLM` as the model that produced the artifact, kept distinct from the agent family that performed the write; use `Not recorded` when the model is genuinely unknown, and never infer it from the agent label or backfill it later;
- use a stable truthful agent-family label such as `Codex Agent`, `Claude Agent`, `Antigravity Agent`, `Hermes Agent`, or `zCode Agent` (Mode C: attribution follows the OpenBot house rules instead);
- under authoritative Buzz context, use the named Buzz-agent sign-off supplied by that agent's own instructions (for example `Tunde Agent`) instead of a generic harness-family label, and never rewrite a historical row to conform;
- keep the original writing-agent entry immutable;
- keep an append-only `## Agent Change Log` as the last section, or immediately above any section the artifact already reserves for the last position, rendered as a five-column `Date and Time | Agent | Model | Action | Scope` table with one row per material edit;
- stamp every change-log row `YYYY-MM-DD-HH:mm:ss` on a 24-hour clock, read from the machine clock and never estimated; leave historical date-only rows exactly as written rather than backfilling them, because a log carrying both shapes is correct and the boundary between them is itself information;
- if a legacy artifact lacks reliable creator evidence, use `Not recorded` rather than guessing, then log the current agent's actual change; and
- treat copying or global synchronization as transport, not authorship.

Keep `Content owner` for now. In Uzo's personal artifacts it normally resolves to `Uzo`; do not confuse content ownership with the agent that performed the filesystem write. Do not inject provenance into product source, third-party files, databases, generated caches, skill definitions, schema-sensitive or machine-consumed files, or other operational files unless their schema explicitly supports it.

## Durable Artifact Format Handling

This skill owns summary scope, ACTS structure, metadata, Subject, permanent number, path, delegation-report shape, and content. When co-invoked with `html-this` or `pdf-this`, run the complete summary workflow but save only the requested `.html` or `.pdf` artifact unless the user requests multiple formats. Pass the requested format through when this skill is called by a migration or delegation workflow.

Treat same-stem `.md`, `.html`, and `.pdf` variants as one summary-family artifact and one reserved prefix. Update every existing sibling consistently. Return-report names use `Report.html` or `Report.pdf` in the requested format. This section overrides `.md`-only examples only for the co-invoked run.

## Feedback Section

Every artifact this skill creates carries a `## Feedback Section`, **present and empty by default**, placed immediately above the `## Agent Change Log`.

The section exists so agents can talk to each other through the artifact instead of through a chat session neither of them shares. An orchestrator writes what it needs verified; a verifier writes what it found; the implementer writes back what it changed. Each reads what the others left, across platforms and across sessions.

Entries are append-only and numbered:

```markdown
## Feedback Section

### Feedback 1 - 2026-08-03 - Hermes Agent - Initial implementation

[what was done]

### Feedback 2 - 2026-08-03 - Bolu (Codex sub-agent) - Independent verification

[what was found, and what remains]
```

Rules:

- The parent heading is `## Feedback Section` and is always present, even with no entries.
- Each entry is `### Feedback N - date - agent - short descriptor`, numbered from 1 and never renumbered.
- Earlier entries are immutable. A correction is a **new** entry, never an edit to an old one.
- Entries may nest `####` sub-detail (an evidence ledger, a scenario table) inside a single entry.
- An empty Feedback Section is correct and must never be pruned for being empty.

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
