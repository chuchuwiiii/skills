---
name: history-wins
description: Audit past agent sessions in this codebase for wasted compute (CPU, RAM) or slow tool calls, then fix the causes. Use on /history-wins, or when asked why agents are slow, heavy or waiting in this repo. Invoked as /history-wins [compute | tools].
---

<!-- Adapted from Theo's "COMPUTE WINS" and "TOOL CALL WINS" prompts: https://x.com/theo/status/2136193752117252340 -->

# History Wins

Your sessions already recorded what was slow. Find it, fix the cause.

| Mode | Question | PR label |
| ---- | -------- | -------- |
| `compute` | Where did CPU, RAM or too few free resources hold agents back? | `COMPUTE WINS` |
| `tools` | Where did agents wait on tool calls? What can be 10x faster? | `TOOL CALL WINS` |

No mode → run both, one table.

## Flow

```
1 Scan history → 2 Find causes → 3 Measure → 4 Rank → ⏸ user picks → 5 One PR per win → 6 Report
```

1. **Scan.** Run [scripts/scan-history.py](scripts/scan-history.py) from the repo. It reads Claude Code and Codex logs for this repo and its worktrees.
   ```sh
   python3 <this skill's folder>/scripts/scan-history.py --days 30
   ```
   - Prints time per command, plus sessions with out-of-memory, killed, timeout or disk-full output.
   - No sessions, or under a week of them → say so, and suggest a longer history setting (Claude Code: `cleanupPeriodDays`).
   - Other agents: read their session logs directly.
2. **Find causes.** Take the top rows and open a few of the listed sessions around them. A row is a lead, not a finding: time includes waiting for permission approval, and a signal can be quoted text.

   | Look for | Typical fix |
   | -------- | ----------- |
   | Full test suite or typecheck for a small change | Script that runs only affected files |
   | Same install or build repeated in every worktree | Shared cache or store, incremental build |
   | Several heavy commands at once | Worker limit, run them one by one |
   | Dev servers or watchers left running | Stop step in the script or agent docs |
   | Fixed sleeps and polling | Wait for the real event |
   | Huge output read back by the agent | Quiet reporter, failures only |
   | Command fails, gets retried many times | Fix the setup, or document the right command |
3. **Measure.** Re-run the slow command today (`hyperfine`, or `/usr/bin/time -l` on macOS and `-v` on Linux for RAM). Already fixed → drop it. No number → no win.
4. **Rank.** Show the table and stop. Wait for the user to pick rows.
5. **Fix.** One PR per picked win, each in its own worktree. Measure again with the same command.
6. **Report.** The table again, with PR links and real before/after.

## Table

Sort by win (high first), then risk (low first).

| # | Win | Evidence | Now | Expected | Time lost / 30 days | Win | Risk | Fix |
| - | --- | -------- | --- | -------- | ------------------- | --- | ---- | --- |

- Evidence = session date + how many times it happened.
- Risk: **low** scripts, docs, config · **medium** build or test setup · **high** app code or what CI checks.

## PRs

- First line of the description: the mode's label. Then problem, fix, before/after table, win and risk.
- Installed `/benchmark`, `/verify` or `/file-pr`? Use them to measure, check and open.

## Rules

- Never merge.
- Never paste raw session text in a PR. It can hold secrets, names and private paths. Describe the command and give the numbers.
- Never speed something up by checking less: no skipped tests, no loosened config.
- Max 3 agents at once, and one heavy command at a time while measuring. An audit about compute shouldn't use it all.
