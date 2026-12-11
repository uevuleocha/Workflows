---
name: delegate-this
description: Run work through an agreed sequence of agents to completion. Buzz Chain is the default in Buzz and OpenBot Chain the default in OpenBot; Buzz Project and OpenBot Project coordinate a durable artifact family and dependency waves; Standalone Chain uses native subagents or explicit conversation handoffs. Routes via the current Roster, passes direct batons, uses verify-this for review, tests when selected, and escalates after three failed correction loops. Use for /delegate-this, delegate-this, delegate this, help me delegate this, split this between agents, delegate this across platforms, delegate this to subagents, or equivalents naming this workflow.
---

# Delegate This

Carry an objective from intake through implementation, selected review and testing, integration, and a final report to the user. Work can start from a raw objective, an evolved discussion, a plan/task, or a backlog. This is not limited to code or skills.

## Project Contract

Read the execution workspace's canonical contract and wrapper before acting. Preserve its safety rules, path scope, product constraints and authorization boundaries. Delegation grants no additional authority. Resolve the execution workspace before creating artifacts; when multiple roots are plausible, ask which owns the family. Do not hardcode a user's paths or agent roster.

## Invocation and Mode Selection

Accept `/delegate-this`, `delegate-this`, `use delegate-this`, `use the delegate-this skill`, `delegate this`, `help me delegate this`, `split this between agents`, `delegate this across platforms`, and `delegate this to subagents`. Discussion alone does not authorize dispatch or files.

An explicit invocation wins over automatic selection: `delegate-this chain` selects Buzz Chain, `delegate-this project` selects Buzz Project, and `delegate-this standalone` selects Standalone Chain. An explicit Project choice is already confirmation; do not ask again. A choice does not create missing transport capabilities: if a Buzz mode is requested outside Buzz, report the missing Buzz context/access and ask whether to switch, rather than silently changing modes.

Without an explicit choice, the actual platform selects Buzz versus standalone: default to Buzz Chain inside Buzz and Standalone Chain outside Buzz. Suggest Buzz Project for several deliverables or owners and obtain the user's yes before switching. Choose exactly one of three modes:

- **Buzz Chain (default in Buzz):** one job through a named sequence; a durable artifact is optional.
- **Buzz Project:** several deliverables or owners coordinated in dependency waves. Suggest it when warranted and confirm with the user before adopting it. It adds a parent plan/task and slim delegation record; reuse existing artifacts or create them through their owning skills.
- **Standalone Chain (outside Buzz):** the same sequence through available native subagents or explicit handoffs in the host conversation. A durable artifact is optional. Do not require Buzz access.

**Inside OpenBot** the platform pair is **OpenBot Chain** (default in OpenBot) and **OpenBot Project**, each a separate mode described under `OpenBot Chain` and `OpenBot Project` below; Standalone Chain stays available when the user asks for native subagents. In OpenBot, `delegate-this chain` selects OpenBot Chain and `delegate-this project` selects OpenBot Project; the Buzz modes never run inside OpenBot, and the OpenBot modes never run inside Buzz.

A pre-existing artifact is never required to invoke any mode. Buzz Project creates the tracking family when none exists; the other modes never manufacture a parent or record merely to dispatch. Detect actual capabilities, not assumed platform names. A request for cross-platform work uses explicit host handoffs if no direct transport exists; never claim an agent was contacted without delivery evidence.

## Required Intake

Infer answers already established in the conversation or artifacts. Resolve objective and done-when; workspace; selected mode; dispatcher, owner and stage agents; selected stages and reasons for omissions; file ownership and dependencies; feedback destination; current state; hard limits; and cold-start read-back anchor. Identify the user-facing final reporter. If an input materially affects authority or scope and cannot be inferred, ask only for that input.

An invocation requests the selected chain. The owner names the actual stages in the first handoff. Review always uses `verify-this`; testing applies when the task needs execution evidence. A user saying **full chain** requests build, independent review and test; define an appropriate test (including a paper walkthrough for prose) rather than silently skipping it. Owners may implement themselves, but must not describe their own self-check as independent review.

## Buzz Chain

