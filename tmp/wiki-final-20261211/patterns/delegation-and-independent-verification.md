---
type: pattern
title: Delegation and Independent Verification
created: 2026-07-16
updated: 2026-07-16
status: current
tags: [pattern, cross-skill]
sources:
  - "Skills/delegate-this/SKILL.md"
  - "Skills/finalize-delegation/SKILL.md"
  - "Skills/delegate-this/SKILL.md"
  - "Skills/council-this/SKILL.md"
  - "Skills/verify-this/SKILL.md"
---

**Summary:** Complex work can be decomposed into bounded assignments and independently reviewed before integration or closure.

## Definition and purpose

Complex work can be decomposed into bounded assignments and independently reviewed before integration or closure.

This pattern is synthesized from repeated rules across the participating local
masters. (inference) Its value is the shared contract between skills, not a new
procedure that overrides any individual skill.

## Participating skills

- [delegate-this](../skills/delegate-this.md)
- [finalize-delegation](../skills/finalize-delegation.md)
- [subagent-verification-loops](../skills/subagent-verification-loops.md)
- [stochastic-multi-agent-consensus](../skills/stochastic-multi-agent-consensus.md)
- [agent-chatrooms](../skills/agent-chatrooms.md)

## Rules and lifecycle

- Read the current workspace contract before acting.
- Use the specialist skill that owns the current lifecycle stage.
- Preserve explicit approval and verification gates.
- Treat authoritative files and runtime evidence as stronger than memory.
- Keep unrelated user work and source-of-truth material unchanged.

## Safety and edge cases

Conflicts are resolved by direct user instruction, then the workspace contract,
then the owning skill. A shared pattern never grants broader permissions than its
participating skills.

## Evidence

See the sources paths above and the linked canonical Skill pages.
