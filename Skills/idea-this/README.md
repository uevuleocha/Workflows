# Idea This - Adoption Guide

Captures dictated ideas as numbered inbox entries in a per-subject folder `Archive/Live/Ideas/<Subject>/1.) Ideas.md` (Mode A, subject inferred or stated) and works a named idea by running `inspect` then `set-the-stage` (Mode B), with a Buzz variant that mirrors the idea — number and subject first — into the workspace Ideas channel (Mode C), and an OpenBot variant that has one Ideas-channel member post the same mirror through `openbot.send_to_channel`, because OpenBot has no post-only way into another channel (Mode D). When Uzo pings an agent about a brain-dump he posted in an Ideas channel, Mode E cleans and captures it like Mode A, posts the same clean text into that Ideas channel, and asks him to delete his raw message.

## Related skills

- Pairs with `finalize-idea`, which moves a completed idea to `1.) Finalized Ideas.md`.
