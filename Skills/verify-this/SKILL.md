---
name: verify-this
description: "Confirm that work done by an implementation agent actually met its goals and definitions of done — read the contract, diff the implementation, and write a new feedback subsection into the durable artifact so the orchestrator is never blocked waiting. Use when the user explicitly invokes /verify-this, use verify-this, asks to verify the work, asks to check that goals/DoD were met, asks to confirm an implementation agent did the work well, or hands the orchestrator back to verify a prompt/plan/task that another agent implemented. Anti-over-sabi by design — report unmet goals and blatant defects, never hunt edge cases or nitpick. Only an explicit verify-this deep request adds independent reviewer and resolver passes with proposed corrections, never applying fixes."
---

# Verify This

Confirm that work done by an implementation agent actually met its goals and Definitions of Done. This is a **confirmation** workflow, not an audit. The default posture is "did the implementation do what we asked, well?" — not "what can I find wrong?"

The defining property of this skill is its **anti-over-sabi discipline** (see below). Verification is fast, goal-focused, and returns the orchestrator to work without making them wait.

## The Anti-Over-Sabi Discipline (Governing Frame)

"Over-sabi" is Nigerian slang for doing more than was asked — over-engineering, manufacturing edge cases, inventing hypothetical failure modes, or grading style. Agents tend to drift into this when told to "verify" because finding issues *looks* diligent. **It is not diligence here. It is scope creep.**

The following anti-over-sabi discipline governs the **default level only**. The opt-in Deep level below first runs this default check, then deliberately reviews edge cases, security, and complexity. A plain invocation never activates Deep.

- **Verify against the stated goals, DoD, and contract only.** If the work met the goals and Definitions of Done, it **passes**. Do not invent additional criteria.
- **Report only three things as findings:**
  1. **Unmet goals or DoD** — a stated requirement that was not satisfied.
  2. **Blatant defects** — something that breaks the work, undermines it, or will fail in normal use. Not hypothetical, not edge-case: actually broken.
  3. **Anything the user or contract explicitly asked you to check.**
- **Never hunt edge cases, nitpick style, or propose optional improvements.** A speculative issue is not a finding; it is over-sabi. Style, naming, formatting, or aesthetic preferences are never findings unless a goal or DoD explicitly governs them.
- **When in doubt, do not report it as a finding.** Note genuine uncertainty plainly (e.g. "I could not confirm X because Y"), but do not escalate it to a defect.
- **Diligence is welcome; scope expansion is not.** Checking whether the implementation actually works as the goals describe is diligence. Searching for problems the goals never asked about is scope expansion. The line is the contract.

This default frame is the reason this skill stays distinct from `inspect` (which audits). Keep the default pure.

## Project Contract

This skill operates under the project's canonical contract (e.g. `CLAUDE.md`, `AGENTS.md`, or `GEMINI.md`). Safety rules, path scope, and product-code workflow defined there apply unchanged.

This skill's unique authority is the **feedback writeback** — appending a new dated subsection to a durable artifact's feedback section. That is a bounded mutating action this skill is explicitly authorized to perform when the user invoked verification. It does not broaden authority to edit the artifact's goals, contract, plan, task, or any non-feedback content. Appending the matching row to the artifact's `## Agent Change Log` is part of the writeback, not a broadening of it: the feedback subsection is a material change to a durable artifact and the workspace contract requires every material change to be recorded in the artifact's own append-only change log. The writeback still never touches the artifact's goals, contract, plan, task, `## Agent Provenance`, or any existing change-log row.

## Invocation

Treat these as direct invocation and begin the verification workflow:

- `/verify-this`
- `use verify-this`
- `use the verify-this skill`
- `verify the work`
- `verify what [Agent B / the implementation agent] did`
- `confirm the goals were met`
- `confirm the definitions of done were met`
- `check that [implementation] met [contract/DoD/North Star]`
- clear equivalents asking to confirm that implemented work met its goals

