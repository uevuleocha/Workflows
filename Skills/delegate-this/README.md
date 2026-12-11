# Delegate This

Run work to completion through owner-selected build, verify-this review and testing stages. Explicit `chain`, `project`, or `standalone` selection wins; otherwise Buzz Chain is the Buzz default, Buzz Project is proposed for larger jobs and confirmed, and Standalone Chain uses native agents or host-conversation handoffs outside Buzz.

Direct batons name the next recipient, cold-start anchor, evidence and ownership. Every Buzz stage publishes with `buzz messages send`. Artifact feedback is append-only; without an artifact it goes in the thread or standalone conversation. Three failed correction loops escalate to the owner. No timers.

Buzz Project reserves separate artifact-family anchors and lowercase child prefixes, coordinates dependency waves through one slim `_dispatched` record, and ends with one project session-summary. `finalize-delegation` alone closes the record and repairs parent pointers; existing legacy identities remain intact.

Dependencies: `verify-this` for selected review; `plan-this`, `task-this`, and optionally `prompt-this` for project artifacts; `session-summary` for project closure; `finalize-delegation` for lifecycle closure; `markdown-table-aligner` for table-bearing edits; `exact-model-confirmation-gate` before model-attributed durable writes. Missing dependencies are reported, never silently replaced.

Inside OpenBot, OpenBot Chain (default) and OpenBot Project are separate modes with the same stages, correction loops, and feedback rules: stages are handed on with channel assignments in a channel or `openbot.send_message` in DMs, routing comes from the OpenBot Agent Roster, and every handoff needs Uzo's sign-off and a lab-usage check.

Active templates: `references/baton-template.md` and `references/buzz-project-record-template.md`. The retired Mode A templates are preserved verbatim in the Workflows archive at `Archive/Live/Documentation/Personal/Skills/3.) Delegate-This Retired References.md` and have no authority over new work. Sync requires user authorization.
