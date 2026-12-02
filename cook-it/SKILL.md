---
name: cook-it
description: Take a GitHub issue or PR to a proven, reviewed PR ready for the user to merge, while the user half-watches. Use on /cook-it, or when the user hands off an issue or PR "unattended" or "while I'm away". Invoked as /cook-it <issue | PR | task>.
---

# Cook It

Take the issue or PR to ready-to-merge while the user half-watches. Never merge; the user does.

## Permissions

| Allowed                                               | Never                                                     |
| ----------------------------------------------------- | --------------------------------------------------------- |
| Worktree, branch, commit, push, rebase, fix conflicts | Merge, auto-merge, merge queue                            |
| `--force-with-lease` on this task's branches          | Push to default branch, force-push others                 |
| Run tests, app, dev servers, screenshots              | Touch production, delete data, edit outside the worktree  |
| Open a PR, or push to the given PR                    | Close a PR/issue, `--admin`, bypass protection            |
| Remove this task's worktree after merge               | Remove a worktree with an unmerged PR or uncommitted work |

This request grants test permission over "ask first" project rules. "How to test" rules and harness prompts still apply.

## Flow

```
0 Worktree → 1 Understand → 2 Test first → 3 Implement → 4 Prove → 5 Review + PR → 6 Babysit → 7 Hand off → 8 Clean up
              ├ unclear → /grill-with-docs
              └ too big → /to-stack-pr (2–6 per layer)
```

0. **Worktree.** Never the user's checkout. `/cull-worktrees` first.
   - Harness-made worktree, or branch already checked out in one → use it.
   - Else `git fetch origin`, then `git worktree add -b <branch> ../<repo>.worktrees/<branch> origin/<default>` (given PR: `git worktree add ../<repo>.worktrees/<branch> <pr-branch>`).
   - `cd` in, install deps, copy `.env*` from the main checkout.
1. **Understand.** `gh issue view <ref> --comments` · `gh pr view <ref> --comments` · `gh pr diff <ref>` + linked issues. Unclear in a way that matters → `/grill-with-docs`; else pick defaults and note them. Too big for one PR → `/to-stack-pr`; the gate applies to every layer.
2. **Test first.** Failing test, watch it fail (`/karpathy-guidelines`). No test setup → smallest repro. UI → **before** screenshot (see Capturing evidence).
3. **Implement.** Smallest change that goes green. Reuse existing code. Pure functions, side effects at the edges.
4. **Prove.** Tests and CI pass. UI → **after** screenshot, same page, state and capture steps. Perf, size, query or security change → `/benchmark`, put its table in the PR body.
5. **Review + PR.** One round by a findings-only subagent; fix real findings, decline the rest with a reason. Rebase, then `/file-pr` (or push to the given PR).
6. **Babysit.** `/babysit-pr` until the gate passes. Prove each fix before pushing. Don't end your turn while checks run.
7. **Hand off.** Stop your dev servers, unwatch, report. Keep the worktree.
8. **Clean up.** After merge → `/cull-worktrees <PR>`.

## Capturing evidence

Every part of the change visible, before and after. One screenshot per hidden part if it won't fit in one.

| Change is…                                     | Do before capture                                           |
| ---------------------------------------------- | ----------------------------------------------------------- |
| Inside a collapsed card, accordion, menu, tab  | Expand / open it                                            |
| In an overflowing container                    | Scroll it until the whole change is seen, capture each step |
| Below or outside the viewport                  | Scroll the page to it, or take a full-page screenshot       |
| Behind hover, focus, modal, toast, other state | Trigger that state                                          |

- Same steps for before and after, so the pair matches.
- Crop or annotate so the changed part is obvious.

## PR body

`/file-pr` style, plus:

```md
Closes #<issue>

| Page / route        | Before                      | After                     | Why                         |
| ------------------- | --------------------------- | ------------------------- | --------------------------- |
| `/settings/billing` | Save button stays disabled. | Save enables after edits. | #123: "can't save new card" |

<before / after screenshots>

<benchmark table, if any>

**Proof:** <tests added + checks run>
```

- `Closes #N` (fixed) · `Refs #N` (partial) · no issue → skip.
- One row per change; not UI → module or function. Behavior, not code.
- Why: source + short quote, else `Needed for <row>`. Never invent.
- Can't upload screenshots → list paths in the report.

## Ready gate

On the latest commit: proof covers the whole diff · required checks green · bot findings fixed or dismissed · no changes requested · up to date and mergeable. Before each push: auto-merge off, not queued.

## Asking the user

Question tool only, with PR link, blocker and options (recommended first). Ask only when grilling needs answers, you can't prove the change, the gate can't pass, the next step is **Never**, or another PR makes this obsolete. No answer → leave it unmerged and open your final message with the question.

## Report

| Field     | Content                                          |
| --------- | ------------------------------------------------ |
| PR        | link + head SHA (stack → one row per layer)      |
| Verdict   | ✅ ready · ⏳ awaiting approval · ⛔ blocked (why) |
| Proof     | tests, checks, screenshots                       |
| Review    | fixed / declined                                 |
| Decisions | defaults picked                                  |
| Risks     | still open                                       |
| Worktree  | path                                             |
