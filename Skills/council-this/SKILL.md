---
name: council-this
description: Convene a council of real agents in Buzz or an OpenBot channel for a chaired Debate or blind Poll, with Frontier and Challenger member classes, saving a verbatim durable Council Record in the channel workspace. Use when the user invokes /council-this, asks to convene a council, or explicitly requests a Buzz or OpenBot agent round table.
---

# Council This

Convene real Buzz agents to explore a question or choose among options. The chair owns procedure and the durable Council Record; each seat speaks for itself. There is no native, subagent, or API fallback.

The sections from Resolve The Workspace And Seats through Poll are **Buzz Mode**. Inside OpenBot, use the separate **OpenBot Mode** below; Buzz Mode is unchanged by it. **Lab Classes** and **Member Classes** apply to both modes, to Debate and to Poll.

## Invocation And Mode

`/council-this`, `council-this`, or "convene a council on ..." invokes this skill. `debate` means rounds of visible discussion; `poll` means blind child-file votes followed by a mechanical tally. If the user does not specify a mode, propose Debate for an open question and Poll for a defined choice. Do not begin before the user approves setup.

## Lab Classes

| Lab        | Class      |
| ---------- | ---------- |
| Anthropic  | Frontier   |
| OpenAI     | Frontier   |
| Google     | Frontier   |
| DeepSeek   | Challenger |
| Z.ai (GLM) | Challenger |

Adding or moving a lab is a one-line edit to this table, followed by a global sync of this skill. The helper reads this table at run time, matching lab names case-insensitively and accepting the name in brackets (`GLM` and `Z.ai` both mean the Z.ai row).

The convener sorts each seat by the lab of the model the seat actually runs, read live from the roster, never by the seat's name or its provider (an Antigravity seat can run a Claude model, so it sits as Anthropic). Ask the user once, before starting, in two cases: a seat's lab is missing from this table (ask its class, Frontier or Challenger), or a challenger is seated and the user did not say first or second class (ask for each challenger, or for all at once).

## Member Classes

When the user calls a council, they pick the mix: **frontier only** (for example three Frontier seats) or **mixed** (for example two Frontier and one Challenger, or three and two). Each Challenger seat is first class or second class.

- **Frontier** seats work exactly as described in this skill.
- **First class** challengers are treated exactly like Frontier seats: same reading, same full job, equal vote, and may chair or be the seated chair. Typical use: a Frontier lab is out of usage.
- **Second class** challengers get the same full reading as everyone (full context, never a partial brief) but a smaller, sharper job: **red team**. They find where the proposal breaks a locked rule, repeats a recorded mistake, or claims something without evidence. Their votes are recorded but advisory: they never decide or flip the result. A second-class seat can never chair, be the seated chair, or write the synthesis or the Outcome. The chair must answer every red-team point in the record (accepted or rejected, and why) with `set-red-team` before the Outcome; the record's Red Team Answers section shows `Pending.` until then, and `adjourn` refuses while it does.

**How votes count, in both `majority` and `borda`:** only Frontier and first-class Challenger votes decide the winner. When second-class votes exist, the Tally also names the deciding votes and the winner and adds one advisory line with the result had second-class votes counted, for example `With second-class votes counted: B would win (advisory only)`. Second-class votes can never change the result. A fully classless older record shows no Class column and its text stays unchanged; `Not recorded` appears for its older seats only once a classed seat is added to that record. Seats without a class count as deciding, exactly as before.

The chair moderates and does not vote unless the user seats her, exactly as before; the seated-chair rule applies to Frontier and first-class seats only.

## Resolve The Workspace And Seats

Read the current channel description. Its named workspace is the default record location; honor a different workspace only when the user names one. Read that workspace's `CLAUDE.md` and `AGENTS.md` in full before writing. The chair reads the current Buzz Roster and Current Roster State at run time; never copy model labels from an older record or assume a seat's model can be changed for this run. Select real agents across labs by default; same-lab seats are allowed when requested. If the channel has no workspace path, ask where the record should live.

