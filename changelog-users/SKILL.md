---
name: changelog-users
description: Write or update short, plain-language release notes for non-technical users (what's new, what's better, what's fixed). Use on /changelog-users, or when the user wants user-facing release notes, a "what's new" page or app store notes. Invoked as /changelog-users [release [version]|<PR|stack|issue|doc|text>].
---

# Changelog for users

What a non-technical user would notice. Short, friendly, no jargon.

## 1. Find the file

`git ls-files | grep -iE '(^|/)(whats[-_]?new|release[-_]?notes|updates)(\.md|\.markdown|\.txt)?$'`

- Found → update it, keep its style.
- None → create `WHATS_NEW.md` at root.

## 2. Gather

- Technical changelog exists (`CHANGELOG.md` etc.) → translate its version/`[Unreleased]` first.
- Else gather and read refs exactly like `../changelog/SKILL.md` §2–3.
- Version and release rules: same as `../changelog/SKILL.md` §5. No version yet → `Upcoming`.

## 3. Write

```md
## 1.5.0 · November 29, 2026

**New**
- Notes can be saved as a PDF.

**Better**
- Search is faster.

**Fixed**
- Signing in on Safari works again.

**Heads up**
- Signing in again is required after updating.
  <!-- Source: https://github.com/<owner>/<repo>/pull/42 -->
```

- Groups: New, Better, Fixed. Omit empty. **Heads up** only when the user must do something.
- ≤ 5 bullets per version, ≤ 12 words each. Pick what matters most; drop the rest.
- Describe the outcome in general wording. No "you/your/we": "Notes can be saved as a PDF", not "You can save your notes" or "Added PDF export".
- No tech words: no API, endpoint, refactor, cache, dependency, migration, version numbers of libs, file names, code.
- Skip: security details, specs, performance internals, dev tooling, refactors, tests, docs.
- Security fix → at most "Improved account safety." Never describe the hole.
- No PR/issue links visible; keep hidden `<!-- Source: … -->` under the bullet.
- Newest on top. Friendly date (`November 29, 2026`).
- Unsure if a user would notice → leave it out.

## 4. Finish

Edit the notes file only; never commit/tag/push unless asked. Reply with the new section.
