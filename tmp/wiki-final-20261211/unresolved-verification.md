# Unresolved Verification

Unticked items discovered in new or changed finalized durable artifacts
during forward ingestion. The source artifact remains authoritative; this
page is a discovery view only. An adjacent
`Verification disposition: intentionally left unchecked -- <reason>.`
marker in the source suppresses that exact item from later syncs.

## Agent Provenance

| Field                  | Value               |
| ---------------------- | ------------------- |
| Content owner          | Uzo                 |
| Original writing agent | Not recorded        |
| Original writing LLM   | Not recorded        |
| Created                | Not recorded        |
| Artifact role          | Wiki knowledge page |

## 2026-08-20 ingest

- **Source:** `Archive/Historical/Plans/Skills/5.) GitHub Involvements
  Last-Checked Timestamps_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** On the next `github-involvement` run in the hub, every checked
  entry -- including the currently timestamp-less ones -- comes away
  carrying a ` --- YYYY-MM-DD-HH:mm:ss` tail. Trigger: the user runs
  `github-involvement` with any agent. Evidence: the updated hub document
  showing stamped entries.

- **Source:** `Archive/Historical/Prompts/Skills/32.) Buzz Agent Manager Skill_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** **Drift is caught in real use.** Trigger: the first time a Buzz agent's model, name, or runtime is changed in the panel without the roster being updated in the same pass. Evidence: a later Check run reports that exact field, with both values, before the discrepancy is noticed any other way.

- **Source:** `Archive/Historical/Prompts/Skills/32.) Buzz Agent Manager Skill_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** **The `acp_command` comparison earns its place.** Trigger: the first genuine lab or runtime switch on an existing agent. Evidence: Check reports the instance-record `acp_command` disagreeing with the intended runtime, confirming the issue-5508 failure mode is caught rather than assumed absent.

- **Source:** `Archive/Historical/Prompts/Skills/32.) Buzz Agent Manager Skill_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** **First real Change run.** Trigger: the user next changes an agent's model, provider, or effort level in the Desktop app. Evidence: Change mode verifies against the app and updates doc 3 with no manual follow-up.

- **Source:** `Archive/Historical/Prompts/Skills/32.) Buzz Agent Manager Skill_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** **First real Create run.** Trigger: the user adds a ninth agent. Evidence: both surfaces carry the new agent after a single skill run.

- **Source:** `Archive/Historical/Prompts/Skills/35.) Skill Helper Dependency Declaration And Preflight_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** **A dependency loss is caught before it costs a task.** Trigger: the next time an interpreter change, machine move, or package removal takes a declared package out of scope. Evidence: the affected skill stops at preflight with a named package and install command, rather than failing partway through a run or producing a bare operational error.

- **Source:** `Archive/Historical/Prompts/Skills/39.) Buzz Agent Manager Seven Facts And Claude Harness Upgrade_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** **First real Claude model upgrade.** Trigger: Anthropic ships a newer Opus or Sonnet. Evidence: the freshness check flags the stale adapter, the adapter check confirms the new ID after the update, and the Change mode procedure moves the seat without manual research.

- **Source:** `Archive/Historical/Prompts/Skills/39.) Buzz Agent Manager Seven Facts And Claude Harness Upgrade_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** **First real new agent.** Trigger: Uzo adds a ninth agent. Evidence: Create mode produces Pronouns, Description, and (for Claude Code) the effort variable, and the next Check reports zero differences.

## 2026-10-29 forward ingestion

- **Source:** `Archive/Historical/Plans/Skills/8.) Video To Action Model Upgrade And Subject Folders_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** On the next user-requested live extraction with supplied URL, title, duration, and subject, confirm 3.8 accepts video input under the selected account tier, creates one subject run, and refreshes both pointers. Record actual attempt provenance and any provider failure; do not provoke transient errors merely to test fallback. Deterministic fallback verification remains blocking in Phase C.

- **Source:** `Archive/Historical/Prompts/Skills/40.) New Workspace Skill_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** **Sidebar grouping in Claude Desktop.** Trigger: the user next creates a real workspace with `new-workspace` and opens a Claude chat in it. Evidence: the chat appears under that workspace's own sidebar group, not under Uzzys-Universe.

