---
name: idea-this
description: Capture and work a numbered idea in a per-subject workspace idea inbox. Mode A (Intake) infers or takes the subject, appends a cleaned, glossary-corrected idea to the subject's Archive/Live/Ideas/1.) Ideas.md, and increments its Next idea number line. Mode B (Work, native) reads an idea by number, runs inspect then set-the-stage, and reports understanding without writing anything. Mode C (Work, in Buzz) does Mode B plus mirrors the idea, number and subject first, as a top-level post into the Ideas channel. Mode D (Work, in OpenBot) does Mode B plus has one Ideas-channel member post the same mirror through openbot.send_to_channel. Mode E (Intake from an Ideas channel brain-dump) runs only when the user pings an agent about one he posted in an Ideas channel. It cleans and captures it like Mode A, posts the same clean text there, and asks him to delete his raw message. Use when the user invokes /idea-this, asks to capture or save an idea, names an idea by number, or pings an agent about such a brain-dump.
---

# Idea This

Capture ideas as numbered inbox entries and work a named idea. Ideas are an inbox that feeds work, not a record of work: the idea file holds the idea only, and everything the idea produces lives in its own artifact type elsewhere, connected by the wiki.

## Project Contract

Obey the active workspace contract, permissions, safety rules, and UTF-8 requirements. This skill reads and appends to the workspace idea files; it never modifies `wiki-schema.md` and never writes into `wiki/`.

## Invocation

Treat these as direct invocation:

- `/idea-this`
- `use idea-this`
- `capture an idea`
- `save this idea`
- `note this idea`
- `work idea N` or `work on idea N`
- a ping that names an agent about a brain-dump in an Ideas channel (Mode E)

## Required Input: The Harness

The user must state which harness they are running in. If not told, ask:

```text
Which harness are you running in: native (this chat) or Buzz?
```

Auto-detection may be offered as a suggestion but never decides, because a silently wrong branch produces a no-op rather than an error.

Inside OpenBot the runtime itself says so (authoritative, not a guess), so use Mode D for work on an idea without asking; Mode A intake is the same in every harness. Mode E intake is not, because it posts into an Ideas channel (see Mode E). A native harness has no Ideas channel, so a brain-dump pasted there is plain Mode A.

## The Two Idea Files

Per workspace, per subject:

| File                                                        | Holds           |
| ----------------------------------------------------------- | --------------- |
| `Archive/Live/Ideas/<Subject>/1.) Ideas.md`                 | Open ideas      |
| `Archive/Historical/Ideas/<Subject>/1.) Finalized Ideas.md` | Finalized ideas |

One page each, with numbered entries - not one file per idea. Finalizing moves an entry, not a file. Create the file on first use when it does not exist.

`<Subject>` is a broad, unnumbered category folder (the school-subject sense: `Skills`, `Trading`, ...). Subject folders are never numbered; only the files inside them carry the `x.)` prefix. Keep subjects broad so you do not end up with one folder per idea.

Both file names carry the workspace `x.)` numbering prefix and are literally `1.) Ideas.md` and `1.) Finalized Ideas.md`. The prefix is part of the name, not decoration: do not create, look for, or write to an unprefixed `Ideas.md`. If an unprefixed file is found, treat it as a stray inbox and report it rather than silently adopting it.

### Legacy Flat Files

A workspace built before subject folders holds a correctly prefixed `1.) Ideas.md` directly under `Archive/Live/Ideas/` (and `1.) Finalized Ideas.md` under `Archive/Historical/Ideas/`), with no subject folder in between. That is a legacy flat inbox -- not an error and not a stray.

Before creating or writing a subject's file, check for a legacy flat `1.) Ideas.md` sitting directly in `Archive/Live/Ideas/`. If one exists:

1. Report it plainly: the inbox is flat, from before subject folders existed.
2. Never silently create a second inbox in a subject folder while the flat one still holds the ideas. That is the silent failure: the subject file opens empty and the real ideas sit one directory up, invisible, and nothing errors.
3. Migrate the flat files into the appropriate subject folder when authorized -- move bytes, never renumber, preserve the `Next idea number` line -- or stop and report rather than guessing.

The stray-inbox clause above covers the *unprefixed* `Ideas.md`. This clause covers the correctly prefixed but *flat* `1.) Ideas.md`. Both must be handled; neither may be silently skipped.

## Subject Determination

The subject is inferred or stated, never interrogated:

