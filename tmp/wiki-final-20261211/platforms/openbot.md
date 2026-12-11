---
type: platform
title: OpenBot
created: 2026-12-11
updated: 2026-12-11
status: current
tags: [platform, openbot]
sources:
  - "Skills/team-agent-manager/SKILL.md"
  - "Skills/council-this/SKILL.md"
  - "Skills/exact-model-confirmation-gate/SKILL.md"
  - "Skills/ingest-this/SKILL.md"
  - "Skills/delegate-this/SKILL.md"
  - "Skills/session-summary/SKILL.md"
  - "Skills/verify-this/SKILL.md"
  - "Archive/Historical/Plans/Skills/15.) OpenBot Skill Modes And Table Cap_finalized.md"
---

**Summary:** OpenBot is the agent app Uzo moved his multi-agent work to in December 2026; a skill addresses it through a **separate OpenBot mode** that mirrors the existing Buzz behaviour instead of inventing new behaviour.

## Role in this workspace

OpenBot is an agent workspace with channels, a roster of named agents, and its own
agent database. In December 2026 Uzo moved his agents from Buzz to OpenBot, so the
local-master skills that had Buzz-specific steps each gained an OpenBot mode beside
the unchanged Buzz mode. The migration is tracked by the hub parity task
`Archive/Live/Tasks/OpenBot/1.) OpenBot Parity With Buzz_pending.md` (outside this
workspace's source roots).

## The parity principle

Every OpenBot mode is a **separate mode**, even where it currently matches Buzz
behaviour. It adds to OpenBot only what Buzz already does unless Uzo asks for more,
and it never changes Buzz-mode behaviour. Agents select the mode from authoritative
runtime context and never ask the user which platform they are on.

## Evidence differences from Buzz

- **Model identity.** Buzz exposes the model as a runtime-log start line; OpenBot
  exposes it as the agent's own record, read with `openbot.read_agent` with no agent
  ID. A set `usageLimitReturn` means the agent is on a backup model, which is not
  evidence of identity. See [exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md).
- **Channels instead of threads.** Channel history replaces thread export
  (`openbot.channel_history`), and channel instructions (the first 300 characters of
  `openbot.list_channels`) carry the routing that a Buzz channel description carries.
  See [ingest-this](../skills/ingest-this.md).
- **No reactions and no message edits.** OpenBot can react only to the current user
  message, so markers that Buzz expresses as reactions become posted text, such as
  `DONE` lines, or are handled by the `openbot_message_time.py` helper.
- **Channel settings are writable by tool.** `openbot.update_channel` sets a channel's
  title and instructions, which the
  [team-channel-setup](../skills/team-channel-setup.md) OpenBot mode uses on Uzo's word.

## Tool surface referenced by skills

The skills reference these OpenBot tools: `openbot.list_channels`,
`openbot.read_agent`, `openbot.channel_history`, `openbot.send_to_channel`,
`openbot.update_channel`, `openbot.react_to_user_message`, and `channel_assign`.
OpenBot's database is read-only to every skill; agent creation and change go through
OpenBot's own agent tools only on Uzo's word. `team-agent-manager` supplies the
field-minimized roster checker (`scripts/check_openbot_roster.py`).

## Skills with a declared OpenBot mode

[team-agent-manager](../skills/team-agent-manager.md),
[team-channel-setup](../skills/team-channel-setup.md),
[council-this](../skills/council-this.md),
[finalize-council](../skills/finalize-council.md),
[delegate-this](../skills/delegate-this.md),
[finalize-delegation](../skills/finalize-delegation.md),
[idea-this](../skills/idea-this.md),
[finalize-idea](../skills/finalize-idea.md),
[ingest-this](../skills/ingest-this.md),
[finalize-ingest](../skills/finalize-ingest.md),
[session-summary](../skills/session-summary.md),
[exact-model-confirmation-gate](../skills/exact-model-confirmation-gate.md),
[verify-this](../skills/verify-this.md), and
[benchmark-this](../skills/benchmark-this.md).

## Limits

OpenBot exposes no timestamp for a message in the shape Buzz does, so record
provenance uses the helper's own lookup. OpenBot channels cannot be organized into
sections the way Buzz channel grouping works, so routing text carries the workspace
binding instead.

## Related pages

- [Buzz terminology and channel mechanics](../skills/team-channel-setup.md)
- [skill-portability-and-dependency-adoption](../operations/skill-portability-and-dependency-adoption.md)
- [markdown-table-alignment](../operations/markdown-table-alignment.md)
- [OpenBot skill modes history](../history/openbot-skill-modes-team-renames-and-160-table-cap.md)
