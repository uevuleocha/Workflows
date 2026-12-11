---
type: skill
title: Team Channel Setup
created: 2026-09-25
updated: 2026-12-11
status: current
tags: [skill, local-master, openbot, buzz]
sources:
  - "Skills/team-channel-setup/agents/openai.yaml"
  - "Skills/team-channel-setup/README.md"
  - "Skills/team-channel-setup/SKILL.md"
  - "Archive/Historical/Plans/Skills/15.) OpenBot Skill Modes And Table Cap_finalized.md"
---

**Summary:** Writes a channel's routing text -- the paste-ready Buzz channel description, or an OpenBot channel's title and instructions -- with one separate mode per platform.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Not recorded         |
| Original writing LLM   | Not recorded         |
| Created                | 2026-09-25           |
| Artifact role          | Skill knowledge page |

## Rename

Formerly `buzz-channel-description`, renamed `team-channel-setup` on 2026-12-09
(skills plan 15., Phase B) when it gained its OpenBot mode. The former
`/buzz-channel-description` invocation still routes here.

## Purpose and workflow

The channel's routing text is the only reliable signal tying a channel to a
workspace on disk, because agents cannot see sidebar sections or channel grouping.

- **Buzz Mode** generates one continuous line -- a workspace routing block plus the
  channel's purpose -- with a mandatory character count against Buzz's 500-character
  cap, which silently truncates and collapses newlines. It never calls the Buzz CLI,
  never edits channel settings, and needs no network.
- **OpenBot Mode** drafts the same two-part text as an existing OpenBot channel's
  instructions, plus a short title, shows them to Uzo, and writes them with
  `openbot.update_channel` only on his word, then reads them back.

The skill is deliberately standalone: no scripts, no network, no other dependency.
The canonical procedure is [SKILL.md](../../Skills/team-channel-setup/SKILL.md).

## Related skills

[Team Agent Manager](team-agent-manager.md) sets up the agents; this skill sets up
the channels they work in.

## Bundle provenance

- Canonical bundle: [`Skills/team-channel-setup/`](../../Skills/team-channel-setup/)
- Primary procedure: [SKILL.md](../../Skills/team-channel-setup/SKILL.md)
- Bundle files represented: 3

## Agent Change Log

| Date and Time       | Agent        | Model          | Action  | Scope                            |
| ------------------- | ------------ | -------------- | ------- | -------------------------------- |
| 2026-12-11-04:52:00 | Hermes Agent | deepseek-flash | Updated | Renamed page; added OpenBot mode |
