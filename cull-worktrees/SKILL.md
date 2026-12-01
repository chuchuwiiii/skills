---
name: cull-worktrees
description: Remove git worktrees whose PRs are merged, plus their local branches. Use on /cull-worktrees, after a PR is merged, or when the user asks to clean up, prune or tidy worktrees. Invoked as /cull-worktrees [repo path | PR | worktree path].
---

# Cull Worktrees

Remove worktrees that are done. Safe by default: anything not clearly done stays.

## Scope

| Input         | Culls                              |
| ------------- | ---------------------------------- |
| none          | every worktree of the current repo |
| repo path     | every worktree of that repo        |
| PR / worktree | that one worktree                  |

Never the main checkout. Never a worktree the current session is working in, unless asked; `cd` to the main checkout first.

## Flow

```
git worktree list → per worktree: branch → PR state → clean? → remove
```

1. `git fetch --prune origin`, then `git worktree list --porcelain`.
2. Per worktree, find its PR: `gh pr list --head <branch> --state all --json number,state,url,headRefOid`.
3. Decide:

| PR state | Uncommitted / unpushed work | Action                   |
| -------- | --------------------------- | ------------------------ |
| `MERGED` | none                        | remove                   |
| `MERGED` | some                        | keep, report what's left |
| `OPEN`   | any                         | keep                     |
| `CLOSED` | any                         | keep, ask the user       |
| no PR    | any                         | keep                     |
| detached | any                         | keep                     |

- Uncommitted: `git -C <wt> status --porcelain` not empty.
- Unpushed: `git -C <wt> rev-parse HEAD` ≠ PR `headRefOid` (commits added after merge; upstream may be gone).

4. Remove: `git worktree remove <wt>` · `git branch -D <branch>` (squash merges break `-d`; PR state already proved it merged) · `git worktree prune` once at the end.
5. Empty parent folder left (e.g. `../<repo>.worktrees/`) → `rmdir` it.

## Rules

- Never `--force` on `worktree remove`. It refuses → keep, report why.
- Stop dev servers running from a worktree before removing it. Ports you can't trace to it → leave alone.
- Never touch remote branches; GitHub deletes them on merge if the repo wants that.
- `CLOSED` PRs need the user: use the question tool, recommend keeping.

## Report

| Worktree | Branch | PR     | Result                     |
| -------- | ------ | ------ | -------------------------- |
| path     | name   | #N url | 🗑️ removed · ⏸️ kept (why) |

Nothing to cull → one line saying so.
