# Team Agent Manager

Checks and manages the agent roster in either app, with one separate mode per platform (formerly `buzz-agent-manager`).

- **Buzz Mode:** checks seven Buzz agent facts across the panel, roster document, and routing digest, for Claude, Codex, buzz-agent, and Antigravity runtimes; reports bundled adapter model IDs as informational; checks package freshness on request; prepares new agents; records confirmed app changes; and reconciles drift toward a user-named authority. Buzz itself is read-only. Script: `scripts/check_buzz_roster.py`.
- **OpenBot Mode:** compares each OpenBot agent's provider, model, effort, access, folders, backup models and chat color (read-only from OpenBot's database) with the OpenBot Agent Roster doc's Roster, Settings and Chat Colors tables, lists any difference and asks Uzo which side is right, and creates or changes agents through OpenBot's own agent tools only on Uzo's word. Run `suggest-color` for a free shade from the doc. Only Uzo applies it in the app. Script: `scripts/check_openbot_roster.py`.

Both scripts share `scripts/roster_common.py` (safe printing and roster-doc parsing). The former `buzz-agent-manager` and `buzz-agent-setup` phrases route here.

Related skills: `tread-lightly` (mandatory on every run), `exact-model-confirmation-gate` for durable writes, `markdown-table-aligner` for edited tables, and `team-channel-setup` for channel descriptions and instructions.
