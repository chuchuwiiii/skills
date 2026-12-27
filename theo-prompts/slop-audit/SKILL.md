---
name: slop-audit
description: Read-only audit of a codebase for AI-generated junk, such as pointless wrappers, dead legacy support, duplicate logic and tests that can't fail. Use on /slop-audit, or when asked to find slop, bloat or needless code. Invoked as /slop-audit [path].
---

<!-- Adapted from Theo's "SLOP AUDIT" prompt: https://x.com/theo/status/2136193752117252340 -->

# Slop Audit

Find code that can go. Change nothing.

## Flow

```
1 Catalog → 2 Read everything → 3 Defend → 4 Merge → 5 Report
```

1. **Catalog.** Start from the table below. Search the web for more real examples in this repo's languages and add them.
2. **Read everything.** Split the source and test files into batches, one agent per batch. Every file in full, no sampling. Skip generated and vendored files. Keep a checklist of files read.
3. **Defend.** A second agent gets each finding and tries to prove the code is needed. Imports aren't the only callers: check config, entry points, build scripts, dynamic loading, public exports, and anything others install or fork. Needed → drop it.
4. **Merge.** Join duplicates so each line counts once.
5. **Report.** Below. Then stop.

No path on a large repo → show file counts per area and rough batches first, and ask whether to do all of it.

## Catalog

| # | Slop | Looks like |
| - | ---- | ---------- |
| 1 | Test that can't fail | Asserts its own mock, or nothing |
| 2 | Empty wrapper | Function or component that only passes through |
| 3 | Echo comment | Repeats the code, or narrates the change |
| 4 | Unneeded legacy | Fallback or old format nobody uses |
| 5 | Impossible case | Null check on a type that can't be null |
| 6 | Copy-paste logic | Same rule written three times |
| 7 | Swallowed error | `catch` that hides the failure |
| 8 | One-use abstraction | Interface, factory or option with one caller and one value |
| 9 | Dead code | No caller, flag that never changes |
| 10 | Reinvented helper | The repo or an installed package already has it |

## Report

| Type | Findings | Lines that can go | Risk | Worst example |
| ---- | -------- | ----------------- | ---- | ------------- |

Then:
- **Findings:** `file:line` · type · lines · why it can go · risk.
- **Real bugs** found along the way, listed separately.
- **Coverage:** files read / total. Anything skipped, and why.
- **Next:** the safest group to delete first.

Risk: **low** nothing calls it · **medium** callers need edits · **high** public API, data or config others rely on.

## Rules

- Read-only: no edits, commits or PRs. Fixing is a separate request.
- Unsure if it's needed → list it as unsure, don't count its lines.
- Weird code with a reason (comment, linked issue, `fix:` commit) is not slop. Check `git log` / `git blame` first.
- Max 3 agents at once unless the user says more.
