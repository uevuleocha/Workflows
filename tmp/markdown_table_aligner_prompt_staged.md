# Markdown Table Aligner Dependency Compatibility

Status: PENDING ⌛ — created 2026-11-17.
Prompt lifecycle: PENDING on 2026-11-17. Repair the dependency setup that prevents the Markdown table aligner from running.

## Agent Provenance

| Field                  | Value               |
| ---------------------- | ------------------- |
| Content owner          | Uzo                 |
| Original writing agent | Hermes Agent        |
| Original writing LLM   | gpt-6.2-sol         |
| Created                | 2026-11-17-21:14:46 |
| Artifact role          | Executable prompt   |

## What This Prompt Is

A narrowly scoped Workflows handoff to make the Markdown table aligner reproducibly runnable without silently changing its Unicode width rules.

## Prompt

Investigate `Skills/markdown-table-aligner/` and the shared dependency declaration in `Skills/requirements.txt`. The original validator exited 2 because the installed `wcwidth` exposed only Unicode 18.0.0, while the helper requires 17.0.0. The current minimum-only requirement (`wcwidth>=0.2.14`) allows that combination. An isolated `uv run --no-project --with 'wcwidth==0.2.14' python` supplied Unicode 17.0.0 and let the helper return actual padding findings. Reproduce this distinction, inspect existing dependency edits, and make the smallest justified fix. Prefer a reproducible dependency constraint or isolated runner that retains Unicode 17.0.0 over changing the width standard. If the workspace already fixes the issue, verify it and report no additional change. Correct stale setup or diagnostic guidance if your chosen remedy makes it inaccurate.

## Context

**Parent Plan:** N/A
**Parent Task:** N/A
**Delegation:** N/A

## Instructions

Read the Workflows contract, the local master skill, script, tests, and dependency manifest. Preserve unrelated changes, especially pre-existing edits to the shared manifest. Use isolated environments rather than replacing the shared Hermes Python dependency as a diagnostic. From Workflows, the original fixture is `../../../Archive/Live/Documentation/Personal/Hermes/4.) Hermes Effort Levels by Lab.md`; use `check` read-only. It previously returned padding findings under Unicode 17, so use a clean fixture to establish exit 0. Do not edit that original document as part of this task. Do not use raw character counts as a substitute for deterministic validation.

## Prompt Contract

GOAL: Make the Markdown table aligner runnable from a documented, reproducible setup that provides the required Unicode width data.

CONSTRAINTS:
- Preserve the existing Unicode 17 width contract unless a separately justified and tested migration is approved.
- Respect Workflows skill governance and preserve unrelated changes.

FORMAT:
- Provide the narrow dependency, runner, or guidance changes needed, or a verified no-change finding. Report commands, dependency versions, test results, and any remaining limitations.

DEFINITION OF DONE:
- [x] Reproduce the unsupported dataset failure and the compatible dependency run, or explain with evidence why the original state is no longer reproducible.
- [x] Demonstrate that the documented setup runs the actual helper with the intended dataset, returns exit 0 for a clean fixture, and still reports padding differences for an unaligned fixture.
- [x] Run the existing aligner tests and applicable skill validation; document the dependency policy and verify an unsupported dataset still fails explicitly.

FAILURE (any of these = not done):
- Bypassing deterministic checks or silently changing the width standard.
- Claiming success from installation alone without running the helper and tests.
- Overwriting unrelated dependency changes or formatting the original Hermes effort document without authorization.

## Verification Checklist

- [x] Dependency failure and compatible run are evidenced with command output.
- [x] Documented setup, fixtures, existing tests, and applicable validator are verified.
- [x] Every in-pass Prompt Contract DEFINITION OF DONE item is satisfied and no FAILURE condition remains active.

## Checklist Tick Discipline

**Checklist Tick Discipline.** The executing agent ticks every DEFINITION OF DONE and Verification Checklist box its own evidence supports, in the same pass, and states the evidence for each. Leave a box unticked only when the claim is false, unevidenced, or ambiguous — and say which and why. An unticked box means "not done," never "done but awaiting someone else's confirmation." Independent verification re-checks the ticks; it does not supply them. A tick asserts what this pass did and evidenced; it does not assert that the result is proven correct in later production use.

## Feedback Section

### Feedback 1 — 2026-11-17 — Heavy Agent — Build PASS

- Reproduced the original dependency-policy failure from Workflows: `uv run --no-project --with 'wcwidth>=0.2.14' python -X utf8 -c "import wcwidth; print(wcwidth.list_versions())"` resolved wcwidth 0.9.4, whose only listed dataset was 18.0.0. `uv run --offline --no-project --with 'wcwidth==0.9.4' python -X utf8 Skills/markdown-table-aligner/scripts/align_markdown_tables.py check 'tmp/markdown_table_aligner_clean.md' --json` exited 2 with an explicit missing Unicode 17.0.0 error.
- Compatible run: isolated wcwidth 0.2.14 listed Unicode 17.0.0. The same pinned runner checked `../../../Archive/Live/Documentation/Personal/Hermes/4.) Hermes Effort Levels by Lab.md` read-only with exit 0 and `[]`; the original document is currently clean. No formatting was applied to it.
- Changed `Skills/requirements.txt` from minimum-only to `wcwidth==0.2.14`; preserved its unrelated pre-existing edits. Updated the local skill commands and README to use an isolated pinned `uv run --no-project` runner, and corrected the helper's stale upgrade diagnostic. Unicode 17.0.0 remains the code contract.
- Fixture evidence: pinned helper `check tmp/markdown_table_aligner_unaligned.md --json` exited 1 with `needs_alignment` at lines 2 and 3; `format` to `tmp/markdown_table_aligner_clean.md` exited 0; `check` on that clean table exited 0 with `[]`. The temporary fixtures are under the workspace `tmp/`.
- Validation at HEAD `bb8b39cac3f3113a91722a17b69bb347301596ef`: pinned full aligner test file passed 13 tests, including an unsupported-dataset regression; `python -X utf8 C:/Users/Admin/.codex/skills/.system/skill-creator/scripts/quick_validate.py Skills/markdown-table-aligner` exited 0 (`Skill is valid!`); `git diff --check` on the five touched skill/manifest files exited 0. The unsupported 0.9.4 run still exited 2 after the patch. No global sync or finalization was performed in this build stage.

## Agent Change Log

| Date and Time       | Agent        | Model       | Action  | Scope                                       |
| ------------------- | ------------ | ----------- | ------- | ------------------------------------------- |
| 2026-11-17-21:14:46 | Hermes Agent | gpt-6.2-sol | Created | Dependency compatibility fix                |
| 2026-11-17-21:46:18 | Heavy Agent  | GPT 6 Sol   | Updated | Pinned Unicode 17 runner and build evidence |
