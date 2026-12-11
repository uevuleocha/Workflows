---
type: skill
title: "New Workspace"
created: 2026-10-29
updated: 2026-10-29
status: current
tags: [skill, source-reviewed]
sources:
  - "Skills/new-workspace/SKILL.md"
---

# New Workspace

**Summary:** Bootstrap a fresh existing folder into an isolated local Git workspace after confirming its identity.

## Agent Provenance

| Field                  | Value                |
| ---------------------- | -------------------- |
| Content owner          | Uzo                  |
| Original writing agent | Codex Agent          |
| Original writing LLM   | GPT 6 Astra          |
| Created                | 2026-10-29           |
| Artifact role          | Skill knowledge page |

## Purpose and invocation

Use `/new-workspace` for a lightweight fresh-workspace bootstrap. Bare `initialize` remains session intake; [workspace-setup](workspace-setup.md) owns established-workspace parity.

## Workflow and outputs

Resolve the existing target, infer its identity, and obtain approval of one pre-filled identity block. Preview with the bundled helper before using `--apply --confirmed`. Create only missing root contracts and README, an empty ignore file, Archive Live/Historical and tmp folders, and a local repository. Commit only files created by this run unless the user explicitly chooses no commit.

## Boundaries

Preserve existing files. Nonempty canonical contracts identify an established workspace and stop bootstrap. Refuse path redirects, unsafe Git metadata, staged changes, collisions, and uncertain identity. Never modify the hub, add a remote, push, or create settings, a wiki, a standards clone, or gitkeep files. Frozen bundled templates avoid runtime dependence on another workspace. This sync does not descend into template directories carrying workspace markers.

## Dependencies and validation

Python 3.10+ and Git are required. The documented integration suite covers fresh and partial targets, repository isolation, no-overwrite behavior, commit scope, and explicit no-commit. Git checks do not verify Claude sidebar grouping. The executed prompt retains sidebar and hub-coverage checks for later real use.

## Related knowledge

- [Workspace setup and parity](../operations/workspace-setup-parity-standards.md)
- [Registry](../operations/durable-artifact-skill-registry.md)
- [Source procedure](../../Skills/new-workspace/SKILL.md)
- [README](../../Skills/new-workspace/README.md)

## Agent Change Log

| Date and Time       | Agent       | Model       | Action  | Scope           |
| ------------------- | ----------- | ----------- | ------- | --------------- |
| 2026-10-29-19:36:08 | Codex Agent | GPT 6 Astra | Created | Bootstrap skill |