- **Source:** `Archive/Historical/Prompts/Skills/40.) New Workspace Skill_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** **Hub coverage handoff.** Trigger: the user's next hub chat after creating a real workspace. Evidence: the hub's session-start coverage scan detects the new workspace and the `.gitignore` block is added after the user confirms.

## 2026-10-30 forward ingestion

- **Source:** `Archive/Historical/Plans/Skills/10.) Video To Action Static Default And Agentic Probe_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** Agentic route recovery: trigger -- the user's Muse reminder fires and `--agentic-probe` reports WORKING on three consecutive probes; evidence -- `agentic-status.json` showing `consecutive_successes >= 3`. Then a separate change may flip the default to agentic with static as fallback.

- **Source:** `Archive/Historical/Plans/Skills/10.) Video To Action Static Default And Agentic Probe_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** Real-work reliability: trigger -- the user's next real video extraction; evidence -- a complete report produced with the static default.

- **Source:** `Archive/Historical/Plans/Skills/10.) Video To Action Static Default And Agentic Probe_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** Full long-video completion: trigger -- the free-tier daily request quota resets (Google reported a limit of 20 requests per day for `gemini-3.8-flash`); evidence -- a default run on the 10:27 video with `Status: complete`.

## 2026-12-11 ingest

- **Source:** `Archive/Historical/Plans/Skills/15.) OpenBot Skill Modes And Table Cap_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** An OpenBot agent creates a new agent with `team-agent-manager` (OpenBot mode) and the roster checker reports 0 differences. Trigger: the next new OpenBot agent. Evidence: the checker output in that agent's channel.

- **Source:** `Archive/Historical/Plans/Skills/15.) OpenBot Skill Modes And Table Cap_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** A real delegation runs end to end in an OpenBot channel with `delegate-this` OpenBot mode. Trigger: the first delegated project. Evidence: its delegation record.

- **Source:** `Archive/Historical/Plans/Skills/15.) OpenBot Skill Modes And Table Cap_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** `finalize-idea` OpenBot mode posts `DONE` with the idea number and subject in the Ideas channel, and `idea-this` Mode D has an Ideas member post the mirror, both through `openbot.send_to_channel` when run elsewhere. Trigger: the first OpenBot idea worked and finalized. Evidence: the two messages in the Ideas channel.

- **Source:** `Archive/Historical/Plans/Skills/15.) OpenBot Skill Modes And Table Cap_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** Parallel `channel_assign` voters in an OpenBot Poll all start before the first Vote filed, so the helper records them blind-proven. Trigger: the first OpenBot Poll. Evidence: the record's Vote Checks.

- **Source:** `Archive/Historical/Plans/Skills/15.) OpenBot Skill Modes And Table Cap_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** `idea-this` Mode E's first real run: a dictated brain-dump Uzo points at in an Ideas channel is captured, mirrored with the same clean text, and he deletes his raw message. Trigger: the first real brain-dump he points at. Evidence: the numbered entry, the mirror post, and his confirmation.

- **Source:** `Archive/Historical/Plans/Skills/15.) OpenBot Skill Modes And Table Cap_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** `ecosystem-parameter-save` first live run: Step 1 reset to defaults on one named asset in the real cTrader Parameters folder, then Step 2 propagate the example to the named assets, then every written file loads in cTrader Desktop with the expected values and each webhook kept or blank. Trigger: Uzo's first real request. Evidence: the helper's backup and preview, and Uzo's word that cTrader loaded the files.

- **Source:** `Archive/Historical/Plans/Skills/15.) OpenBot Skill Modes And Table Cap_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** `ecosystem-parameter-save` on an indicator save (`.indiset`), which the test round did not cover because none of the webhook tools uses one. Trigger: the first indicator save Uzo asks for. Evidence: the written file loads in cTrader Desktop.

## Agent Change Log

| Date and Time       | Agent       | Model       | Action  | Scope                      |
| ------------------- | ----------- | ----------- | ------- | -------------------------- |
| 2026-10-29-19:36:08 | Codex Agent | GPT 6 Astra | Updated | Forward discovery          |
| 2026-10-30-15:57:21 | Codex Agent | GPT 6 Astra | Updated | Plan 10 deferred discovery |

## 2026-11-28 ingest

- **Source:** `Archive/Historical/Plans/Skills/11.) Delegate-This Buzz Rework_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** First real Buzz Project run: the slim delegation record is created, children run in waves, and `finalize-delegation` closes the record. Trigger: the first multi-deliverable job. Evidence: the `_completed` record in Historical and the closing session-summary.