Propose the objective, mode, Subject, Topic, record workspace, chair, the mix (frontier only or mixed), seats, each seat's real agent/lab/class (Frontier or Challenger, and first or second class for each challenger)/model/persona/optional alias, and the Debate round cap or Poll options/tally method in one message. Apply the ask-once rules from Lab Classes before proposing. Default Debate cap is three rounds. The chair proposes personas for the task and the user approves, edits, or supplies them; user-provided personas win. Real agent names are the default. Aliases are opt-in per run and must map to real agents in the record; Buzz messages still come from real accounts. The chair moderates without a seat by default. Obtain the user's approval of this concrete setup before creating the record or calling seats.

Use `scripts/council_state.py` for **every** Council Record mutation. Invoke it with `python -X utf8`, `--agent` as the acting agent sign-off, and `--model` as the exact current model. Run `exact-model-confirmation-gate` before the first durable write. Its current-session identity is reused only while model, agent, thread, and environment stay stable. The helper writes atomic record updates, refuses collisions, and appends a machine-clock Agent Change Log row. Do not edit a Council Record manually.

The record path is `<workspace>/Archive/Live/Council Records/<Subject>/N.) <Topic>_convened.md`. The Subject is broad and unnumbered; the number is the maximum in both Live and Historical Subject folders plus one. The record stores Objective, Mode, Thread (channel/root/anchor), Chair, Seats (real name, alias, lab and class), verbatim Transcript or Votes, Tally, Red Team Answers (only when a second-class seat sits), Outcome, Open Flags, Lifecycle And Reopen History, Agent Provenance, Feedback Section, and Agent Change Log. `finalize-council` closes it under `Archive/Historical/Council Records/<Subject>/N.) <Topic>_adjourned.md`. A later new round can reopen the same record with the helper's `reopen` command; never allocate a new number for a continuation.

## Helper Command Contract

`start-vote --artifact <record> --workspace <workspace> --voter <real-agent> --agent <sign-off> --model <exact-model>` creates the single child file and writes the authoritative UTC stamp to the record. It refuses a duplicate. For a stamped Poll, `merge-votes` also requires `--first-marker <verified UTC timestamp> --first-marker-event <full Buzz event ID>`. Verify the event with the Buzz CLI before passing it; the helper validates its shape but cannot authenticate it from the supplied ID alone. The `Vote:` line supplies the tally response and any later lines are optional reasoning. Legacy one-word records remain readable.

Run `python -X utf8 <council-this>/scripts/council_state.py <command> ...`. Every command requires `--agent` and `--model`. `create` requires `--workspace`, `--subject`, `--topic`, `--objective`, `--mode Debate|Poll`, `--channel`, `--thread`, `--anchor`, `--chair`, and `--owner`; add `--chair-seated` only if approved. It prints the exact record path. All later commands require `--artifact <exact path>`. `add-seat` takes `--seat`, `--seat-agent`, `--lab`, `--seat-model`, `--persona`, `--class frontier|first|second`, optional `--alias`. `--class` is required on records made by this version; older records without classes still take seats without it; once a classed seat is added to such a record, its earlier seats read as `Not recorded`. The helper refuses a class that contradicts the lab's row in Lab Classes (a lab missing from the table takes the class the user gave), and refuses a second-class seat for the chair or a seat labelled as chair. `append-round`, `feedback`, `set-outcome`, `set-flags`, and `set-red-team` take `--source <UTF-8 file>`; feedback also takes `--descriptor`. `set-red-team` stores the chair's answer to every red-team point and is refused when no second-class seat sits. `set-outcome` and `set-red-team` are refused when the `--agent` sign-off is, or starts with, a second-class seat's real agent name (case and outer spaces ignored). `merge-votes` takes `--workspace` and `--sources <one child path per voter>`. `tally` takes `--method majority|borda` and `--options 'A|B|C'`. `adjourn` and `reopen` take `--workspace` and `--reason`.

All temporary inputs, including round snapshots, live in that workspace's `tmp/` and are removed after their content is verified in the record. A child file belongs only at `<workspace>/tmp/Council/<Subject>/<N>/<real-agent>.md`; the basename must match the real agent in the seat table. No other seat may write it.

## Chair Rules

The chair moderates only unless the user explicitly opts her in as a seat. A seated chair in Poll writes her own child file **before** posting the call, locking her vote before other votes exist. In Debate she speaks once on her ordinary turn and keeps moderator notes procedural. Mark her seat `Chair (seated)` in the record, and quote the positions verbatim in the Outcome instead of selectively summarizing them. Only a Frontier or first-class seat may be the chair or the seated chair; a second-class seat never chairs and never writes the synthesis or the Outcome.

