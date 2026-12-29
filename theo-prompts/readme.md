# Theo prompts

Four skills built from [Theo's prompt thread](https://x.com/theo/status/2136193752117252340), plus one config change to do first.

| Order | What | Use |
| ----- | ---- | --- |
| 1 | [keep-history.md](keep-history.md) | One-time config change, not a skill. Do it first: `history-wins` needs old sessions |
| 2 | [history-wins](history-wins) | `/history-wins [compute \| tools]` |
| 3 | [win-hunt](win-hunt) | `/win-hunt [perf \| cost] [gaslight]` |
| 4 | [slop-audit](slop-audit) | `/slop-audit [path]` |
| 5 | [ci-wins](ci-wins) | `/ci-wins [workflow]` |

## Install

```bash
npx skills@latest add chuchuwiiii/skills/theo-prompts
```

The path matters: installing from the repo root does not find these.

## Changed from the originals

| Original | Here |
| -------- | ---- |
| Opens PRs for everything it finds | Shows a ranked table, opens PRs for the rows you pick (`gaslight` skips this) |
| Merges easy wins itself | Never merges |
| Swarms of agents | 3 at a time by default |
| Theo's 10x hunt always gaslights | Off by default, add `gaslight` to turn it on |
