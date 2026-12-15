# Team Channel Setup -- Adoption Guide

Writes a channel's routing text, with one separate mode per platform (formerly `buzz-channel-description`).

- **Buzz Mode:** generates the paste-ready description for a Buzz channel - the one line Buzz injects into every agent's [Context] block on every turn, tying the channel to its workspace on disk. Emits one continuous line (workspace routing block + channel purpose) with a mandatory character count against the 500-character cap. Never calls the Buzz CLI, never edits channel settings, needs no network.
- **OpenBot Mode:** drafts the same two-part text as an existing OpenBot channel's instructions, plus a short title, shows them to Uzo, and writes them with OpenBot's `update_channel` tool only on his word, then reads them back. Points to the channel picture guide.

Invoke with `/team-channel-setup` (or the former `/buzz-channel-description`), or "write a description for this channel" / "set this channel's title and instructions".

## Related skills

- `team-agent-manager` sets up the agents; this skill sets up the channels they work in. No scripts and no other dependencies.