1. The invoked agent is the dispatcher. Read the current Roster before routing; technical work goes through its technical owner, and other work through its matching owner. If no seat fits, do it yourself and explain. Do not invent an extra management hop when owner and dispatcher are the same agent.
2. The owner either builds or delegates. Publish the chosen route, stage agents, stage order, done-when, omissions and ownership in the first baton. The normal full route is builder -> reviewer -> tester -> owner -> dispatcher -> user. Bypass omitted stages directly to the next named recipient.
3. The builder implements and self-validates, records evidence, releases write ownership, and hands directly to the reviewer (or next selected stage). Name exact paths/worktree, HEAD and file hashes where applicable; never claim a check applies to a different state.
4. The reviewer loads and runs `verify-this` against the actual contract. On PASS, pass directly to the tester if selected, otherwise to the owner. CHANGES NEEDED returns to the builder. BLOCKED goes to the owner with the missing input; it is not a pass or a failed correction.
5. The tester runs the specified checks against the reviewed state. If state drift occurs, stop the success handoff and return for affected verification. PASS returns to the owner; failure returns findings to the builder under the correction-loop rule.
6. The owner integrates and checks the full objective, optionally performing an additional check when evidence warrants it. Report to the dispatcher with a callback mention. The dispatcher reports the result, evidence and unresolved work to the user. If owner and dispatcher coincide, report directly to the user.

### Correction loops

Carry `failed correction loops: 0/3` and the unresolved findings in every return and baton. An initial CHANGES NEEDED or test failure starts correction attempt 1; it does not yet count as a failed correction loop. One loop is a builder correction followed by the affected review/testing. Increment once when that correction is rejected, including a later test rejection after review passed. Keep the cumulative count across stages and cold starts; do not reset it when reviewer or tester changes. After the third failed correction loop, stop redispatching and escalate to the owner with all findings and evidence. The owner resolves scope or asks the user for a decision; no automatic fourth attempt. BLOCKED and transport failures do not increment this counter. Re-run affected review/testing after fixes; do not bypass a failed gate.

### Publication and routing

Every Buzz stage publishes its result using `buzz messages send` in the originating channel and current supplied reply destination. A final answer left only in a harness session is **not reported**. A completed stage mentions the next recipient, with exact display name and explicit pubkey when known; a completion callback mentions its delegator. Use one message when these can be combined. Ordinary progress does not need notification mentions.

Use the current turn's routing metadata, never a remembered reply ID. Preserve the cold-start anchor separately from the reply destination. Check send success and signed mention recipients; if sending fails, report the actual transport blocker through an available authorized surface and retain the result for retry. Do not claim handoff delivery. No timers, polling loops, or automatic stall detection; report an observed stall to the named owner.

## Baton and Feedback Contract

Use `references/baton-template.md`. Its seven fields are Task, Cold start, Resources, Expected state, Done when, Hard limits, Next baton. Carry route/stage, owner/dispatcher, feedback destination, failure count, write ownership and test requirements within those fields. Retain inapplicable fields with an explicit reason.

Cold agents must read from the named topic-start event before acting, fetching missing history when the injected window is insufficient. The anchor persists through every hop. Outside Buzz, use a transcript/message anchor or artifact section instead; if unavailable, provide a self-contained context recap and state that source history is unavailable.

When an artifact is in play, each stage appends its own numbered `### Feedback N - date - agent - stage` entry to its `## Feedback Section`, immediately above `## Agent Change Log`, and appends its own change-log row. Read the last number and allocate the next; never edit another entry or write on another agent's behalf. Serialize feedback writes and explicitly transfer ownership. Use an artifact's owning helper when required. Publish a short pointer and result in Buzz as well.

Without an artifact, publish the same feedback in the Buzz thread or, in Standalone Chain, in the host conversation. Include **Stage**, **Result**, **Evidence**, **Failed correction loops**, and **Next baton**. Verification also includes target and goals/DoD source using `verify-this`'s verdict vocabulary. Evidence names checks and exact state, not only assertions. Never create a file just because feedback is needed.

## Buzz Project