Run the **Deep level only on an explicit request**: `/verify-this deep`, `verify-this deep`, "deep verify", or "verify this deeply". A `delegate-this` review stage uses Deep only when the first handoff names it. Otherwise use the default level, even when the work is complex.

## Relationship To Sibling Skills

| Skill                 | Posture               | Weight        | When                            |
| --------------------- | --------------------- | ------------- | ------------------------------- |
| `verify-this` default | Confirm goals/DoD     | Light, 1 pass | "Did Agent B do what we asked?" |
| `verify-this` Deep    | Indep. review+resolve | Heavy, 1-2 rd | "Deep review + proposed fixes"  |
| `inspect`             | Read-only audit       | Light, 1 pass | "Audit target for defects"      |

Full posture and when text:

- `verify-this` default: confirm goals/DoD met; anti-over-sabi; writes feedback by default. When: "Did the implementation agent actually do what we asked?"
- `verify-this` Deep: run the default check and an independent issue review with proposed corrections. When: "I want an independent deep review."
- `inspect`: read-only; Mode B audits for issues/quality. When: "Read/understand/audit this target for defects."

This skill does **not** require `inspect` to be loaded. Use Deep for independent multi-agent review with proposed fixes; use `inspect` Mode B for a general read-only audit.

## Required Inputs

Identify, in order of precedence:

1. **The verification target** — the implemented work to confirm. A file, a folder, a code batch, a diff, a built artifact, or a named scope the user points at.
2. **The goals / contract / DoD** — what "done" was defined to mean. Sources, in priority order:
   - an embedded **Prompt Contract** (GOAL, CONSTRAINTS, FORMAT, DEFINITION OF DONE, FAILURE);
   - a **Verification Checklist** in the artifact;
   - a plan's, task's, report's, or North Star's stated goals and Definitions of Done;
   - explicit user-stated criteria in the current request.