Each responding seat mentions **only the chair** in its reply, never fellow seats or voters. On this Buzz instance, an unmentioned sibling reply was not steered into another in-flight seat under `subscribe=Mentions`; a mention of that seat was steered. This is an observed configuration, not a universal guarantee. The chair may wake early from a seat's mention. Before appending a Debate round or merging Poll votes, check every expected reply or child file. If any is missing, end the turn quietly without mutating the record or announcing completion; the later reply wakes the chair again. A failed vote-file write is reported to the chair and is not counted as filed.

## Debate

1. After setup approval, create the record and add every seat, with its class, through the helper. Post one round call in the current thread mentioning all seats once, with the objective, round question, each persona and any alias; tell each second-class seat that its job is the red team (broken locked rules, repeated recorded mistakes, claims without evidence). Ask each seat to end its reply with `Nothing new` or its remaining material objection.
2. Each seat posts one reply per round in the same thread, mentioning only the chair, and ends with `Nothing new` or its remaining material objection. The user may interject at any time; include that interjection in the transcript and the next round's context.
3. Once every expected seat has replied, fetch the current thread with `buzz messages get` (use `buzz --help` for current flags). Copy the relevant message content and event IDs **verbatim** into one UTF-8 round snapshot under the channel workspace's `tmp/`. Run `append-round --source <snapshot>` and inspect the record; never paraphrase the transcript.
4. Stop early only when the objective is answered, every seat explicitly said `Nothing new` in its own reply, and the user agrees. Otherwise continue to the approved cap (three by default), unless the user ends the council. At the cap, preserve remaining dissent verbatim in the Outcome; any extension needs the user's approval. When a second-class seat sat, the chair first answers every red-team point (accepted or rejected, and why) through `set-red-team`. Save the Outcome through `set-outcome` and report it in the thread. The record remains `_convened` until `finalize-council` is explicitly invoked.

## Poll

1. Define exact options and the `Vote:` response format at setup. For majority, write `Vote: <one option>`; for Borda, write `Vote: <every option ranked with > separators>`. Optional reasoning may follow the `Vote:` line in the child file. The tally reads only that line. Use majority percentages by default. Second-class voters vote in the same way; their votes are recorded and validated but are advisory (see Member Classes).
2. Create the record and add every voter through the helper. If the chair is seated, she runs `start-vote` before posting the call, then appends her vote. Post **one** call mentioning every other voter with the question, options, persona, and exact `start-vote` command. Do not expose vote contents in the thread.
3. Each voter runs `start-vote` as its **first action**, before reading more of the thread or any sibling file. The helper serializes concurrent starts, stamps UTC into the child file and Council Record, and refuses duplicates. The record stamp is authoritative. The voter thinks, then **appends** `Vote: <response>` and optional reasoning to its own UTF-8 child file without replacing the `Start:` line. It never opens another voter's file. Once its write succeeds, it posts only `Vote filed` mentioning the chair. A failed write is reported without claiming the vote filed.
4. The chair checks every expected file and `Vote filed` post. If any is absent, end the turn without merging or tallying. Verify the earliest marker's full Buzz event ID and UTC timestamp using the CLI, then pass both to `merge-votes` as `--first-marker` and `--first-marker-event`. The helper compares each child's `Start:` line with its authoritative record stamp and compares that stamp with the first marker time. It records `blind-proven` only when the lines match and the helper start precedes the marker; otherwise it records an Open Flag. The helper embeds every file's bytes verbatim, re-reads the record, compares every embedded vote byte-for-byte with the original and current child, and deletes children only after **all** checks pass. A mismatch keeps every child file.
5. Run `tally` with the approved method and options. With second-class votes present, its percentages count deciding votes only, and it adds the deciding count, the winner and the advisory line; a tally with no deciding votes is refused. A second-class voter's reasoning is its red-team input: the chair answers every such point through `set-red-team` before the Outcome. A helper stamp bounds when the command ran if `start-vote` was the voter's first action; it does not independently prove when the turn began or that no sibling file was read. Save the Outcome and any further Open Flags through the helper, report the tally and uncertainties, and leave the record open until explicit finalization. For each user-disposed flag, preserve its original text and disposition in the Outcome through `set-outcome`, then remove that flag through `set-flags`; unresolved flags block adjournment.