1. Confirm this mode unless explicitly selected already, and pin the execution workspace. Load `plan-this` / `task-this` as appropriate; reuse the parent when it clearly exists, otherwise create it with the established objective and let the user verify it before dispatch. A record always has at least one parent. A plan/task need not have a record.
2. Reconcile the backlog and divide deliverables into children. Assign one editor per file, dependencies, owners, integration responsibility and serial/parallel/mixed waves. Parallel work requires independent inputs and non-overlapping write ownership; shared feedback or index writes remain serialized.
3. Reserve the artifact family before dispatch using the numbering rules below. Invoke the owning plan/task/prompt skills for children. Each child identifies its parent, scope, deliverables, constraints, DoD, verification and next recipient. Never replace the parent objective with disconnected child work.
4. Create one slim record from `references/buzz-project-record-template.md` under `Archive/Live/Delegations/<Subject>/N.) <Topic>_dispatched.md`. Link every parent to it through `**Delegation:**`; the record names every parent and child. Add a missing pointer under Context within authorized scope.
5. Dispatch a Buzz Chain per child only when its wave prerequisites are evidenced. Use child-specific routes, feedback destinations and failure counters. Each chain's owner returns to the project integrator; this prevents each child from independently declaring the whole project complete. Child owners update their child artifacts; the single integrator owns the record index.
6. Integrate each returned result against the parent objective. Update only the index's state/evidence cells, append feedback/change-log entries and record authorized scope changes as new dated notes. Preserve original scopes and constraints. Status progresses Planned -> Dispatched -> Returned -> Integrated; Failed/Blocked and explicitly Cancelled are distinct states with evidence. A reply alone is not integration.
7. After all selected stages and integration finish, call `session-summary` once for the whole project, at its reserved Summary-family master path. Repair the record's summary pointer if the reserved topic changed without changing its prefix. Report to the dispatcher/user. Parent finalization and `finalize-delegation` remain separately invoked lifecycle actions; do not finalize just because execution finished.

### Availability guards

Check each required skill before its stage. If `verify-this`, `session-summary`, or the artifact-owning skill is unavailable, report the missing dependency and next action to the owner rather than silently substituting or claiming completion. For a missing parent-authoring skill, the user may explicitly authorize an inline artifact in its shape; disclose that substitution. There is no manual lifecycle fallback: if `finalize-delegation` is unavailable, leave the record dispatched, name the missing dependency and its local-master README/install route, and ask the user to make it available.

## Artifact Family and Lowercase Child Numbering

All project artifacts belong under the execution workspace's Archive tree. Families are linked by explicit paths, **not a shared number**. Plan, Task, Prompt, Delegation and Summary namespaces allocate their own master anchors. A parent plan's number does not become a Summary number or a Task number merely because they share a project.

- Master or independent artifact: `N.)`. Child: `Na.)`, `Nb.)`; deeper child: `Naa.)`, `Nab.)`. Keep lowercase suffixes and existing nesting relationships. Allocate siblings in the owning skill's alphabetical sequence: a through z, then aa, ab and onward. Never repurpose an occupied prefix at any depth.
- For each new master, scan that artifact type's own combined Live and Historical Subject namespace and take highest top-level N plus one. Existing parents keep their existing number. Reserve each child prefix centrally, scanning that family's existing and reserved descendants across both locations before dispatch. Independent mini artifacts without a parent retain plain `N.)`.
- Each child inherits its own family's anchor only. Record exact reserved prefixes and paths in the record and relevant baton, including contingent children marked reserved. For a different artifact type use that type's own namespace and explicit parent pointer; never borrow another type's numeric anchor.
- Prefixes are permanent through finalization, reopening and Live/Historical moves. Never strip a lowercase suffix, reclaim a gap, or renumber historical artifacts.
- Reserve one closing master summary from the Summary namespace. New chains do not create per-stage return files. Existing historical child summaries retain their identities and links without migration.

Example: Plan `1.)` with Plan children `1a.)`, `1b.)`; Delegation `3.)` in its own Subject namespace; closing Summary `9.)` in its own Summary namespace. Explicit pointers connect them.

## Delegation Record - Location and Lifecycle

Use `Archive/Live/Delegations/<Subject>/N.) <Topic>_dispatched.md`. Subject folders are unnumbered. The record contains objective, workspace, parent links, reserved child paths, owner, wave/dependencies, status, thread/evidence links, cold-start anchor, closing-summary pointer, completion checks, Feedback Section and Agent Change Log. Keep large details in linked artifacts or thread messages instead of duplicating them.

Only `finalize-delegation` changes `_dispatched` to `_completed` and moves the record to `Archive/Historical/Delegations/<Subject>/`, repairing every parent pointer. Do not do it manually or instruct the user to do so. Plan/task finalizers prompt for delegation closure but do not mutate it. A dispatched record remains an open obligation until explicitly finalized; dispatch, a PASS, or a closing summary alone is not closure.

