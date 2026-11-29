<img src="assets/dither.png" width="480" alt="a betta fish, because why not" />

<a href="https://x.com/chuchuwiiii"><img src="assets/x.svg" width="20" alt="follow on X" /></a> [@chuchuwiiii](https://x.com/chuchuwiiii)

# Chuwii's Skills

### tidy

For agents that write a lot of code and leave a mess behind.

Knowing whether an agent is about to duplicate a function, misplace a file, or quietly grow a god file is hard to catch by hand. These skills give the agent a map of your codebase first, so it reuses what's there instead of reinventing it.

## Install

```bash
npx skills@latest add chuwong35122/skills
```

## Why use it?

**Agents don't know what already exists.** Without a knowledge map of the codebase, an agent will write second `formatCurrency` instead of importing it from your `utils` folder. This logic duplication rots your codebase in every agent session.

**tidy** creates up-to-date graph of your repo (files, symbols, and dependencies) that any agent can check before writing new code, and that surfaces cleanup opportunities (duplicates, dead code, god files).

## Reference

- **[tidy-map](archived/tidy/tidy-map)** (`/tidy-map`): Scans your repo and builds `.tidy/graph.json`, a compressed knowledge graph of every file. Renders it as an interactive graph in HTML, and grep-friendly markdown. Touches no source. Runs automatically after each git commit if hook is installed.
- **[tidy-find](archived/tidy/tidy-find)** (`/tidy-find`): Reads the graph and triages it into a ranked list of real findings: duplicate functions, code that should've been reused, misplaced modules, dead code, god files.
- **[tidy](archived/tidy/tidy)** (`/tidy <finding>`): Securely apply fixes (tidy-up your code) from `/tidy-find`.

Works on any language or framework. The graph knows about files, symbols, and edges, never syntax.

<img src="assets/tidy-graph.png" width="600" alt="knowledge graph generated from tidy skill" />

---

### exec-summary

For turning long docs, PRs and tickets into something a decision-maker reads in a minute.

**[exec-summary](exec-summary)** (`/exec-summary <file | url | PR/issue | text>`): Reads the source (documents, GitHub/GitLab PRs and issues, Jira/Linear tickets) and writes a ~200-word summary: problem, proposed solution(s), stakeholders, tradeoffs, next action, and sources. Facts from the source only, never invented. Gaps go in a **Note** instead of guesses.

---

### changelog

For keeping `CHANGELOG.md` readable by humans, not a git log dump.

**[changelog](changelog)** (`/changelog [release <version> | init | <PR · stack · issue · doc · text>]`): Follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/). Turns commits since the last tag, or the PRs, stacked PRs, issues and docs you point it at, into user-facing entries under `[Unreleased]` (Added, Changed, Deprecated, Removed, Fixed, Security), cuts releases with dates and compare links, and bumps the SemVer version on release.

---

### changelog-users

For telling users what's new, without the jargon.

**[changelog-users](changelog-users)** (`/changelog-users [release [version] | <PR · stack · issue · doc · text>]`): Writes short, plain-language release notes in `WHATS_NEW.md`, grouped as New, Better and Fixed, plus Heads up when users need to act. Translates your technical changelog when one exists. Skips specs, security details and implementation. Install alongside `changelog`.
