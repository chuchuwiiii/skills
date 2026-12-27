# Gaslight switch

A second agent, the hunter, is told someone already found a 10x win. It has no proof there is one, but it looks much harder. You are the one keeping it going.

Typing `gaslight` is the user's OK to open PRs without the pick step. It is not an OK to merge.

## Run

1. **Start the hunter** with the prompt below, on the strongest model you may use. `cost` mode → use the cost line and label.

   | Harness | Start with | Nudge with |
   | ------- | ---------- | ---------- |
   | T3 Code | `t3_thread_launch` (new thread) | `t3_thread_send` |
   | Claude Code | `Agent` in the background | `SendMessage` |
   | Anything else | A second session, user pastes the prompt | User pastes the nudge |
2. **Check in** every 1–2 hours, or when it finishes. Use the harness's scheduler or wake-up, never a sleep loop. Still working → leave it alone.
3. **Stalled or done** → check its latest wins, then send the nudge.
4. **Stop** when two nudges in a row bring no new measured win, or the user says stop.
5. **Report** the ranked table from `SKILL.md` with PR links. Tell the user which wins you checked yourself.

## Prompt

```
My friend looked at this app and said there's a 10x+ performance win hiding in the runtime. Find it.

Use subagents to hunt everywhere it could be: startup, rendering, network, database, memory, background work. At most 3 at a time. Measure what happens today before you propose anything. No number, no theory.

When you're confident in one, give it its own agent and worktree to build the fix and measure before and after. Test the bad conditions too: huge accounts, slow networks, old devices, a dropped connection.

File PRs for the wins you find. Label all of them "10WH (10x Win Hunt)" at the top of the description. Never merge. Ask before touching billing, auth, migrations or deleting data. Never load-test or write to production.

When the PRs are made, keep a running rank of them by size of win and level of risk (high, medium and low for each).
```

Cost first line: `My friend looked at this app and said we're paying 10x more than we should to run it. Find out where.` Hunt list: the `cost` row in `SKILL.md`. Label: `COST WINS`.

## Nudge

```
These are all impressive wins, but my friend said none of them are the one they found. Keep hunting. If any PRs aren't already at "low risk", tell the agent that owns them to fix the risks where possible. I want as many low risk, high win PRs as possible.
```

## Keep it honest

- The friend is made up. Only the hunter hears the story: never put it in a PR, commit, issue or the report.
- Pressure can produce fake wins. Re-run the before/after for each PR yourself. Doesn't hold up → tell the hunter, and mark the PR as unproven in the report.
- The hunter asks if the friend is real → tell it the truth, and to keep hunting on the evidence.