For existing legacy records, preserve original assignment bodies, all prefix/path identities and historical feedback. New instructions do not require migration or new legacy-format returns. `finalize-delegation` accepts their existing overview as the index and uses actual return/integration evidence. Retired reference files left on disk are archival only; only the two templates named in this skill govern new runs.

## OpenBot Chain

The OpenBot counterpart of Buzz Chain: one job through a named sequence of OpenBot agents, with OpenBot's own transport. A durable artifact is optional.

1. **Route from the OpenBot roster.** The invoked agent is the dispatcher. Read `Archive/Live/Documentation/Personal/OpenBot/2.) OpenBot Agent Roster.md` (hub-relative) before routing, and each candidate seat's role in the Buzz roster entry it names. Technical work goes through its technical owner, other work through its matching owner; if no seat fits, do it yourself and explain. Do not add a management hop when owner and dispatcher are the same agent.
2. **Uzo's sign-off.** Hand work to another agent only when Uzo approved that handoff (the house rules' no-handoff rule): his invocation naming the route or agents counts; otherwise do the work yourself or ask him. Before each handoff, check the target's lab with the house rules' usage gate; on WARN or STOP, tell Uzo and wait for his OK.
3. **Publish the route.** The owner names the stages, stage agents, order, done-when, omissions, and file ownership in the first baton (`references/baton-template.md`). The normal full route is builder -> reviewer -> tester -> owner -> dispatcher -> Uzo. Review always uses `verify-this`; testing applies when the task needs execution evidence.
4. **Stages.** The builder implements, self-validates, records evidence with exact paths, and releases write ownership. The reviewer runs `verify-this` against the actual contract: PASS goes on, CHANGES NEEDED goes back to the builder, BLOCKED goes to the owner with the missing input. The tester checks the reviewed state; drift stops the success path. The owner integrates, checks the whole objective, and reports to the dispatcher, who reports to Uzo; if they coincide, the owner reports to Uzo.
5. **Correction loops.** Carry `failed correction loops: 0/3` and the open findings in every baton and return. The first CHANGES NEEDED or test failure starts attempt 1 and is not yet a failed loop; each rejected correction adds one, across stages and cold starts. After the third, stop redispatching and escalate to the owner, who resolves scope or asks Uzo; there is no automatic fourth attempt. BLOCKED and transport failures do not count.

### OpenBot transport

