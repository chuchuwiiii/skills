---
name: ci-wins
description: Make CI faster and cheaper, with measured before/after times and one PR per win. Use on /ci-wins, or when CI is slow, expensive or worth parallelizing. Invoked as /ci-wins [workflow].
---

<!-- Adapted from Theo's "CI Win" prompt: https://x.com/theo/status/2136193752117252340 -->

# CI Wins

Goal: at least 2x faster, aim for 4x. Same checks, less waiting.

## Flow

```
1 Baseline → 2 Find the slow path → 3 Rank → ⏸ user picks → 4 One PR per win → 5 Report
```

1. **Baseline.** Last 30 days of runs: median and p95 wall time per workflow, total minutes, failure and re-run rate. GitHub Actions: `gh run list --workflow <name> --created ">=<date>" --limit 1000 --json databaseId,conclusion,createdAt,updatedAt,attempt`, then `gh run view <id> --json jobs` on about 10 typical runs. Leave out re-runs from wall time, they include idle time.
2. **Find the slow path.** Only the longest chain of dependent jobs sets wall time. Work on that first.

   | Look for | Fix |
   | -------- | --- |
   | Jobs waiting on each other for no reason | Drop the `needs`, run in parallel |
   | One long test job | Split into shards by past timing |
   | Install or build repeated per job | Cache, or build once and share it |
   | Everything runs on every change | Path filters, affected packages only |
   | Old commits still running | `concurrency` with cancel-in-progress, on PRs only |
   | Slow checkout or Docker build | Shallow clone, layer cache |
   | Flaky step that gets re-run | Fix the flake |
   | Job limited by CPU or RAM | Bigger or faster runner: compare Blacksmith, Depot and GitHub's larger runners |

   Ideas from a fast repo: [T3 Code's workflows](https://github.com/pingdotgg/t3code/tree/main/.github/workflows).
3. **Rank.** Show the table, stop, wait for the user to pick.
4. **Build.** One PR per picked win. Its own CI runs are the proof: compare at least 3 runs, warm and cold cache.
5. **Report.** The table again with PR links and real numbers.

## Table

Sort by win (high first), then risk (low first).

| # | Win | Now → after | Saved / 30 days (time, $) | Win | Risk | PR |
| - | --- | ----------- | ------------------------- | --- | ---- | -- |

## PR description

Starts with:

```md
CI Win

- **Improvement:** 2m31s → 1m54s (25% faster)
- **Saved over 30 days:** <hours> → <hours> (~$<amount>, estimated from <runs> runs)
- **Merge risk:** high | medium | low
```

Dollars need a real price: use the plan's current rate, or leave them out. Public repos on standard GitHub runners are free.

## Rules

- Never merge, and never turn on auto-merge.
- Never get faster by checking less: no removed tests, no `continue-on-error`, no loosened checks.
- Skipped by a path filter + required check = PR stuck forever. Keep required checks reporting.
- More shards can cost more minutes. Show time and cost both.
- New CI provider, paid runner or secret → recommend it with a price, and let the user sign up.
- Installed `/verify` or `/file-pr`? Use them.
