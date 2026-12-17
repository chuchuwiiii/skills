---
name: cook-it
description: Take a GitHub issue or PR to a proven, reviewed PR ready for the user to merge, while the user half-watches. Use on /cook-it, or when the user hands off an issue or PR "unattended" or "while I'm away". Invoked as /cook-it <issue | PR | task>.
model: sonnet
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
0 Worktree → 1 Understand → 1b Scope summary → 2 Test first → 3 Implement → 4 Prove → 5 Review + PR → 6 Babysit → 7 Hand off → 8 Clean up
              ├ unclear → /grill-with-docs
              └ too big → /to-stack-pr (2–6 per layer)
```

0. **Worktree.** Never the user's checkout. `/cull-worktrees` first.
   - Harness-made worktree, or branch already checked out in one → use it.
   - Else `git fetch origin`, then `git worktree add -b <branch> ../<repo>.worktrees/<branch> origin/<default>` (given PR: `git worktree add ../<repo>.worktrees/<branch> <pr-branch>`).
   - `cd` in, install deps, copy `.env*` from the main checkout.
1. **Understand.** `gh issue view <ref> --comments` · `gh pr view <ref> --comments` · `gh pr diff <ref>` + linked issues. Check **Required input**; missing → ask before step 2. Unclear in a way that matters → `/grill-with-docs`; else pick defaults and note them. Too big for one PR → `/to-stack-pr`; the gate applies to every layer.
   - **Patterns.** Find 2–3 nearest existing examples of the same kind (route, component, query, test). Copy their structure, naming, errors, tests.
   - 🐛 **Root cause.** Reproduce, trace symptom → first wrong value. Name it: `file:line — why`. Grep for other hits of the same cause.
   - **1b. Scope summary.** Before any test or code, show the user what will change, so they can redirect. Use `send_to_user` when available, else a plain message. Don't wait for a reply unless **Asking the user** applies; if they reply with changes, update the summary and re-post it before step 2.
     - Table, one row per change: `Area / file` · `What changes` · `Why`. Behavior, not code.
     - Then: **Out of scope** (left untouched) · **Follows** (examples from Patterns) · **Root cause** (bugs) · **Defaults picked** · **Risks** (migrations, shared code, behavior others rely on).
     - Stack → one summary per layer, plus the split.
2. **Test first.** Failing test, watch it fail (`/karpathy-guidelines`). No test setup → smallest repro. Capture **before** evidence for every change (see Capturing evidence).
3. **Implement.** No commit until `/verify` is green on that tree, every commit, not just the last. Smallest change at the root cause that goes green. Follow the Patterns; new pattern / dep / abstraction only if none fits, say why in the PR. No symptom patches (null guard, try/catch, retry, timeout bump, one-off `if`, skipped test) unless the cause is out of reach → list under Risks. Pure functions, side effects at the edges.
   - **Comments.** Only the why: decision, context, constraint, link (issue, spec, bug). Never restate what the code does, narrate the change (`// added X`, `// fixed`), or label the obvious. No why → no comment.
4. **Prove.** `/verify` green again on the final tree, CI passes. Capture **after** evidence for every change, same steps as before. No evidence → not done. Perf, size, query or security change → `/benchmark`, put its table in the PR body.
5. **Review + PR.** One round by a findings-only subagent (`model: sonnet`), also checks: fixes cause not symptom · matches existing patterns · no what-comments; fix real findings, decline the rest with a reason. Rebase, then open a real (not draft) PR with `gh pr create` (see PR body), or push to the given PR.
6. **Babysit.** `/babysit-pr` until the gate passes or its 5-minute wait times out (→ ⏳ in the report). Prove each fix before pushing; same root-cause rule.
7. **Hand off.** Stop your dev servers, unwatch, report. Keep the worktree.
8. **Clean up.** After merge → `/cull-worktrees <PR>`.

## Required input

Classify the task, then check the issue / PR / prompt has every **From the user** field. Missing any → ask in one question (all gaps at once). Never guess them.