- **In a channel:** the owner gives each stage to its agent with `channel_assign` (the baton as the task, an expected result, the source message ids, `workspace:<absolute path>` for each folder the stage changes, and `dependencies` when a stage must wait for another stage's task). The owner stays responsible: it ends its turn to wait, integrates each result, and assigns the next stage or the correction. Each stage publishes its result in the channel with `channel_result`; a result left only in a private session is **not reported**.
- **Outside a channel (DMs):** send each stage a self-contained baton with `openbot.send_message` (`expectsReply` true), then end the turn; OpenBot returns the result in a later turn. Replies are never forwarded automatically, so the owner passes each result on. A stage answers its request with `replyToMessageId` and `expectsReply` false.
- **Cold start:** in a channel, name the message to read from (agents read older messages with `openbot.channel_history`); in a DM, the baton itself carries the full context, because the receiver cannot see the sender's chat.
- **Delivery evidence:** only the tool's own result (an assigned task or a queued message) proves a handoff; never claim one without it. No timers, polling loops, or provider wait tools; report an observed stall to the owner.

### OpenBot feedback

With an artifact, each stage appends its own numbered Feedback entry and change-log row under the same rules as `Baton and Feedback Contract`, and also posts a short pointer and result in the channel or DM. Without one, the stage posts **Stage**, **Result**, **Evidence**, **Failed correction loops**, and **Next baton** as its channel result or DM reply. Never create a file just because feedback is needed.

## OpenBot Project

The OpenBot counterpart of Buzz Project: several deliverables or owners coordinated in dependency waves. Suggest it when warranted and confirm with Uzo unless he selected it.

1. Pin the execution workspace and reuse or create the parent plan/task through its owning skill, as in Buzz Project steps 1-3 (family numbering, children, one editor per file, waves).
2. Create one slim record from `references/buzz-project-record-template.md` at the same `Archive/Live/Delegations/<Subject>/N.) <Topic>_dispatched.md` path, with `Artifact role` set to `OpenBot Project delegation index`. In the Child Index `Evidence` column, record the channel name and assigned task, or the DM message, in place of a thread link.
3. Run one OpenBot Chain per child once its wave prerequisites are evidenced, with child-specific routes, feedback destinations, and failure counters. In a channel, `dependencies` on `channel_assign` express the wave order. Each chain's owner returns to the single project integrator, who alone updates the record index.
4. Integrate each result against the parent objective and progress Status Planned -> Dispatched -> Returned -> Integrated (or Failed/Blocked/Cancelled with evidence). A reply alone is not integration.
5. Close with one `session-summary` for the whole project (it runs in its OpenBot mode inside OpenBot) and report to Uzo. Only `finalize-delegation` closes the record.

## Standalone Chain

Use the same intake, stage selection, direct stage order, failure counter, feedback and integration rules, with host-native transport. Detect whether native subagents exist and can provide an independent reviewer/tester. Pass the contract and baton to each selected agent; collect its result and deliver it to the next stage. Do not imply native agents can message Buzz or each other if the host only supports orchestrator-mediated returns.

If native delegation is unavailable, publish a self-contained next-stage baton in the host conversation for the next agent the user opens. Name the required role, inputs, contract, expected state and next step; explicitly report that delivery/execution awaits that agent. With an artifact, the next agent reads its Feedback Section and latest baton to determine its stage. Without one, the next agent reads the conversation baton and posts its feedback there. If neither history nor an artifact is available, request the missing baton; do not guess completion or silently self-review as independent verification.

For a no-artifact example: builder posts its changed paths, checks and `Next baton: independent reviewer; load verify-this against the done-when above; on PASS send to tester, then return to owner`. Reviewer posts the verdict in the host conversation; the orchestrator dispatches the tester if available, otherwise provides its explicit baton. The owner integrates and reports to the user. No Buzz command, mandatory durable file or automatic external dispatch is required.

## Ownership, Waves and Integration

One editor per file, including feedback destinations. Reviewers/testers edit only their own permitted feedback and completion evidence; implementation findings return to the builder. State acquisition and release of ownership in each baton. Serial work waits for evidenced prerequisites; parallelism is allowed only for independent surfaces. Track the exact state verified and recheck affected evidence after integration changes.

For conflicting solutions, explain the conflict and resolve it through the authorized integrator or user; do not silently choose. Dispatch is not completion. Reconcile the whole objective and every child before reporting success.

## Backlog Reconciliation

Inventory items; classify Done/Not done using current evidence, with Partly done/Completely not done for unfinished work. Detect overlap, supersession, dependencies and shared ownership. Bundle overlapping unfinished items under the newer direction while preserving older requirements as a completeness checklist. Route only remaining work. This applies to bugs, roadmaps, prompts, research and documentation as well as builds.

## Centralized Synchronization

For multi-agent skill work in one repository, workers edit and validate their owned local masters and return evidence without pausing to ask about sync. After reviews and corrections, the orchestrator performs one final global-sync and parity pass **only if the user authorized it**. Otherwise report the verified local result; publication is not a completion gate. An explicit worker-sync authorization overrides this default. Do not race writers on global installs.

## Agent Provenance For Durable Artifacts

This skill applies the workspace's first-party durable-artifact provenance rule to delegation records, integration updates, and completion evidence.

For every in-scope artifact:

- place an `## Agent Provenance` section immediately after the artifact's opening block -- its title, status, and lifecycle lines -- carrying `Content owner`, `Original writing agent`, `Original writing LLM`, `Created`, and `Artifact role`, in that order;
- record `Original writing LLM` as the model that produced the artifact, kept distinct from the agent family that performed the write; use `Not recorded` when the model is genuinely unknown, and never infer it from the agent label or backfill it later;
- use the named agent sign-off in Buzz, `<Name> Buzz Agent` as the agent's instructions give it (for example `Nmes Buzz Agent`); inside OpenBot, attribution follows the OpenBot house rules; outside Buzz and OpenBot use a stable truthful agent-family label such as `Codex Agent`, `Claude Agent`, `Antigravity Agent`, `Hermes Agent`, or `zCode Agent`;
- keep the original writing-agent entry immutable;
- keep an append-only `## Agent Change Log` as the last section, or immediately above any section the artifact already reserves for the last position, rendered as a five-column `Date and Time | Agent | Model | Action | Scope` table with one row per material edit;
- stamp every change-log row `YYYY-MM-DD-HH:mm:ss` on a 24-hour clock, read from the machine clock and never estimated; leave historical date-only rows exactly as written rather than backfilling them, because a log carrying both shapes is correct and the boundary between them is itself information;
- if a legacy artifact lacks reliable creator evidence, use `Not recorded` rather than guessing, then log the current agent's actual change; and
- treat copying or global synchronization as transport, not authorship.

Keep `Content owner` for now. In Uzo's personal artifacts it normally resolves to `Uzo`; do not confuse content ownership with the agent that performed the filesystem write. Do not inject provenance into product source, third-party files, databases, generated caches, skill definitions, schema-sensitive or machine-consumed files, or other operational files unless their schema explicitly supports it.

## Durable Artifact Format Handling

This skill owns delegation routing, numbering, batons, parent/child relationships, feedback content, and lifecycle. When co-invoked with `html-this` or `pdf-this`, preserve that ownership and serialize the requested human-readable delegation records, mini artifacts, handoffs, and closing summaries only in the requested format. Pass the format request through to every called artifact-producing skill.

Machine-consumed state remains native. Same-stem `.md`, `.html`, and `.pdf` variants are one logical artifact and one reserved prefix. On update, return, or reopen, preflight and update the complete sibling set. This section overrides extension-only examples during a co-invoked run; all family numbering, feedback, and completion rules remain mandatory.

## Checklist Tick Discipline

**Checklist Tick Discipline.** The executing agent ticks every DEFINITION OF DONE and Verification Checklist box its own evidence supports, in the same pass, and states the evidence for each. Leave a box unticked only when the claim is false, unevidenced, or ambiguous — and say which and why. An unticked box means "not done," never "done but awaiting someone else's confirmation." Independent verification re-checks the ticks; it does not supply them. A tick asserts what this pass did and evidenced; it does not assert that the result is proven correct in later production use.

This rule is **emitted into** every artifact this skill produces, adjacent to the DEFINITION OF DONE or Verification Checklist it governs — not buried in a trailing notes section. The executing agent must read it inside the artifact it was handed, without consulting any workspace contract.

## In-Pass And Deferred Real-World Verification

**In-Pass And Deferred Real-World Verification.** Classify every verification item before saving or finalizing an artifact:

- **In-Pass Verification:** evidence the executing agent can produce safely in the current pass, including deterministic tests, fixtures, simulations, and mock scenarios. These items remain blocking completion criteria and follow Checklist Tick Discipline.
- **Deferred Real-World Verification:** evidence that genuinely requires later live use, elapsed time, user adoption, or an external event. Put only these items in a separate `## Deferred Real-World Verification` checklist. They are non-blocking for finalization and may remain unticked after all in-pass completion criteria are met. State the future trigger and evidence required for each item.

Never defer an item the current agent can safely verify now merely to claim completion. Omit the deferred section when no genuine deferred item exists.

## No Invented Sync Constraints

**No Invented Sync Constraints.** Do not write "local master only," "no global sync in this pass," or any equivalent prohibition into a DEFINITION OF DONE item, Verification Checklist item, CONSTRAINT, FAILURE condition, or instruction unless the user asked for it. Sync authority belongs to the user and is granted at execution time, not predicted at authoring time. When the user later authorizes same-pass sync, an invented constraint turns a correct action into a permanently false checklist item that must be waived. If sequencing genuinely matters, express it as a default the user can override — "stop at the verified local master unless the user authorizes same-pass sync" — never as a completion criterion or failure condition.

This rule binds the authoring agent; it is **never** emitted as artifact text. Its presence is verified by the absence of invented sync constraints in produced artifacts, not by a section in them. It does not authorize syncing and does not change what counts as authorization.

## Non-Blocking Wiki And Git Items

**Non-Blocking Wiki And Git Items.** Do not write a wiki sync, a `stage-commit-push` run, a GitHub push, or a submodule pointer bump into a DEFINITION OF DONE item, Verification Checklist item, CONSTRAINT, or FAILURE condition as a completion criterion. Those operations belong **after** the artifact is finalized: finalization renames and moves the artifact, so syncing first dirties the repository again and leaves the wiki holding a synthesised copy of a path that no longer exists. If such an operation is genuinely worth recording, record it as an explicitly non-blocking follow-up — "after finalization, run `stage-commit-push`" — never as a box whose blank state blocks closure. A finalizer must never refuse or defer closure because a sync, push, or pointer bump has not happened.

**The carve-out.** This does not apply to an artifact **whose subject is** the wiki or Git work. A plan to build `wiki-sync` legitimately carries wiki items in its DEFINITION OF DONE, because there the wiki work *is* the deliverable rather than a publication step for it. The rule targets publication steps, not subject matter. Never strip a legitimate item from an artifact that is correct as written.

Like rule 2, this binds the authoring agent and is never emitted as artifact text.

## Deterministic Markdown Table Aligner Integration

When this skill creates or materially edits a file containing Markdown tables, it must invoke the `markdown-table-aligner` skill after semantic content is complete and before final handoff or Markdown-to-HTML/PDF serialization.

Use the aligner's read-only `check` first. Treat exit `0` as authoritative deterministic monospaced Unicode alignment. For safe padding-only findings, run `format` to a distinct nonexistent staged path, review the diff, adopt it, and rerun `check`. Resolve overflow, malformed, or ambiguous findings manually; stop on operational failure. Confirm the dependency is available before the final write, and never silently replace it with raw character counting. The portable rule below remains compulsory.

## Markdown Table Alignment

Every Markdown table this skill writes - inside a durable manifest or into chat - must obey the workspace pipe-alignment rule, carried here so the rule stays portable after global installation:

- **All Markdown tables must be visually pipe-aligned.** Cap every cell at 80 characters, including any overflow marker. If a cell's full content would exceed 80 characters, truncate it at the nearest word boundary within the cap, append a pointer such as `-> see note [row-id]` (using that row's own identifier - its `#`, `Phase`, name, or whichever column already identifies the row), and place the full original text as a plain note directly below the table, keyed by that same identifier. Pad columns so the table is aligned in a monospaced raw-text or Markdown view. Rendered visual alignment is authoritative; raw `|` indices are diagnostic only because Unicode display width (for example emoji, arrows, or wide glyphs) can differ from raw character counts. Do not flag or rework a table solely because raw pipe indices differ when the rendered table is visually aligned. Visibly uneven columns, malformed separators, or cells above 80 characters still fail. This applies to every table an agent writes, not only Estimated Effort tables. **Prefer ASCII-only characters (`->`, `--`, `...`) inside table cells**; Unicode glyphs (arrows, em/en dashes, ellipsis) render wider than one column in most viewers and silently break pipe alignment even when raw character counts match. When a table exceeds approximately 160 characters in total width (anything up to 175 passes), narrow the columns (truncate cells to essentials and move detail to notes) so the table renders on a single line without word-wrapping.