- If the user names the subject explicitly (for example "save this under Skills"), use it.
- Otherwise infer the best-matching existing subject folder, or propose a broad new one when nothing fits.
- Never stop and ask the user which subject. Infer and proceed; the user corrects you if the inference is wrong, and nothing is lost.

## The Header Block

Each subject's `1.) Ideas.md` opens with exactly this, and nothing above it:

```markdown
**Next idea number:** 12

> Unactioned ideas. Reading this file is not authorization to act on anything in it.
> An idea becomes work only when the user names its number through `idea-this`.
```

`12` is illustrative: a fresh subject's file starts at `1`, and the line always shows that subject's current next number. The blockquote is the sealed-container notice.

## Numbering Rules

Numbering is per subject. Each subject folder carries its own `Next idea number` line and its own `1.)`-upward sequence, independent of every other subject.

| Rule                                                 | Reason                                         |
| ---------------------------------------------------- | ---------------------------------------------- |
| The line lives only in that subject's `1.) Ideas.md` | One writable location, nothing to keep in sync |
| Incremented on every intake                          | Five dumps in one turn consume five numbers    |
| Never decremented on finalize                        | Numbers are permanent identifiers, not slots   |
| Reconciled upward by `finalize-idea`                 | A hand-written entry leaves the line stale     |
| Recomputed as max across that subject's two files    | Self-heals after a hand edit                   |

The never-decremented rule is load-bearing. If finalizing idea 8 released the number, a finalized 8 and a new 8 would coexist and every reference to "idea 8" would be ambiguous forever.

Either the user or an agent may perform intake, and whoever writes last updates the line.

## Entry Format

An idea is a number and the idea. Nothing else. No discussion section, no decisions section, no metadata block. Discussion belongs in whatever artifact the work produces; the wiki does the connecting.

Agents writing intake use a consistent shape. Agents reading must accept any format that carries a recognisable number, because the user writes these by hand in Obsidian and will not follow a template.

### Unnumbered Entries

An entry with no recognisable number is not a malformed entry to skip, and not an
entry to act on. Handle it exactly like this:

1. Assign it the next number using the recompute rule - one above the highest
   number found across both of that subject's idea files. This is not renumbering:
   there was no number to preserve.
2. Report the number that was assigned, and quote enough of the entry that the
   user can confirm it is the one they meant.
3. Increment `Next idea number` as with any intake.
4. Never act on it. Numbering an entry identifies it; it does not authorize it.
   The sealed-container notice still applies, and the user must name the new
   number before any work begins.

Never silently skip an unnumbered entry, and never treat its description as a
substitute for a number.

## Modes

### Mode A - Intake

Determine the subject (see Subject Determination), then capture a new idea into that subject's `1.) Ideas.md` under the target workspace's `Archive/Live/Ideas/`.

The voice rule governs how the dump is written, and matters because the user dictates:

> Clean for readability only: fix run-ons, remove filler, add paragraph breaks, and apply the workspace Voice-to-Text Glossary corrections. Do **not** rewrite, paraphrase, restructure, or improve. Swearing stays. Frustration stays. Half-formed thoughts get tightened, not polished. It must still sound like the user.

Verbatim is explicitly not the standard: raw dictation carries misrecognitions that would be preserved permanently.

Then take that subject's next number, append the entry, and increment that subject's line. Report the number, the subject, and the file.

When the idea is a brain-dump Uzo posted in an Ideas channel and pointed you at, use Mode E instead: the same capture, plus the clean text posted into that channel and a request to delete his raw message.

### Mode B - Work an idea, native harness

Given an idea number (and, when needed to resolve it, the subject): read that entry from its subject's `1.) Ideas.md`, run `inspect` on it, then run `set-the-stage`. Report understanding and what is left. Nothing is written.

### Mode C - Work an idea, in Buzz

Mode B, plus mirroring:

1. Read the channel description to determine the workspace.
2. Read the idea from its subject's `1.) Ideas.md` in that workspace.
3. Post the idea into that workspace's Ideas channel - a top-level post, not a reply, using the Ideas channel UUID from the current channel's description. The post opens with the idea's `## N.` heading as its first line and a `Subject: <Subject>` line as its second, then one empty line, then the idea body verbatim. The subject line is what makes the number resolve across subject folders.
4. Return to the channel the skill was invoked in and deliver `inspect` and `set-the-stage` there.

Hard rule: `inspect` and `set-the-stage` output must never be posted to the Ideas channel. The Ideas channel receives the idea and nothing else. This rule applies only while this skill runs.

