# Sync This

Runs `wiki-sync` (whole workspace) and then `github-sync all` for the workspace you are in. Run from the hub with workspace names, it does the same for each named workspace, always runs the hub last, and makes exactly one hub-pointer step at the end. A read-only planner (`scripts/sync_this_plan.py`) works out the order and stops on an unknown or ambiguous name before anything changes; its tests use throwaway local repositories only.

## Related skills

- `wiki-sync` — the wiki step for each workspace (skipped with a note when the workspace has no `wiki/wiki-schema.md`).
- `github-sync` — the GitHub step for each workspace (`github-sync all`, with `no hub sync` for nested workspaces run from the hub).
- `stage-commit-push` — the one pointer-only hub commit at the end when the hub was not named.
