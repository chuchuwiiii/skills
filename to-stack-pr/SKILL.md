---
name: to-stack-pr
description: Split a large feature, issue or PR into a stack of small PRs, each based on the one below. Use on /to-stack-pr, or when a change is too big for one PR (several concerns, or likely over ~400 changed lines). Invoked as /to-stack-pr <issue | PR | branch | task>.
---

# To Stack PR

One big change → small stacked PRs. Never merge; the user does.

```
main ← 01-schema ← 02-api ← 03-ui
       PR #1       PR #2    PR #3
```

## Flow

1. **Plan.** Read the source (`gh issue view` · `gh pr view` · `gh pr diff`), slice per the rules.
2. **Confirm** the plan with the question tool. Under `/cook-it` → skip, note it in the report.
3. **Build.** One worktree, one branch per layer, each off the layer below.
   - Issue / task → per layer: `/cook-it` steps 2–4.
   - Existing PR → per layer: `git checkout <src> -- <paths>` or `git restore -p -s <src> <paths>`, commit. Then `git diff <src> <top>` must be empty.
4. **Verify.** Each layer builds and passes tests alone.
5. **Open PRs** bottom-up with `/file-pr`, base = layer below. Add the stack table.
6. **Restack** when a lower layer changes: from the top, `git rebase --update-refs <changed>`, then `git push --force-with-lease` each moved branch.

## Slicing rules

- One concern per layer. Refactors never share with behavior changes.
- Each layer is safe to merge alone. Unfinished UI → flag or not wired up.
- Order: schema / types → logic → API → UI → cleanup. No forward dependencies.
- ≤ ~400 changed lines per layer (excluding generated files), 2–5 layers.
- Repo uses `gt` or `git-spice` → use it.
- Branches `<topic>/01-<slug>`; titles follow repo convention.

## Stack table

```md
**Stack** (merge from #1 up)

| #   | PR   | Layer         |
| --- | ---- | ------------- |
| 1   | #101 | schema        |
| 2   | #102 | API ← this PR |

Refs #<issue>
```

`Closes #N` only on the top PR. Fill PR numbers once all are open (`gh pr edit`).

## After a merge

Next PR's base → default branch (`gh pr edit --base` if GitHub didn't). Restack the rest onto `origin/<default>`; squash merges need `git rebase --onto origin/<default> <merged> <next>`.

## Rules

- Never merge. Never rewrite or close a source PR; tell the user to close it.
- `/babysit-pr` only when asked or under `/cook-it`.

## Report

| #   | Branch          | PR     | Base   | Status             |
| --- | --------------- | ------ | ------ | ------------------ |
| 1   | `topic/01-slug` | #N url | `main` | ✅ · ⏳ · ⛔ why   |

Plus: source PR, decisions, worktree path.
