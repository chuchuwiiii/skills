<img src="assets/dither.png" width="480" alt="a betta fish, because why not" />

<a href="https://x.com/chuchuwiiii"><img src="assets/x.svg" width="20" alt="follow on X" /></a> [@chuchuwiiii](https://x.com/chuchuwiiii)

# Chuwii's Skills

## Install

```bash
npx skills@latest add chuwong35122/skills
```

### Dependencies

Some skills call other skills. Install the ones you use.

| Skill                                         | Needs                                                    | Install                                                                               |
| --------------------------------------------- | -------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| `cook-it`                                     | `cull-worktrees`, `to-stack-pr`, `benchmark`, `babysit-pr`, `verify` | this repo                                                                           |
|                                               | `grill-with-docs`                                        | `npx skills@latest add mattpocock/skills --skill grill-with-docs`                     |
|                                               | `karpathy-guidelines`                                    | `npx skills@latest add multica-ai/andrej-karpathy-skills --skill karpathy-guidelines` |
| `to-stack-pr`                                 | `cook-it` (per-layer steps), `babysit-pr`                | this repo                                                                             |
|                                               | `file-pr`                                                | `npx skills@latest add t3dotgg/tstack --skill file-pr`                                |
| `releasenotes-user`                           | `releasenotes` (optional, translates its output)         | this repo                                                                             |
| `history-wins`, `win-hunt`, `ci-wins`         | `benchmark`, `verify`, `babysit-pr` (optional)           | this repo                                                                             |
|                                               | `file-pr` (optional)                                     | `npx skills@latest add t3dotgg/tstack --skill file-pr`                                |
| `cull-worktrees`, `releasenotes`, `exec-summary`, `slop-audit` | none, only [`gh`](https://cli.github.com) for PR lookups | —                                                                                     |

---

### exec-summary

For turning long docs, PRs and tickets into something a decision-maker reads in a minute.

**[exec-summary](exec-summary)** (`/exec-summary <file | url | PR/issue | text>`): Reads the source (documents, GitHub/GitLab PRs and issues, Jira/Linear tickets) and writes a ~200-word summary: problem, proposed solution(s), stakeholders, tradeoffs, next action, and sources. Facts from the source only, never invented. Gaps go in a **Note** instead of guesses.

---

### cook-it

Let your agent do your job precisely while you're sitting in the chair.

**[cook-it](cook-it)** (`/cook-it <issue | PR | task>`): Hand off an issue or PR while you half-watch. Writes a failing test first, implements by reusing existing code, proves it (screenshots before/after for UI), gets one review, opens a PR that mentions the issue with a Before/After table, then babysits CI until it's ready. Asks for missing input first (bug: screen + repro + expected result · feature: where, what, look, acceptance criteria · removal: tests and dependents go too). Never merges; you do.

---

### verify

Your linter already knows the rules. Nothing gets committed until it passes.

**[verify](verify)** (`/verify [path | diff]`): A mandatory gate before every commit and push. Finds the repo's own gate (CLAUDE.md, package scripts, CI workflows, hooks, configs), runs format → lint → typecheck/compile → test → build with CI's flags, and fixes failures at the cause until green. Bans escape hatches: `eslint-disable`, `@ts-ignore`, `any`, loosening configs, skipping tests, `--no-verify`. Blocks the commit until everything is green. `cook-it` runs it before every commit.

---

### babysit-pr

CI is slow. You don't need to stare at it.

**[babysit-pr](babysit-pr)** (`/babysit-pr <PR>`): Watches a PR's checks and reviews, fixes real failures and findings, dismisses false positives with a reason, and rebases when BEHIND. Each wait times out after 5 minutes, then it reports ✅ ready, ⏳ pending or ⛔ blocked. Never merges. `cook-it` calls it after opening the PR.

---

### cull-worktrees

Merged PRs leave worktrees behind. This cleans them up.

**[cull-worktrees](cull-worktrees)** (`/cull-worktrees [repo | PR | worktree]`): Finds worktrees whose PRs are merged and removes them along with their local branches. Skips anything with uncommitted or unpushed work, open, closed or missing PRs, and never uses `--force`. `cook-it` runs it at the start of each run and after a merge.

---

### to-stack-pr

Big PRs don't get reviewed. Small stacked ones do.

**[to-stack-pr](to-stack-pr)** (`/to-stack-pr <issue | PR | branch | task>`): Slices a large feature into 2–5 stacked PRs (schema → logic → API → UI → cleanup), each building and passing tests on its own. Builds new work layer by layer, or splits an existing PR without touching it. Every PR carries a stack table, and lower-layer fixes restack the rest with `git rebase --update-refs`. `cook-it` calls it when a task is too big for one PR.

---

### benchmark

"It's faster" isn't proof. A table is.

**[benchmark](benchmark)** (`/benchmark [PR | branch | commits | metric]`): Measures before vs after on the same machine, device and data, across **web** (INP, LCP, chunk sizes), **iOS** (launch, hitches, memory, app size), **backend** (p95 latency, RPS, `EXPLAIN ANALYZE`) and **security** (vulnerable deps, semgrep findings, secrets, headers), plus CPU / RAM for any of them. Runs each side ≥ 5 times, reports medians in one Metric / Before / After / Δ table per domain, and marks small deltas as noise instead of wins. `cook-it` calls it for perf, size, query or security changes.

---

### releasenotes

For keeping `CHANGELOG.md` readable by humans, not a git log dump.

**[releasenotes](releasenotes)** (`/releasenotes [release <version> | init | <PR · stack · issue · doc · text>]`): Follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/). Turns commits since the last tag, or the PRs, stacked PRs, issues and docs you point it at, into user-facing entries under `[Unreleased]` (Added, Changed, Deprecated, Removed, Fixed, Security), cuts releases with dates and compare links, and bumps the SemVer version on release.

---

### releasenotes-user

For telling users what's new, without the jargon.

**[releasenotes-user](releasenotes-user)** (`/releasenotes-user [release [version] | <PR · stack · issue · doc · text>]`): Writes short, plain-language release notes in `WHATS_NEW.md`, grouped as New, Better and Fixed, plus Heads up when users need to act. Translates your technical changelog when one exists. Skips specs, security details and implementation. Asks each run whether to show GitHub issues and PRs; if so, adds their before/after screenshots. Install alongside `releasenotes`.

---

### theo-prompts

Theo's prompts for spending leftover agent limits, as skills that ask before they act.

**[theo-prompts](theo-prompts)**: Four skills from [this thread](https://x.com/theo/status/2136193752117252340), installed separately:

```bash
npx skills@latest add chuchuwiiii/skills/theo-prompts
```

- **[history-wins](theo-prompts/history-wins)** (`/history-wins [compute | tools]`): Reads your past agent sessions to find what ate CPU and RAM or kept agents waiting.
- **[win-hunt](theo-prompts/win-hunt)** (`/win-hunt [perf | cost] [gaslight]`): Hunts for big speed or cost wins. Add `gaslight` to tell a second agent a 10x win exists and keep it hunting.
- **[slop-audit](theo-prompts/slop-audit)** (`/slop-audit [path]`): Finds AI-generated junk that can go. Read-only.
- **[ci-wins](theo-prompts/ci-wins)** (`/ci-wins [workflow]`): Makes CI faster and cheaper without checking less.

Start with [keep-history.md](theo-prompts/keep-history.md), a one-time config change that stops agents deleting old sessions.
