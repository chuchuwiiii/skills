---
name: babysit-pr
description: Watch a pull request through CI and review until it is ready, for up to 5 minutes per wait. Use on /babysit-pr, or when the user asks to monitor, watch or babysit a PR. Invoked as /babysit-pr <PR>.
---

<!-- Adapted from t3dotgg/tstack's babysit-pr skill (https://github.com/t3dotgg/tstack/tree/main/skills/babysit-pr), replacing its pr-wait script with a 5-minute `gh pr checks --watch`. -->

# Babysit PR

Get the PR to green and reviewed. Never merge unless the user asked.

## Loop

```
Handle what's there → Wait (≤ 5 min) → Event? ─ yes → Handle → Wait
                                         └ timeout → Check once → Hand off
```

1. **Handle what's there.** Failed checks, comments and reviews newer than the latest push. See Handling.
2. **Wait, 5 minutes max.** One watcher per PR. Never write your own `sleep` / polling loop.

   | Harness       | Wait with                                                                                                  |
   | ------------- | ---------------------------------------------------------------------------------------------------------- |
   | T3 Code       | `watch_pull_request`, end your turn. It wakes you on failures, green, comments, reviews, conflicts.        |
   | Claude Code   | `gh pr checks <pr> --watch --fail-fast --interval 30` in the background (Bash or Monitor), `timeout: 300000` |
   | Anything else | Same `gh` command, wrapped in a 5-minute timeout                                                           |

3. **Timeout.** Check state once (`gh pr checks <pr>`, `gh pr view <pr> --comments`). Still pending with nothing to act on → stop waiting, unwatch, report ⏳ with what's pending. Don't restart the wait.
4. **After every push**, start again from 1.

No action needed on an event → end your turn quietly. Never post or say "still waiting".

## Handling

| Event                        | Do                                                                                            |
| ---------------------------- | --------------------------------------------------------------------------------------------- |
| Check failed                 | Read logs. Real failure → fix, prove locally, push. Infra flake → rerun once.                 |
| Bot / human finding          | Verify against the source. Real → fix. False positive → reply with a reason, resolve thread.  |
| CodeRabbit                   | Advisory. Treat like any finding, never wait for it.                                          |
| `.macroscope/check-run-agents/*.md` exists | Read those rules before replying to Macroscope.                                 |
| BEHIND or DIRTY              | `git fetch`, rebase on base, fix conflicts, `--force-with-lease`.                             |
| Overlapping PR makes it moot | Stop, ask the user before closing.                                                            |

- Keep the PR at the size the goal needs. Decline nice-to-haves (extra tests, edge guards, compat, micro-perf) with a reason and list them as follow-ups. Prefer the fix that deletes code.
- Comments: short, specific, one point each. No filler, no "thanks!" spam.

## Rate limits

`gh pr view` / `gh pr checks` use GraphQL. Out of GraphQL (`gh api rate_limit --jq .resources.graphql`) → use REST:

- PR: `gh api repos/<owner>/<repo>/pulls/<n>`
- Checks: `gh api repos/<owner>/<repo>/commits/<sha>/check-runs`
- Review comments: `gh api repos/<owner>/<repo>/pulls/<n>/comments`

## Done

Ready when, on the latest head: required checks green · findings fixed or dismissed · no changes requested · not BEHIND or DIRTY.

Hand off (ready, ⏳ timeout, or blocked) → `unwatch_pull_request` first in T3 Code, kill any background watcher, then report:

| Field   | Content                              |
| ------- | ------------------------------------ |
| PR      | link + head SHA                      |
| Verdict | ✅ ready · ⏳ pending (what) · ⛔ blocked (why) |
| Fixed   | checks / findings fixed              |
| Declined| findings dismissed + reason          |