## OpenBot Mode

Runs when the council is convened inside an OpenBot channel. It is a separate mode. These parts are the same as in Buzz Mode: the record path and numbering, the helper and every command in the Helper Command Contract, the `tmp/` rules, the chair moderating unless seated, the seated chair voting first, the Debate cap and `Nothing new` rule, the Poll `Vote:` format and tally, Lab Classes and Member Classes (class on every seat, second-class red team, `set-red-team`, advisory votes in the tally), Artifact Integrity, and table alignment. Only the transport and evidence below differ. A council needs a channel; in a DM, say so and ask Uzo to start it in a channel.

**Setup.**

1. Read the channel's instructions with `openbot.list_channels` (it shows only the first 300 characters). The named workspace is the default record location; honor another only when the user names one, and read its `CLAUDE.md` and `AGENTS.md` in full. If no workspace is named, ask. Never pick a channel by name: several OpenBot channels share a name.
2. Read the OpenBot roster (`Archive/Live/Documentation/Personal/OpenBot/2.) OpenBot Agent Roster.md`) at run time. Judge each seat's lab by the model it runs, not its provider (an Antigravity seat can run a Claude model), and confirm the live model with `openbot.read_agent` for that seat, reading only its model and never changing it. Sort the seat into its class from Lab Classes and apply the same ask-once rules (a lab missing from the table, a challenger without first or second class). Propose only members of this channel (`openbot.list_channels` lists them); another agent needs Uzo to add it first. Check each seat's lab usage as the house rules say before calling it.
3. Propose the setup in one message, listing each seat's lab, class and, for challengers, first or second class, and get the user's approval, as in Buzz Mode. That approval is the handoff sign-off the house rules require for these seat assignments; assign no seat without it. Aliases map to real agents; OpenBot messages still come from real agents.
4. Run `create` with `--platform openbot`, `--channel <channel ID>`, `--thread <this council's root task ID>`, and `--anchor <message ID of the user's request>`. The record then shows `Root task` and `Anchor message`, and its Artifact role is `Verbatim OpenBot council record`.

**Calling seats.** OpenBot has no mention that wakes several agents with one post, so the chair gives each seat its own `openbot.channel_assign` with the same call text (objective, round question, persona, any alias, and the reply rule), `sourceMessageIds` set to the user's request, and no `dependencies` between seats. Never give a Poll vote task a `workspace:` resource: tasks that share a resource run one after another, and a voter who starts after another's `Vote filed` cannot be shown to have voted blind. Each seat answers only with `openbot.channel_result` for its own task, which goes back to the chair as owner (this replaces the chair-only mention); it never assigns or replies to another seat. After the calls, the chair ends its turn. When results come back, check every expected result or child file; if any is missing, end the turn with no text, without changing the record or announcing completion.

**Debate.** When every seat's result for the round is in, read each one in full with `openbot.channel_history` by `messageId` (page with `offset` while `nextOffset` is set), plus any user message posted in the channel during the round. Copy their text and message IDs **verbatim** into one UTF-8 round snapshot in the workspace `tmp/`, run `append-round --source <snapshot>`, and inspect the record. A next round is a new set of assignments under the same rules. Save the Outcome through `set-outcome` and report it with the chair's own `openbot.channel_result`; the record stays `_convened` until `finalize-council`.

**Poll.** Each voter runs `start-vote` as its first action, appends `Vote: <response>` to its own child file, and publishes only `Vote filed` as its channel result. When every child file and result is in, find the `Vote filed` results with `openbot.channel_history`, then read each one's UTC time read-only:

```text
python -X utf8 <council-this>/scripts/openbot_message_time.py --message-id <message ID> --channel <channel ID>
```

It prints the message ID, channel, sequence, author, and `createdAt`, never the message text, and exits 0 only on `status: ok`. Pass the earliest `createdAt` as `--first-marker` and its message ID as `--first-marker-event` to `merge-votes`; any other status stops the merge. If OpenBot ran the voters one after another, the later starts come after the first marker and the helper flags them: report those flags, never hide them.

