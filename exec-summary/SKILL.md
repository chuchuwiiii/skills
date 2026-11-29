---
name: exec-summary
description: Decision-focused executive summary of a document (proposal, plan, status report, PRD, RFC, post-mortem) or a PR, issue or ticket (GitHub, GitLab, Jira, Linear). Use on /exec-summary, or when asked to summarize "for leadership", "for a sponsor", "for a non-technical reader". Invoked as /exec-summary [file|url|PR/issue ref|text].
---

<!-- Source: https://instituteprojectmanagement.com/blog/how-to-write-an-executive-summary/ -->

# Exec Summary

Summary a decision-maker acts on without reading the source. Not an intro or changelog.

## Read the source

| Source        | How                                                             |
| ------------- | --------------------------------------------------------------- |
| File / URL    | Read it all                                                     |
| GitHub        | `gh pr view <ref> --comments` + `gh pr diff` · `gh issue view <ref> --comments` |
| GitLab        | `glab mr view` + `glab mr diff` · `glab issue view`             |
| Jira / Linear | Tracker MCP or CLI. None → ask user to paste                    |
| Nothing given | Ask. Never write from thin air                                  |

- PR → also read the linked issue (the "why").
- Never web-fetch private tracker URLs.
- Reader or ask unclear → ask once.

## Rules

- Only facts from the source. Missing → **Note**. Never invent numbers, causes, solutions or test results.
- Write impact, not code: "adds retry to `PaymentClient`" → "failed payments retry automatically".
- Every line one short sentence or bullet. Whole thing ≈150–250 words.
- Post or write it anywhere only when asked.

## Output

```md
**Problem / Issue:** <what's wrong, who's hit, how badly>

**Proposed solution:** <table, when 2+ solutions>

| Solution | What | Cost / effort | Recommended |
| -------- | ---- | ------------- | ----------- |
| A        | …    | …             | ✅           |

**Stakeholders:** <decides · affected · builds>

- **Solution A**
  - Tradeoffs: …
  - Benefits: …

**Next action:** <who does what, by when>

**Note:** <gaps, assumptions, open questions, or "None">

**Sources:**
- <each link / file / ticket actually read>
```

- ✅ only if the source recommends one.
- Tradeoffs and benefits: ≤ 2 bullets each, one block per solution.
- **1 solution:** no table, no "A" label. Write `**Solution:** <1 sentence>`, then under Stakeholders a single `- **Tradeoffs:** …` / `- **Benefits:** …` pair.

Sample: [examples.md](examples.md).
