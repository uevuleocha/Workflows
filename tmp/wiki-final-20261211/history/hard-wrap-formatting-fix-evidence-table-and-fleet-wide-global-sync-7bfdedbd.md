---
type: history
title: "Hard-Wrap Formatting Fix, Evidence Table, and Fleet-Wide Global Sync"
created: 2026-08-04
updated: 2026-08-12
status: historical
tags: [summaries, mine-and-fold]
sources:
  - Archive/Historical/Summaries/Skills/39.) Hard-Wrap Formatting Fix, Evidence Table, and Fleet-Wide Global Sync.md
---

# Hard-Wrap Formatting Fix, Evidence Table, and Fleet-Wide Global Sync

**Date:** 2026-08-04
**Source:** `Archive/Historical/Summaries/Skills/39.) Hard-Wrap Formatting Fix, Evidence Table, and Fleet-Wide Global Sync.md`
**Treatment:** mine-and-fold + light history (mandatory default)

## Key Outcomes

- CALGO green light skill inspected for log/DB directory exposure — **Met** (both directories already explicitly named in Evidence Locations)
- Settings.local.json document chain confirmed for hub workspace — **Met** (hub AGENTS.md covers all 4 non-Claude agents; 3-doc minimum per startup confirmed)
- Quick-reference table added to Evidence Locations section — **Met** (table added to local master, pipeline-aligned, both cells under 80 chars)
- Protocol followed (local master first) — **Missed** then **Met** (initial edit violated local-master-first rule; caught by user, reverted, fixed)
- All 52 skill folders scraped for hard-wrap issues — **Met** (Python detection script, 47 skills affected, 82 files)
- All affected files fixed — **Met** (Python unwrap script, re-run with improvements)

## Next Actions (at time of record)

Run the durable prompt at `Archive\Live\Prompts\Skills\11.) Hard-Wrap Formatting Fix_pending.md` with a fresh agent. The prompt contains full context, the previous agent's methodology, known gaps, and the Prompt Contract. Focus on visual inspection alongside algorithmic detection to catch what the previous agent missed.

*This is a light history provenance page created via wiki-sync mine-and-fold treatment. The full record lives at the source path.*
