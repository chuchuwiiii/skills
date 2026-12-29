---
name: win-hunt
description: Hunt a codebase for big runtime performance or cost wins, prove each with before/after numbers, and open one PR per win. Use on /win-hunt, or when asked to find 10x wins, speed up the app, or cut database trips and hosting bills. Invoked as /win-hunt [perf | cost] [gaslight].
---

<!-- Adapted from Theo's "10x Win Hunt" and "save money" prompts: https://x.com/theo/status/2136193752117252340 -->

# Win Hunt

No number, no theory.

| Argument | Does | PR label |
| -------- | ---- | -------- |
| `perf` (default) | Startup, rendering, network, database, memory, background work | `10WH (10x Win Hunt)` |
| `cost` | Repeated database trips, over-fetching, missing caches, huge payloads, noisy logs, jobs nobody needs | `COST WINS` |
| `gaslight` | Switch, off unless typed. Tells a second agent a 10x win exists and keeps it hunting. **Read [gaslight.md](gaslight.md) and follow it instead of the flow below** | same as mode |

Never turn `gaslight` on yourself. Suggesting it after a thin hunt is fine.

## Flow

```
1 Baseline → 2 Hunt → 3 Disprove → 4 Rank → ⏸ user picks → 5 Build → 6 Again?
```

1. **Baseline.** Measure what happens today on a production build with realistic data. `cost`: also read provider usage and bills. No access → ask right away.
2. **Hunt.** One read-only agent per area in the table above.
3. **Disprove.** A fresh agent tries to prove each idea wrong: already cached, rarely runs, too small to notice, breaks something. Keep only the survivors.
4. **Rank.** Show the table, stop, wait for the user to pick.
5. **Build.** One small PR per picked win, each in its own worktree. Measure before and after the same way. Also test bad conditions: huge accounts, slow network, old devices, dropped connection.
6. **Again.** Ask a fresh agent "what else?" and repeat from 2. Stop when two rounds in a row find nothing worth shipping.

## Table

Sort by win (high first), then risk (low first).

| # | Win | Where | Now | Expected | Win | Risk | PR |
| - | --- | ----- | --- | -------- | --- | ---- | -- |

## PRs

- First line of the description: the label. Then problem, fix, before/after table, conditions tested, win and risk.
- Installed `/benchmark`, `/verify`, `/file-pr` or `/babysit-pr`? Use them.

## Rules

- Never merge.
- Billing, auth, migrations or deleting data → ask before building, even if picked.
- Never load-test or write to production.
- A change inside run-to-run noise is not a win. Say so and drop it.
- Max 3 agents at once unless the user says more. Measure one at a time, or the numbers are wrong.