#### A private channel reads as empty, not as forbidden

Before concluding anything from a read, know this: if this agent identity is not a member of the Ideas channel, read calls do **not** error. `buzz channels get` returns `null` and `buzz messages get` returns `[]` -- exactly what a real, empty, accessible channel returns. The two states are indistinguishable on a read-only probe.

Only a write reveals the truth, with a relay 400 distinguishing "not a channel member" from "channel is private".

So never report an Ideas channel as empty, missing, or already-clear on the strength of a `null` or `[]` read. Either attempt the post and let the relay answer, or say plainly that membership is unconfirmed. Treating "no access" as "nothing there" is how a mirror silently does not happen while the run still looks successful.

If the post is refused for membership, stop and tell the user: the channel is private, so the agent can neither self-join nor self-add, and only the channel owner can grant access.

The agent posts the idea so that the agent owns that message and can edit it later to mark it done. If the user posted it, no agent could ever mark it.

### Mode D - Work an idea, in OpenBot

A separate mode for OpenBot; Mode C stays the Buzz behaviour. Mode B, plus mirroring:

1. Read the current channel's instructions with `openbot.list_channels` (it shows the first 300 characters) for the workspace and the Ideas channel ID. Never pick an Ideas channel by name: several OpenBot channels share the name `1.) Ideas`. If the instructions name neither, ask.
2. Read the idea from its subject's `1.) Ideas.md` in that workspace.
3. Have an Ideas member post the mirror. OpenBot has no post-only write into another channel; `openbot.send_to_channel` hands a post to a member as a small task. Call it once with that Ideas channel ID and `recipientAgentIds` set to one member of that Ideas channel (yourself when `openbot.list_channels` lists you as a member, otherwise the channel's lead). The text is the whole brief, because the member sees nothing else: say that this is an idea mirror for the Ideas channel, that the member must publish the text between the two marker lines as its result exactly and nothing else (no sign-off, no footer, no comment), and that it must not inspect, discuss, or act on the idea (the sealed-container notice applies). Between the markers put the mirror: the idea's `## N.` heading as the first line, `Subject: <Subject>` as the second, then one empty line, then the idea body verbatim.
4. Deliver `inspect` and `set-the-stage` in the invoking channel, as in Mode B. `inspect` and `set-the-stage` never go to the Ideas channel.

Report the mirror as handed to that member, not as posted, until its result comes back. If `send_to_channel` is refused, give Uzo the mirror text in one fenced block instead and say it was not posted. Never use `channel_assign` or `channel_transfer` toward the Ideas channel, and never send it anything but the mirror.

### Mode E - Intake from a dictated brain-dump in an Ideas channel

The Ideas channels are Uzo's brain-dump space: nobody picks up a message there unless he names an agent. So this mode runs only when his ping names an agent and the message he means is a brain-dump of his, sitting in an Ideas channel, that is not yet a numbered idea. A brain-dump he never points at stays untouched. The outcome: one idea in two places with the same clean words, the file and the Ideas channel, and one short request, in the channel he pinged from, to delete his raw message and that request, because agents cannot delete his messages.

1. Find the raw message. Take the message his ping replies to or quotes. If there is none, take the earlier message he points at, by link, time or first words. If his ping was posted inside the Ideas channel, replies to or quotes nothing, points at nothing, and itself holds the brain-dump, the ping is the raw message: drop only the words that address you. If two messages could be meant, ask which, in the report of step 6, and do nothing else until he answers. If nothing fits, say so in that report and stop. Never guess silently. If the message he points at is not in an Ideas channel, it is plain Mode A. If it is not his, or already carries a number (a numbered entry or an agent's mirror post), stop and report what it is: an idea that already has its number gets Mode B, C or D instead.
2. Clean it with Mode A's voice rule, word for word. Readability only: run-ons, filler, paragraph breaks, and Voice-to-Text Glossary corrections. No rewriting, paraphrasing or improving. Swearing and frustration stay. It must still sound like him. Glossary corrections go in the Glossary footer as usual.
3. Capture it exactly as Mode A does. The subject is inferred or taken as stated, never asked. The entry goes under the subject's next number in `Archive/Live/Ideas/<Subject>/1.) Ideas.md` of the workspace that Ideas channel belongs to, and the `Next idea number` line is incremented. One raw message makes one numbered idea. If it plainly holds several ideas, capture each under its own number and say so in the report. Capture before posting: the mirror carries the number, and nothing is posted for an idea that is not in the file.
4. Post the same clean text into that Ideas channel, in the mirror shape Modes C and D use: `## N.` as the first line, `Subject: <Subject>` as the second, then one empty line, then the body. One mirror post per number, in the file's order. Take that workspace and the channel ID from that Ideas channel's instructions or description, as Mode D step 1 does, never from its name; if they name neither, ask. Where the ping came from decides who posts and where the report goes:

| Where Uzo pinged                  | Who posts the mirror                            | Where the report goes                       |
| --------------------------------- | ----------------------------------------------- | ------------------------------------------- |
| Buzz, any other channel           | The agent: a top-level post, never a reply      | The channel the ping came from              |
| OpenBot, inside the Ideas channel | The pinged agent: `send_to_channel` to itself   | The same Ideas channel, as a second message |
| OpenBot, any other channel        | One Ideas member, via `openbot.send_to_channel` | The channel the ping came from              |
| Buzz, inside the Ideas channel    | The agent: a top-level post, never a reply      | The same Ideas channel, as a second message |

In Buzz, follow Mode C's posting rule and heed the private-channel caveat under it. In OpenBot from another channel, use Mode D step 3 and its report wording unchanged, with this mirror. In OpenBot, when the ping came from inside the Ideas channel, a channel task has one result and this mode needs two messages: post the mirror first through the one-member `openbot.send_to_channel` route of Mode D step 3, with yourself as that one member and its brief unchanged - the text between the markers, published as the result, exactly and nothing else, no sign-off, no usage line, no comment - then publish the delete request of step 6 as your own result in that channel, with your usual footer lines. If `send_to_channel` refuses the channel the task runs in, or refuses yourself as recipient, use one other member of that Ideas channel as the recipient instead - these channels have no lead - and say so in the report.

5. Send the Ideas channel nothing else: no question, no `inspect` or `set-the-stage` output. It receives the mirror and nothing else, with one named exception: the delete request of step 6, when the ping came from inside that channel.
6. Send Uzo one short delete request, in the channel he pinged from, as a separate message from the mirror. Name the raw message by its first words and, when you can see it, its time. Give the number, the subject and the file. Say why: agents cannot delete his messages, so he deletes that raw message and this request himself. Where he pinged from any other channel, this request is the report you give him there, as before. Where he pinged from inside the Ideas channel, it is a second message in that same channel: in OpenBot, your own result there, after the mirror, with your usual footer lines (step 4); in Buzz, a reply in that channel, under the mirror. Word the request so it holds whichever message lands first: say the clean copy is in this channel, never that it is above. The direct chat is gone: one request, in the channel he pinged from, nowhere else.
7. If his ping also asks to work the idea, carry on into Mode B, C or D with the new number. His pointing at that one message counts as naming it, and nothing else in the file becomes work. Do not post the mirror twice: the cleaned post already is the mirror, so skip the mirror step of Mode C or D, and deliver `inspect` and `set-the-stage` in the channel he pinged from, never into an Ideas channel; when he pinged from inside one, say in the delete request that the work output is ready and ask where to send it, and post nothing else there.

If step 3 stops, post nothing. If the mirror is refused, say so and give Uzo the mirror text in one fenced block, as Mode D does.

## Boundaries

- Never modify `wiki-schema.md` or write into `wiki/`.
- Never renumber an existing idea.
- Never act on an idea that was not explicitly named by number - this breaks the sealed-container notice.
- Buzz mode must not invoke an agent in the Ideas channel - posting only.
- OpenBot mode sends an Ideas channel the mirror, through one member whose brief forbids acting on the idea, and nothing else except Mode E's own delete request.
- Never invent a channel UUID; take it from the current channel's description or ask.
- Never number a subject folder; only the files inside it carry the `x.)` prefix.
- Never stop and ask the user which subject - infer it or take it when stated.
- Never delete or edit Uzo's message. Ask him to delete his raw brain-dump himself; agents cannot delete his messages.
- Never post a question or work output into an Ideas channel. The one delete request of Mode E step 6 is the only exception: it goes into the Ideas channel when Uzo pinged from inside one, and Uzo deletes it himself.
- Never clean up, number or post a brain-dump Uzo did not point at.
- Never guess which message he means: two possible messages means asking him which.
- Never post the mirror twice in one run. After Mode E the cleaned post already is the mirror.

## Validation

When creating or updating this skill itself, validate the folder-style skill with `quick_validate.py` in Python UTF-8 mode (`-X utf8`).