**Paper dry run.** Uzo approves a three-seat Poll on `A|B` in a channel. The chair creates the record with `--platform openbot`, adds the seats, and assigns three vote tasks with no shared resource. Each voter stamps, votes, and returns `Vote filed`. On an early return the chair ends its turn silently. After the third, it looks up the three result times, merges with the earliest, tallies, and reports with its channel result.

## Paper Dry Runs

Debate: user approves three seats from three labs, an alias and a three-round cap; chair creates/adds seats, posts round 1, receives one chair-only mention from each seat, waits for all three, snapshots the exact messages and appends the round. A user interjection enters the snapshot before the next round. Chair records the agreed outcome after round 2. No transcript is synthesized in place of the original messages.

Poll: user approves four voters and `A|B`; chair creates/adds seats and posts one call, four distinct child files appear, and the thread receives only four chair-addressed `Vote filed` markers. An early chair wake exits quietly. After the fourth file, `merge-votes` verifies all bytes before deleting any child, `tally` computes percentages, and the chair reports the outcome. If a late vote raises an Open Flag, the chair records its original text. After the user explicitly disposes it, the chair appends the original flag text verbatim and its disposition to the existing Outcome with `set-outcome`, then sets Open Flags to `None.` with `set-flags` if no other unresolved flags remain; otherwise the remaining flags keep the record open. A failed child write or mismatch stops the merge and leaves the record open.

Mixed Poll: user approves two Frontier seats (Anthropic, OpenAI), one first-class DeepSeek seat and two second-class seats (DeepSeek, Z.ai) on `A|B`. The chair adds each seat with `--class`. The deciding votes are A, A, B and both second-class votes are B. `tally` records `A: 2/3 (66.7%); B: 1/3 (33.3%)`, `Deciding votes: Frontier and first-class Challenger only (3 of 5).`, `Winner: A` and `With second-class votes counted: B would win (advisory only)`. The chair answers each red-team point from the second-class reasoning through `set-red-team`, then saves the Outcome; A stands.

## Artifact Integrity

Council Records put Agent Provenance immediately after the opening title/lifecycle block. It has exactly Content owner, Original writing agent, Original writing LLM, Created, and Artifact role. The original agent and model remain immutable. Every helper mutation appends a machine-clock `YYYY-MM-DD-HH:mm:ss` Agent Change Log row with Agent and Model separate. Feedback entries are numbered and append-only. Preserve empty Feedback Sections. The final encoded Council State section is reserved after the change log; never hand-edit either representation.

Apply Checklist Tick Discipline to any completion checklist created through this workflow: tick every item supported by current evidence, never infer a tick from intent, and put genuinely later real-world verification under a separate Deferred Real-World Verification section. Do not make wiki sync, Git publication or an invented sync restriction a completion gate.

## Markdown Table Alignment

Every Markdown table this skill writes, in a record or chat, must be visually pipe-aligned. Cap each cell at 80 characters; if longer, truncate at a word boundary with `-> see note [row-id]` and put the full text in a keyed note below the table. Pad for monospaced rendered alignment; Unicode display width is authoritative over raw pipe indices. Prefer ASCII inside cells and keep total width near 160 columns (anything up to 175 passes). After each material record write, run `python -X utf8 <markdown-table-aligner>/scripts/align_markdown_tables.py check <record> --json` and require exit 0. If it fails, correct the offending input through the helper and recheck; never hand-edit the record.

## Validation

Run `python -X utf8 scripts/verify_council_state.py` and require exit 0 for numbering, collisions, concurrent and duplicate starts, verbatim content, timing verdicts, mismatch retention, tallies, lifecycle, member classes (class/lab mismatch, second-class chair refusal, advisory majority and Borda tallies, Outcome refusal) and older records without classes. Check one record with `python -X utf8 scripts/verify_council_state.py --record <record>`: it fails when the helper cannot read the record or its visible text differs from its state, when a second-class seat is the chair, or when a second-class seat sits and the Red Team Answers are missing. Run the official folder-style `quick_validate.py` in UTF-8 mode. During a live run, verify exact record path, all expected replies/files, verbatim content, child-file deletion after comparison, and any late-vote flag. Global sync and deletion of predecessor skills require the user's separate authorization.