3. **The feedback-writeback target** — the durable artifact that will receive the new dated feedback subsection (see No-Don't-Make-Me-Wait below).
4. **Context** — any plan, task, prompt, or conversation framing needed to understand the implementation intent.

Ask only for what is genuinely missing. If the target and contract are already clear from context, do not interrogate the user.

## No-Artifact Conversation Path

When no durable artifact is in play, use the explicit done-when or contract in the handoff/thread as the goals source. Do not require a file or pause merely to choose a writeback destination. Run workflow steps 1-3 against that source, then replace the artifact-writeback and notification steps with one published feedback message. For an explicit Deep request, also run the Deep procedure before publishing its result using the Deep conversation form below. The artifact workflow below otherwise remains unchanged and applies whenever an artifact is in play; an explicitly requested but missing artifact is BLOCKED, not permission to bypass it.

Publish **Verification target**, **Goals/DoD source** (message/event or transcript anchor), **Stage**, **Result** (PASS, CHANGES NEEDED, or BLOCKED with the existing markers), **Evidence**, **Failed correction loops** (when running a chain), and **Next baton**. In Buzz, use `buzz messages send` in the current channel and supplied reply destination, notify the named next recipient, and check acceptance. Harness final text alone is not publication. In OpenBot, publish with `openbot.channel_result` when answering an assigned channel task, or answer a teammate's direct message with `openbot.send_message` using `replyToMessageId` and `expectsReply` false; hand the named next stage its baton with `openbot.channel_assign` in a channel or `openbot.send_message` in a DM, and treat only that tool's result as delivery. Outside Buzz and OpenBot, post in the host conversation or return to the native orchestrator for delivery; no Buzz transport is required. Follow the handoff's PASS/failure route; never invent a recipient or claim delivery that did not occur. If no route was supplied, return the verdict to the requester. No artifact, provenance table or change-log row is created on this path.

Validate that the target and criteria were read, every verdict has evidence, the feedback was actually published through the available transport, and the next action is explicit. Artifact-specific output/writeback checks below do not apply to this path.

## Verification Workflow

### 1. Load the contract

Read the artifact that defines the goals, DoD, and (if present) the Prompt Contract and Verification Checklist. Extract the explicit criteria. If multiple sources exist, the Prompt Contract's DEFINITION OF DONE is authoritative; the Verification Checklist records how it was evidenced.

Do not invent criteria the contract does not state. The contract is the only source of truth for "done."

### 2. Read the implementation

Diff or read the verification target against the contract's intent. Focus on:

- Are the goals satisfied as described?
- Is each Definition of Done item met with real evidence (not just a claim)?
- Does the implementation actually do what the contract says it should do?
- Are there blatant defects that break or undermine the work in normal use?

Read only what the contract requires. Do not audit beyond scope.

### 3. Classify the result

Produce a verdict:

- **PASS** — goals and DoD met; no blatant defects.
- **CHANGES NEEDED** — one or more goals or DoD items unmet, or a blatant defect found. This is the iteration trigger.
- **BLOCKED** — verification could not complete (e.g. target missing, contract unreadable, evidence unavailable). State exactly what is missing.

Do not invent a fourth verdict. Do not use "PASS with notes" to smuggle in nitpicks — if the only things to say are optional improvements, the verdict is PASS and those go unsaid.

### 4. Write the feedback subsection (No-Don't-Make-Me-Wait — by default)

**This is the core differentiator.** The moment verification is done, write the result back to the durable artifact so the orchestrator is never blocked waiting for a chat reply.

#### Writeback target resolution

Resolve the writeback target in this order:

1. **Explicit user-named artifact** — if the user said "write the feedback to [X]," use X.
2. **The artifact used to verify** — if the user did not name one, write to the durable artifact that supplied the goals/contract/DoD (the prompt, plan, task, or North Star in context).
3. **No artifact in play:** use the No-Artifact Conversation Path above. Create a lightweight artifact only if the user explicitly asks for one; never manufacture one to satisfy writeback.

#### Where in the artifact

Append a **new dated subsection** under the artifact's existing `## Feedback Section` (create the section if the artifact has none). Use this shape:

```markdown
## Feedback Section

### Feedback N — [YYYY-MM-DD] — [Verifying Agent Family] Agent — Verification

**Verification target:** [file/folder/scope verified]
**Goals/DoD source:** [Prompt Contract / Verification Checklist / plan / task / North Star]
**Verdict:** PASS ✅ | CHANGES NEEDED ⚠️ | BLOCKED 🚫

[For PASS] Goals and Definitions of Done met. No blatant defects found.
The implementation is sound and ready for finalization.

[For CHANGES NEEDED] Goals/DoD not fully met. Required changes:
- [unmet goal or DoD item, with specific location]
- [blatant defect, with specific location and why it breaks normal use]

[For BLOCKED] Verification could not complete:
- [exactly what is missing and why it blocks confirmation]

[Optional — genuine uncertainty only] Unable to confirm: [item], because [reason].
```

**`N` is the next free number in that artifact's Feedback Section**, continuing the existing sequence — read the last `### Feedback N` heading and add one. Start at 1 when the section is empty. Never renumber earlier entries, never reuse a number, and never edit an existing subsection; a correction is a new entry. This grammar is shared by every artifact-authoring skill in the workspace, so a verification entry sits in the same numbered sequence as an implementer's entry and the exchange reads in order.

When the target is a North Star, do **not** hand-write the subsection. Its Feedback Section is helper-owned state and a hand-written entry is discarded on the next mutation; append through `north_star_state.py feedback-add` instead, which numbers the entry for you.

**Change-log row.** The writeback is a material change: in the same pass, append one row to the artifact's `## Agent Change Log` — five columns `Date and Time | Agent | Model | Action | Scope`, timestamp read from the machine clock at write time in `YYYY-MM-DD-HH:mm:ss`, never estimated. If the artifact carries no change log at all, note that absence in the feedback subsection as a genuine uncertainty rather than fabricating the section. Where the artifact's owning helper manages its change log through encoded state, append through that helper's own command instead of hand-editing; the North Star rule above is one instance of this.

Use the agent-family label truthfully (`Codex Agent`, `Claude Agent`, `Antigravity Agent`, `Hermes Agent`, or `zCode Agent`). If a sub-agent the orchestrator spawned performed the verification, credit that sub-agent's family in the heading, not the orchestrator's.

#### Verdict markers (use exactly)

| Verdict           | Marker              | When                                        |
| ----------------- | ------------------- | ------------------------------------------- |
| Pass              | `PASS ✅`           | Goals + DoD met, no blatant defects         |
| Ready-to-finalize | `READY ✅`          | Final verification pass before finalization |
| Changes needed    | `CHANGES NEEDED ⚠️` | Goals/DoD unmet or blatant defect           |
| Blocked           | `BLOCKED 🚫`        | Verification could not complete             |

- **`PASS ✅`** is the everyday confirmation. Goals met, work sound.
- **`READY ✅`** is reserved for the **final verification pass** — when this is the last review before finalization and everything is confirmed good. It signals "the durable artifact is now ready for finalization; everything is good." Use green ticks (`✅`) with it, always.
- **`CHANGES NEEDED ⚠️`** triggers the iteration loop back to the implementation agent.
- **`BLOCKED 🚫`** means verification could not complete at all — distinguish it clearly from CHANGES NEEDED.

A failed verification (CHANGES NEEDED) writes feedback just like a pass — that is the iteration loop. The implementation agent reads the feedback subsection and iterates.

### 5. Prompt the user

After writing the feedback subsection, **always** tell the user in chat:

- which artifact received the new feedback subsection;
- the verdict and marker;
- (for CHANGES NEEDED) the required changes in one or two lines;
- (for PASS/READY) that the work is confirmed and (for READY) ready for finalization.

This is the only chat output that is mandatory every run. It exists so the user and orchestrator always know a verification completed and where to look, without having to ask.

For Deep, also report the default verdict and marker, the reviewer verdict (`PASS`, `ISSUES_FOUND`, or `CRITICAL`), the final Readiness marker defined below, and "No fixes applied". Supported Deep findings cannot be hidden behind a default `PASS`.

## Deep Level (Explicit Opt-In)

Deep extends the default verification; it does not replace or silently change it. Run steps 1-3 above first, retaining their goal-focused verdict. The first loop is an independent reviewer pass, adjudication, and (when supported issues remain) one resolver pass. When a correction is material or the target is high risk, loop two is a reviewer re-evaluation of the resolver's proposal only, with no second resolver pass. Stop after at most two reviewer passes even if issues remain. Deep **proposes fixes and never applies them**; any later implementation needs its own authorization and owner.

### 1. Prepare an independent review packet

Provide the target or relevant diff, original requirements and DoD, the default verdict, scope limits, and only the surrounding context needed to judge it. Withhold the builder's hidden reasoning, suspected issues, desired outcome, and proposed fixes. The independent reviewer examines correctness, missing cases and failure modes, security and data safety, consistency with surrounding patterns, unnecessary complexity, and verification evidence. These checks are permitted **only in Deep**. Require a verdict (`PASS`, `ISSUES_FOUND`, or `CRITICAL`), findings ordered by severity with location and concrete evidence, recommended corrections, supported simplifications, and uncertainties. The reviewer makes no edits and runs no mutating commands; read-only inspection and its thread reply are permitted.

### 2. Select separate reviewer and resolver

- **Outside Buzz and OpenBot:** use a fresh reviewer subagent and a separate fresh resolver subagent. The builder and orchestrator fill neither seat. Do not describe two roles played by one agent as independent.
- **In Buzz:** select a reviewer seat from a different model lab than the builder (Kemi is the default when the builder is outside Anthropic). Select a resolver seat that is neither the builder nor the reviewer. The orchestrator fills neither seat, and the builder fills neither seat. Give each seat its own read-only task and have it report in the current channel and supplied reply destination. Check the current roster rather than assuming a model or lab.
- **In OpenBot:** select a reviewer seat from a different model lab than the builder (Kemi is the default when the builder is outside Anthropic). Select a resolver seat that is neither the builder nor the reviewer. The orchestrator fills neither seat, and the builder fills neither seat. Read the OpenBot roster (`Archive/Live/Documentation/Personal/OpenBot/2.) OpenBot Agent Roster.md`) at run time, and judge the lab by the model each seat runs, not by its provider: an Antigravity seat can run a Claude model. Confirm the live model with `openbot.read_agent` for that seat, because the app can differ from the roster; read only its model and never change it. With Uzo's handoff sign-off and the usage gate (house rules), give each seat its own read-only task, with `openbot.channel_assign` in a channel (the resolver task depends on the reviewer task) or `openbot.send_message` with `expectsReply` true in a DM, and have it report back the same way.
- **Unavailable seat:** if Buzz lacks a cross-lab reviewer or a separate resolver, use fresh native subagents when available and explicitly disclose the fallback and their independence limit. If independent agents are unavailable anywhere, stop Deep as `BLOCKED`, state which role is missing, and offer a clearly labeled single-agent review only if the user wants one. Never call that substitute a Deep multi-agent run. The same applies when OpenBot lacks a cross-lab reviewer or a separate resolver.

Honor the host project's safety and product-code workflow. Review and resolution authorize read-only inspection and thread replies, not edits, tests, mutating commands, permission bypasses, or skill sync. Distinguish verified product-code defects from optional refactors, and keep suggested changes tightly scoped to the reviewed requirements. Product-code corrections remain proposals for a separately authorized implementation pass.

### 3. Adjudicate and resolve

The orchestrator checks every reviewer finding against the target and requirements. Keep supported findings, drop unsupported findings with reasons, and mark unresolved evidence as uncertain. A `CRITICAL` finding is surfaced promptly and remains non-mutating. Give the resolver the original target, requirements, and kept findings, without prescribing a solution. For each finding, require `ACCEPTED` with the smallest safe proposed correction, `DECLINED` with evidence, or `NEEDS_USER_DECISION` for a genuine tradeoff. The resolver makes no edits and runs no mutating commands; read-only inspection and its thread reply are permitted. If warranted, ask the independent reviewer to evaluate the **proposal** once more; this is loop two and never authorizes applying the proposal or a second resolver pass. If material issues remain, record them and request the needed design or requirements decision.

### 4. Record one Deep result

Write a single new `### Feedback N` entry in the resolved artifact's `## Feedback Section`, following the numbering, provenance, change-log and helper-owned writeback rules above. Include the default verdict, target and goals source, seat identities and labs (or native subagent roles), number of reviewer passes, and these headings:

```markdown
#### Issues

[Kept findings with severity, location, evidence; dropped findings with reasons; or none.]

#### Proposed Corrections

[Resolver decision and smallest safe proposal for each kept finding; or none.]

#### Uncertainties

[Evidence gaps, user decisions, and independence limits; or none.]

#### Readiness

[Ready for next phase, changes needed, or blocked; reconcile with the default verdict and unresolved issues. State that no fixes were applied.]
```

Map Deep Readiness to the existing markers: ready for the next phase is `PASS ✅` (`READY ✅` only when the final pass confirms the artifact is ready for finalization); changes needed is `CHANGES NEEDED ⚠️`; blocked is `BLOCKED 🚫`. Report the reviewer's `PASS`, `ISSUES_FOUND`, or `CRITICAL` separately from the default verdict and final Readiness.

For the no-artifact path, publish the same four headings plus the default verdict, target, goals/DoD source, Stage, Result with the existing marker, Evidence, Failed correction loops when applicable, and Next baton in **one thread message**. The conversation path creates no artifact or change-log row. In either path, never hide supported Deep findings behind a default `PASS`; explain the distinct default and Deep conclusions.

## No-Don't-Make-Me-Wait — Why It Is By Default

The orchestrator agent (or a sub-agent it spawns) performs the verification. The moment that work is done, the result is written into the durable artifact's feedback section. The orchestrator then prompts the user that feedback was added.

This means:

- The orchestrator does its job and finishes without waiting on the user.
- If the user has questions or wants explanations, they can ask while the orchestrator has already moved on or is standing by.
- In the worst case, the user and the agent simply iterate by updating the feedback section.
- The orchestrator always tells the user it added a feedback subsection — the one mandatory chat output — so nothing happens silently.

This is the default behavior. It does not require the user to opt in per run.

## Provenance In The Feedback Subsection

Every feedback subsection this skill writes carries its verifying-agent-family label and the date in its heading (see the writeback shape above). This is lightweight provenance — who verified and when — sufficient for the iteration loop. It does not replace the artifact's own `## Agent Provenance` or `## Agent Change Log`, which the artifact's owning skill already manages.

Do not inject full provenance blocks into feedback subsections. Do not edit the artifact's `## Agent Provenance` table — that is the owning skill's responsibility. The `## Agent Change Log` is the opposite case: appending its new row is required (see the writeback step); rewriting, renumbering, or reordering earlier rows remains forbidden. If the artifact lacks provenance entirely, note it as a genuine uncertainty in the feedback subsection and move on; do not retroactively author provenance for a work you did not create.

## Boundaries

For the default level, do:

- verify against the stated goals, DoD, and contract only;
- read and diff the implementation, not the whole repository;
- report unmet goals, blatant defects, and explicitly requested checks;
- write a new dated feedback subsection by default (No-Don't-Make-Me-Wait);
- append the artifact's `## Agent Change Log` row recording the writeback, without touching earlier rows;
- always prompt the user that feedback was added;
- use the verdict markers exactly as defined;
- credit the verifying sub-agent's family truthfully.

For the default level, do not:

- hunt edge cases, nitpick style, or propose optional improvements as findings;
- invent criteria the contract does not state;
- expand verification into a full audit — point to `inspect` Mode B if the user wants that;
- expand a plain invocation into independent multi-agent review without an explicit Deep request;
- edit the artifact's goals, contract, plan, task, or non-feedback content;
- edit the artifact's `## Agent Provenance` table;
- create a new artifact without explicit user approval;
- claim the work passed without real evidence each DoD item was met;
- claim the work failed on speculative or hypothetical grounds;
- block the orchestrator waiting for the user before writing feedback.

## Output Format

Lead with the verdict. Then the evidence. Then the writeback confirmation.

```text
Verification of [target]: [PASS ✅ | CHANGES NEEDED ⚠️ | BLOCKED 🚫 | READY ✅]

[For PASS/READY] Confirmed:
- [goal/DoD item met, with evidence]
- [goal/DoD item met, with evidence]

[For CHANGES NEEDED] Not met:
- [goal/DoD item, with specific location and why]
- [blatant defect, with specific location and why it breaks normal use]

[For BLOCKED] Could not complete:
- [exactly what is missing]

Feedback subsection written to [artifact path] under ## Feedback Section.

[For READY] The durable artifact is now ready for finalization; everything is good.
```

Keep it tight. The artifact's feedback subsection carries the detail; chat carries the verdict and the pointer.

For Deep, include the default verdict and marker, reviewer verdict (`PASS`, `ISSUES_FOUND`, or `CRITICAL`), final Readiness marker (`PASS ✅`, `READY ✅`, `CHANGES NEEDED ⚠️`, or `BLOCKED 🚫`), and "No fixes applied". Explain any difference between the default verdict and Deep Readiness.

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

## Deterministic Markdown Table Aligner Integration

When this skill creates or materially edits a file containing Markdown tables, it must invoke the `markdown-table-aligner` skill after semantic content is complete and before final handoff or Markdown-to-HTML/PDF serialization.

Use the aligner's read-only `check` first. Treat exit `0` as authoritative deterministic monospaced Unicode alignment. For safe padding-only findings, run `format` to a distinct nonexistent staged path, review the diff, adopt it, and rerun `check`. Resolve overflow, malformed, or ambiguous findings manually; stop on operational failure. Confirm the dependency is available before the final write, and never silently replace it with raw character counting. The portable rule below remains compulsory.

## Markdown Table Alignment

Every Markdown table this skill writes - inside a durable manifest or into chat - must obey the workspace pipe-alignment rule, carried here so the rule stays portable after global installation:

- **All Markdown tables must be visually pipe-aligned.** Cap every cell at 80 characters, including any overflow marker. If a cell's full content would exceed 80 characters, truncate it at the nearest word boundary within the cap, append a pointer such as `-> see note [row-id]` (using that row's own identifier - its `#`, `Phase`, name, or whichever column already identifies the row), and place the full original text as a plain note directly below the table, keyed by that same identifier. Pad columns so the table is aligned in a monospaced raw-text or Markdown view. Rendered visual alignment is authoritative; raw `|` indices are diagnostic only because Unicode display width (for example emoji, arrows, or wide glyphs) can differ from raw character counts. Do not flag or rework a table solely because raw pipe indices differ when the rendered table is visually aligned. Visibly uneven columns, malformed separators, or cells above 80 characters still fail. This applies to every table an agent writes, not only Estimated Effort tables. **Prefer ASCII-only characters (`->`, `--`, `...`) inside table cells**; Unicode glyphs (arrows, em/en dashes, ellipsis) render wider than one column in most viewers and silently break pipe alignment even when raw character counts match. When a table exceeds approximately 160 characters in total width (anything up to 175 passes), narrow the columns (truncate cells to essentials and move detail to notes) so the table renders on a single line without word-wrapping.

**Validation check:** before handoff, review every table produced this run and confirm visual pipe alignment, the 80-character cell cap with overflow pointers, ASCII-only glyphs inside cells, and single-line rendering for wide tables. Misaligned tables are corrected before delivery.

## Validation

- confirm the `## Markdown Table Alignment` section and its validation check are present, and that every table this skill wrote is visually pipe-aligned with cells at 80 characters or fewer and ASCII-only glyphs inside cells;

- confirm the `## Checklist Tick Discipline` section is present and its rule text is unmodified;
- confirm the `## In-Pass And Deferred Real-World Verification` section is present; immediately verifiable items remain blocking and any genuine later-use items are isolated under a non-blocking `## Deferred Real-World Verification` checklist with their trigger and required evidence;
- confirm the `## No Invented Sync Constraints` section is present, and that a produced artifact contains **no** invented sync constraint in its DEFINITION OF DONE, Verification Checklist, CONSTRAINTS, or FAILURE sections;
- confirm a newly produced artifact actually carries the Checklist Tick Discipline rule verbatim, since the section can survive in this skill while the template silently loses it;

After a verification run, confirm and report:

- the verification target read or diffed;
- the goals/DoD source used (Prompt Contract / Verification Checklist / plan / task / North Star);
- the verdict and marker, with evidence for each confirmed or unmet item;
- the feedback subsection was written to a resolved writeback target (or the fallback pause fired and what the user chose);
- confirm the writeback's Agent Change Log row was appended, or its absence noted as an uncertainty;
- the user was prompted that feedback was added;
- no over-sabi: no speculative findings, no style nitpicks, no optional improvements reported as findings;
- no edits were made to non-feedback content or the artifact's provenance table.

When creating or updating this skill itself, validate the folder-style skill with the `quick_validate.py` script that ships with your skill-creator install, running Python in UTF-8 mode (`-X utf8`). Read the result from the exit code with stdout and stderr captured separately: exit `0` is valid; exit `1` with empty stderr is invalid; exit `1` with non-empty stderr means the validator crashed and validity is unknown. Never merge the streams.