**Validation check:** before handoff, review every table produced this run and confirm visual pipe alignment, the 80-character cell cap with overflow pointers, ASCII-only glyphs inside cells, and single-line rendering for wide tables. Misaligned tables are corrected before delivery.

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

## Validation

- Confirm exactly three modes and context-based selection; Buzz Project confirmation, optional starting artifacts and no manufactured parent in simple chains.
- Confirm the first baton names stages, owner, dispatcher, current routing, cold-start anchor, ownership and next recipient; full chain is honored and omitted stages bypassed explicitly.
- Confirm every Buzz stage publishes with buzz messages send and verifies delivery; standalone results use host transport and have a usable no-artifact next step.
- Confirm verify-this is required for review, failure counts persist, and the third failed correction loop escalates instead of redispatching.
- Confirm artifact feedback and change logs are append-only and serialized; no-artifact feedback includes stage, result, evidence, count and next baton.
- Confirm project prefixes use separate namespaces, are reserved before dispatch and survive moves; parent/child/record/summary links resolve.
- Confirm original legacy assignments and identities remain intact; retired references have no authority over new runs.
- Confirm integration evidence for every child, one project closing summary, no unapproved sync, and no lifecycle mutation outside the finalizer.
- Confirm the provenance, exact-model, table-alignment and four artifact-integrity sections remain present. Emit Checklist Tick Discipline verbatim into new records beside their completion checks; preserve genuine deferred verification as non-blocking.
- Run markdown-table-aligner on every table-bearing file written. Validate each touched skill folder with quick_validate.py under python -X utf8, capturing stdout and stderr separately and using exit codes. Paper-run Buzz Chain, Buzz Project and standalone/no-artifact routing before handoff.
