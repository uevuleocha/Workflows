---
type: operation
title: Skills Dependency Manifest and Drift Checker
created: 2026-09-25
updated: 2026-09-25
status: current
tags: [skills, dependencies, maintenance]
sources:
  - "Archive/Live/Documentation/Personal/Skills/2.) Skills Dependency Manifest And Drift Checker.md"
---

**Summary:** The maintained manifest explains helper runtime requirements and the drift checker used to keep declarations aligned.

## Agent Provenance

| Field                  | Value                    |
| ---------------------- | ------------------------ |
| Content owner          | Uzo                      |
| Original writing agent | Codex Agent              |
| Original writing LLM   | GPT 6 Sol                |
| Created                | 2026-09-25               |
| Artifact role          | Operation knowledge page |

## Purpose

The [durable documentation](<../../Archive/Live/Documentation/Personal/Skills/2.) Skills Dependency Manifest And Drift Checker.md>) records why helper dependencies must be declared before execution. `Skills/requirements.txt` is the local package list and `Skills/check_dependency_drift.py` checks skill declarations against helper imports.

## Procedure and evidence

Read the maintained manifest before changing helper dependency declarations. Run the drift checker and each affected helper's own tests after a local-master change. The manifest remains authoritative for its exact commands and known exceptions.

## Related knowledge

- [Durable Artifact Skill Registry](durable-artifact-skill-registry.md)
- [Local Master First](../patterns/local-master-first.md)

## Agent Change Log

| Date and Time       | Agent       | Model     | Action  | Scope               |
| ------------------- | ----------- | --------- | ------- | ------------------- |
| 2026-09-25-20:41:11 | Codex Agent | GPT 6 Sol | Created | dependency manifest |
