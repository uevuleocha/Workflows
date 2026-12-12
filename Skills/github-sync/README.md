# GitHub Sync

Two modes for the current repository:

- **Push mode** (`/github-sync all` or `/github-sync particular <path>...`): runs `git-diff` and then `stage-commit-push` in one autonomous pass using the caller's All or Particular scope, so the repository is inspected, staged, committed, pushed, and—when eligible—its parent hub pointer synchronized without routine approval pauses.
- **Pull mode** (`/github-sync pull`): runs `git-diff`, then `scripts/github_sync_pull.py`, which fetches and fast-forwards only when the branch is strictly behind, then `git-diff` again. It stops safely with no change on split history, a file in the way, staged changes, or a secret file, and never merges, rebases, resets, stashes, cleans, or forces. Pull nested repositories first and the hub last.

## Related skills

- `git-diff` — required read-only evidence pass (before mutation in Push mode; before and after in Pull mode).
- `stage-commit-push` — required scoped commit, push, proof, and hub-pointer workflow (Push mode only).
- `sync-this` — runs `wiki-sync` then `github-sync all` for one workspace, or from the hub for named workspaces with the hub last.
