---
type: history
title: "Report Send-Ready Staging and Finalize-Report Cleanup"
created: 2026-08-04
updated: 2026-08-12
status: historical
tags: [prompts, mine-and-fold]
sources:
  - Archive/Historical/Prompts/Skills/15.) Report Send-Ready Staging and Finalize-Report Cleanup_executed.md
---

# Report Send-Ready Staging and Finalize-Report Cleanup

**Date:** 2026-08-04
**Source:** `Archive/Historical/Prompts/Skills/15.) Report Send-Ready Staging and Finalize-Report Cleanup_executed.md`
**Treatment:** mine-and-fold + light history (mandatory default)

## Key Outcomes

- **Never strip the durable original.** `finalize-report` locates the dismissible footer to perform the pending-to-reported transition. Removing it from the archived file breaks the lifecycle. Staging m
- **Strip more than the footer.** The dismissible footer is the obvious workspace-only block, but Agent Provenance and the Agent Change Log are equally internal and equally wrong to send to an external 
- Read the Workflows workspace `CLAUDE.md` before implementation.
- Read the complete local masters at `Skills/report-this/` and `Skills/finalize-report/`, including `SKILL.md`, `README.md`, `agents/openai.yaml`, and the `references/` files `report-this` depends on.
- Confirm exactly how `finalize-report` locates the dismissible footer, so the copy-based constraint is understood before writing anything.
- Add the staging operation to `report-this` alongside create, update, and reopen, with its trigger phrasing.

## Next Actions (at time of record)

None recorded.

*This is a light history provenance page created via wiki-sync mine-and-fold treatment. The full record lives at the source path.*
