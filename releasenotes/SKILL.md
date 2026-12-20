---
name: releasenotes
description: Create or update a changelog following Keep a Changelog 1.1.0 and SemVer. Use on /releasenotes, or when the user wants to update, write, start or release the changelog. Invoked as /releasenotes [release [version|major|minor|patch]|init|<PR|stack|issue|doc|text>].
---

<!-- Source: https://keepachangelog.com/en/1.1.0/ -->
<!-- Source: https://semver.org/spec/v2.0.0.html -->

# Changelog

Curated, user-facing notable changes per version. Not a git log dump.

## 1. Find the file

`git ls-files | grep -iE '(^|/)(changelog|changes|history|news|releases?)(\.md|\.markdown|\.txt)?$'`

- Found → update it, keep its style. Several → the one owning the changed files; unclear → ask.
- None → create `CHANGELOG.md` at root from the standard Keep a Changelog header.

## 2. Mode

| Input | Do |
|---|---|
| `/releasenotes` | Commits since last tag (`git log <tag>..HEAD --no-merges`) → `[Unreleased]` |
| `/releasenotes <refs>` | Only those refs, no log scan |
| `/releasenotes <text>` | Add that one entry |
| `/releasenotes release [version\|major\|minor\|patch]` | Bump (§5) + release |
| `/releasenotes init` | Create file, backfill from tags |

## 3. Read refs

| Ref | How |
|---|---|
| PR | `gh pr view <ref> --json title,body,files,closingIssuesReferences` + `gh pr diff`; read linked issue |
| Stack | Follow each PR's `baseRefName` down to default branch; read every layer; merge into few bullets |
| Issue | `gh issue view <ref> --comments` |
| GitLab / Jira / Linear | `glab` / tracker MCP; none → ask to paste |
| Doc | Only what shipped, never planned |

Unmerged PR → ask before adding. Never web-fetch private trackers.

## 4. Write

- Types, this order: Added, Changed, Deprecated, Removed, Fixed, Security. Omit empty.
- `feat`→Added · `fix`→Fixed · `ref/perf`→Changed if users notice · `!`/BREAKING→prefix **BREAKING:** · `chore/docs/test/ci`→skip · `revert`→drop entry.
- User impact, one line, many commits → one bullet. Skip noise. No duplicates.
- PR/issue entry ends with ref: `- Export as PDF ([#42](<url>))`.
- Each source read → hidden line under its bullet: `  <!-- Source: <url|path|tag..HEAD> -->`.
- Keep `[Unreleased]` on top, newest first, `YYYY-MM-DD`, compare links at bottom, `[YANKED]` never deleted.
- Unsure if notable or which type → ask.

## 5. Release (only on `release` or explicit "bump/cut")

Latest = top version heading → else latest tag → else `0.1.0`.

| Unreleased has | Bump |
|---|---|
| BREAKING / Removed | major |
| Added / Deprecated | minor |
| else | patch |

- `0.x`: breaking → minor, rest → patch. Lower parts reset.
- User named version/part → use it; flag mismatch once.
- Ask (suggestion first) if: maybe-breaking `Changed`, empty `[Unreleased]`, file vs tags disagree, prerelease, or named version not higher.
- Steps: `[Unreleased]` → `## [x.y.z] - <today>`, new empty `[Unreleased]` above, update compare links. Match tag style (`v1.2.0` vs `1.2.0`).

## 6. Finish

Edit the changelog only; never commit/tag/push unless asked. Reply: table (version · types · bullets added) + diff of changed section.
