---
name: verify
description: Mandatory gate before every commit and push. Runs the repo's own formatter, linter, compiler, typechecker and tests, and blocks the commit until all pass. Use on /verify, before any `git commit` or PR, or when the user asks to check, lint or verify code. Invoked as /verify [path | diff].
---

# Verify

The repo's tools are the rules, and this gate is mandatory. **No `git commit` or `git push` until every step is green on the exact tree being committed.** Any edit after a green run → rerun. A red or skipped step means no commit; "I'll fix it after" is not allowed.

## 1. Find the gate

Use the repo's own commands; never invent configs or install new linters.

| Look in                                                                    | For                                       |
| -------------------------------------------------------------------------- | ----------------------------------------- |
| `CLAUDE.md` · `AGENTS.md` · `CONTRIBUTING.md`                              | Stated rules and check commands           |
| `package.json` scripts · `Makefile` · `justfile` · `Taskfile` · `turbo.json` | `typecheck`, `lint`, `format`, `test`, `build` |
| `.github/workflows/*` · `.pre-commit-config.yaml` · `lefthook` · `husky`   | What CI and hooks actually run            |
| Configs: `tsconfig` · `eslint` · `biome` · `prettier` · `ruff` · `mypy` · `golangci` · `clippy` · `.editorconfig` | Tool + strictness |

No script → ecosystem default: `tsc --noEmit` · `cargo check` + `clippy -D warnings` · `go vet` + `go build` · `ruff check` + `mypy` · `swift build`.

## 2. Run, in order, before every commit

`format --check` → `lint` → `typecheck / compile` → `test` → `build`. Same flags as CI. Scope to changed files only if the tool supports it and CI does the same.

## 3. Fix

- Fix the cause, one error at a time from the first; later errors are often fallout.
- Rerun the failing step, then the whole gate. Loop until green; only then commit.
- Enforce it mechanically: if the repo has a `pre-commit` hook (husky, lefthook, pre-commit), it must run the gate and stay on. No hook → run the gate by hand before each commit and paste the green result.
- Write the code the rule wants, matching nearby code.

**Never** (unless the user says so):

| Escape hatch                                                                    |
| ------------------------------------------------------------------------------- |
| `eslint-disable`, `@ts-ignore`, `@ts-expect-error`, `# noqa`, `# type: ignore`, `#[allow]`, `//nolint` |
| `any`, `as unknown as`, non-null `!` to silence types                           |
| Editing lint / tsconfig / CI config to loosen a rule                            |
| Skipping, deleting or weakening tests; `--no-verify`; `|| true`                 |

Truly stuck (tool bug, upstream type) → narrowest suppression with a reason comment, listed in the report.

## 4. Report

Report before committing:

| Step | Command | Result |
| ---- | ------- | ------ |
| lint | `pnpm lint` | ✅ · ❌ (first error) · — not in repo |

Then: suppressions added (with reason) · rules that looked wrong (suggest, don't change).