- **Source:** `Archive/Historical/Plans/Skills/12.) Watch-This Frames And Transcript Skill Build_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** **Run on a non-chart video.** Trigger: first `/watch-this` run on a screen-heavy tutorial (code, app clicks). Evidence: the check-in frame count and the report quality, showing whether round 1's sensitivity setting suits non-chart content.

- **Source:** `Archive/Historical/Plans/Skills/13.) Council-This Buzz Round Table Skill_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** First real council run on Uzzy's own question after sync (not the Phase F test). Trigger: the first live use. Evidence: a record in that channel's workspace with a verbatim transcript or vote set, and Uzzy's outcome accepted in the thread.

- **Source:** `Archive/Historical/Plans/Skills/13.) Council-This Buzz Round Table Skill_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** First council run in a workspace other than Workflows. Trigger: the first invocation from another workspace's channel. Evidence: the record lands in that workspace's `Archive/Live/Council Records/`.

- **Source:** `Archive/Historical/Plans/Skills/14.) Verify-This Deep Level_finalized.md`
  **Section:** Deferred Real-World Verification
  **Item:** First Deep run Uzzy requests on real work after sync. Trigger: the first live `verify-this deep`. Evidence: a Deep Feedback entry on that artifact whose proposed fixes Uzzy accepts or rejects.

- **Source:** `Archive/Historical/Prompts/Skills/42.) Video To Action Agentic Reliability Retest_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** The concurrent run has 10 rows, or inconclusive rows explaining any gap. **Waived by Uzo 2026-11-10:** never sent; see Notes.

- **Source:** `Archive/Historical/Prompts/Skills/42.) Video To Action Agentic Reliability Retest_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** Totals and the verdict follow the payload's rules exactly. **Waived by Uzo 2026-11-10:** rules applied to the rows that ran, but no X/10 total exists; see Notes.

- **Source:** `Archive/Historical/Prompts/Skills/46.) Ingest This Skill_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** First real Process Run with the skill (trigger: Uzo's next "new run" request in any workspace). Evidence: a completed run folder created by the skill, resumed at least once from the stamp, with the report accepted by Uzo.

- **Source:** `Archive/Historical/Prompts/Skills/47.) Benchmark This Skill_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** **First live `/benchmark-this` run against `artificialanalysis.ai`:** Trigger: Uzo invokes `/benchmark-this` after creation (for example during the Monday 2026-11-23 `Claude Opus 5.5 (high)` trial check-in) in Antigravity or Buzz. Required evidence: live Doc 3 MxEL intake succeeds, dated `Images\<YYYY-MM-DD - Topic>\` and `Data\<YYYY-MM-DD - Topic>\` folders are created without touching prior runs, all 3 deliverables open cleanly, and the ~7-8 column chat table + subscription-aware seat verdicts render cleanly.

- **Source:** `Archive/Historical/Prompts/Skills/48.) Buzz Agent Manager House Core Lines_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** The next real agent created with `buzz-agent-manager` gets every Doc 3 house line in its saved core. Trigger: Uzo creates a new Buzz agent. Evidence: that agent's `buzz mem get core` contains each line word for word.

- **Source:** `Archive/Historical/Prompts/Skills/49.) Watch-This Escaped Report Marker Tolerance_executed.md`
  **Section:** Deferred Real-World Verification
  **Item:** **Next real `watch-this` run on Claude Code that uses orchestrator-saves.** Trigger: the next `/watch-this` run where the host refuses the short probe draft. Evidence: the orchestrator writes the writer's reply byte-for-byte, escaped markers included, to `report_input.md`. `save-report --save-context orchestrator` succeeds on the first attempt, with no hand edit of the markers recorded in `usage.md`.