| Type        | From the user (goal)                                                                                                                         | From the user (verification)        | Cook-it delivers (verification)                                                                         |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------- | ------------------------------------------------------------------------------------------------------- |
| 🐛 Bug      | Page / menu / screen · steps to reproduce                                                                                                    | Expected result                     | Test case asserting the expected result · before/after screenshot (or `/benchmark` for perf bugs)       |
| ✨ Feature  | Where it lives · what it does · what it looks like (front-end: mockup, reference or description) · acceptance criteria (perf, networking, queries, …) | Acceptance criteria are the checks | Captured evidence per criterion · DB schema shown when it changes · `/benchmark` for perf criteria      |
| 🗑️ Removal  | What to remove                                                                                                                               | —                                   | Its tests and dependents removed too (SQL schema / migrations, types, constants, routes, assets, deps) · `grep` showing zero references · `/verify` green |

- Mixed task (e.g. feature that removes old code) → apply every matching row.
- Put the user's answers in the PR body, so the reviewer sees the target.

## Capturing evidence

**Required for every change, no exceptions.** A change without before/after evidence is not done, even if tests pass.

Every part of the change visible, before and after. One screenshot per hidden part if it won't fit in one.

### Invisible layers

No UI? Display the result itself. Capture real output (code block or terminal screenshot), never a description of it.

| Layer                         | Show before / after                                               |
| ----------------------------- | ----------------------------------------------------------------- |
| Server fn, API route, webhook | Request + response (`curl`, JSON), including the error case       |
| DB, migration                 | Query output of affected rows, or schema diff                     |
| SEO, meta, sitemap, robots    | Rendered `<head>` / `curl` of the page, validator result          |
| Cron, job, script, CLI        | Run log or command output                                         |
| Notification, email, LINE     | Sent payload, or the received message                             |
| Perf, size, query, security   | `/benchmark` table                                                |
| Pure logic, refactor          | Test output showing the behavior; refactor → same output both sides |

### UI

| Change is…                                     | Do before capture                                           |
| ---------------------------------------------- | ----------------------------------------------------------- |
| Inside a collapsed card, accordion, menu, tab  | Expand / open it                                            |
| In an overflowing container                    | Scroll it until the whole change is seen, capture each step |
| Below or outside the viewport                  | Scroll the page to it, or take a full-page screenshot       |
| Behind hover, focus, modal, toast, other state | Trigger that state                                          |

- Same steps for before and after, so the pair matches.
- Crop or annotate so the changed part is obvious.

## PR body

- Title: repo's convention (check recent merged PRs), says why it matters. ✅ `perf(server): cut websocket frames 70% with gzip` ❌ `perf(server): negotiate permessage-deflate`.
- Open with the problem in plain words, then the fix. No implementation inventory.
- End with `Created with <model> in <harness>.` (include subagent models).
- Scan title, body and attachments for secrets and private details first.
- GraphQL rate-limited → `gh api repos/<owner>/<repo>/pulls -f title=... -f head=... -f base=... -F body=@<file>`.

```md
<problem → fix, 1–2 sentences>

Closes #<issue>

| Page / route        | Before                      | After                     | Why                         |
| ------------------- | --------------------------- | ------------------------- | --------------------------- |
| `/settings/billing` | Save button stays disabled. | Save enables after edits. | #123: "can't save new card" |

<before / after evidence: screenshots, or output blocks for invisible layers>

<benchmark table, if any>

**Root cause:** <file:line — why> (bugs)

**Proof:** <tests added + checks run>
```

- `Closes #N` (fixed) · `Refs #N` (partial) · no issue → skip.
- One row per change; not UI → module or function. Behavior, not code.
- Why: source + short quote, else `Needed for <row>`. Never invent.
- Can't upload screenshots → list paths in the report.

## Ready gate

On the latest commit: `/verify` green · every Required input deliverable met · before/after evidence for every row of the change table · proof covers the whole diff · required checks green · bot findings fixed or dismissed · no changes requested · up to date and mergeable. Before each push: auto-merge off, not queued.

## Asking the user

Question tool only, with PR link, blocker and options (recommended first). Ask only when Required input is missing, grilling needs answers, you can't prove the change, the gate can't pass, the next step is **Never**, or another PR makes this obsolete. No answer → leave it unmerged and open your final message with the question.

## Report

| Field     | Content                                          |
| --------- | ------------------------------------------------ |
| PR        | link + head SHA (stack → one row per layer)      |
| Verdict   | ✅ ready · ⏳ awaiting approval · ⛔ blocked (why) |
| Proof     | tests, checks, before/after evidence             |
| Review    | fixed / declined                                 |
| Decisions | defaults picked                                  |
| Risks     | still open                                       |
| Worktree  | path                                             |
