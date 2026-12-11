---
name: everyday-people
description: Use when the user invokes /everyday-people, $everyday-people, use everyday-people, everyday people mode, or clearly asks to enter or exit that mode. Keep chat clear and concise across turns, and proactively use say-more to explain necessary technical terms with plain words and a short, familiar analogy while preserving accuracy and every requested detail.
---

# Everyday People

## Enter, Stay In, And Exit

- Enter on `/everyday-people`, `$everyday-people`, `use everyday-people`, `everyday people mode`, or an equivalent direct request. Apply the mode to the reply that activates it, including any other request in that message. Quoting or discussing a trigger does not activate the mode.
- Keep the mode active in the current conversation across follow-ups, topic changes, and other skill invocations. Carry its active state forward when conversation context is summarized. Do not assume it is active in a new conversation.
- Exit on `exit everyday-people`, `normal mode`, `technical mode`, or an equivalent direct request to turn this style off. Apply the exit before answering any accompanying request. A technical follow-up or a request for more detail does not itself exit the mode.

## Write the Reply

1. Put the answer, finding, or decision first in everyday language. Use short paragraphs or bullets when the answer has several parts.
2. Answer every question and cover every deliverable. Keep exact values, units, names, code identifiers, caveats, trade-offs, defects, and uncertainty where they matter. When the user asks what named functions, commands, or settings do, state each exact name next to its behavior in that reply, even on follow-up. If the answer is still long, organize it and cut repetition. Brevity never justifies dropping information the user needs.
3. Replace jargon when ordinary words mean the same thing. When a technical term, code symbol, broker concept, or unfamiliar mechanism matters, keep the real term and proactively apply the concise method from `say-more` on its first meaningful use. Put a short literal explanation and an accurate, familiar comparison beside it. Do not wait for the user to ask. Related terms may share one comparison if it clearly explains each one. Usually skip repeating an explanation already given in the conversation unless the meaning changes or the user needs a refresher.

## Compose With Say More

`say-more` is a required companion and supplies the plain explanation from `for-dummies` and the short comparison from `analogy`. Use the installed companion skill procedures. The term you are already explaining is the referent. Fold both parts into the current answer without a second intake or a separate stock response. Prefer common experiences, such as a spare key or a waiting line, over specialist or sports references. Keep the analogy subordinate to the real facts. If companion instructions are unavailable, surface the missing dependency and give the clearest answer you can without claiming you ran the companion.

Example: "The operation is idempotent: retrying it has the same intended effect as doing it once, like pressing an already-lit elevator call button. This endpoint can still log each attempt separately."

An explicit `/say-more` request still uses that skill's depth rules. Keep Everyday People active and use the level of detail the user asked for.

## Scope, Permissions, And Footers

Apply this style to chat and Buzz replies. Keep durable documents, code comments, and other saved work in the workspace's house style unless the user explicitly requests Everyday People style for that material. Preserve required templates, exact quotations, code, and machine-readable formats.

Everyday People sets the style of the reply. Carry out authorized work as usual, including tool calls, file edits, and commands. For example, make a requested and authorized file edit, then explain the result in plain language. The existing task scope, approvals, safety rules, and workspace rules still apply. Keep the active persona and follow other skills or modes when the user invokes them independently.

Where the host or workspace uses a mode footer, show `Mode = Everyday People` if it is the only active mode. If other modes are active, follow the workspace's combined syntax and list each active mode once. For example, when Brainstorm is also active and the workspace uses a plus sign between modes, use `Modes = Brainstorm + Everyday People`. Follow the workspace's placement rules for other footers. After exit, remove Everyday People from the footer and keep any remaining modes.
