# AGENTS.md

This file provides guidance to Codex (Codex.ai/code) when working with code in this repository.

## What this repo is

A collection of agent skills. Currently one system, `tidy`, split across three sibling skill directories that share one graph: `tidy-map/` (builds it), `tidy-find/` (triages it into findings), `tidy/` (applies a fix — and hosts the shared engine all three use). Each is a cross-tool `SKILL.md` skill (Codex, Codex, Gemini CLI, Cursor all load it), independently discoverable but meant to be installed together.

This repo contains **no application code, no package manifest, no test suite, and no build step**. The deliverable is markdown instructions plus one stdlib-only Python script.

## Commands

The only executable code is `tidy/scripts/tidy_graph.py` (Python 3, standard library only — no venv, no pip). Run it against a *target* repo, not this one:

```bash
python3 tidy/scripts/tidy_graph.py check --root /path/to/target   # validate graph.json, exit 1 on error
python3 tidy/scripts/tidy_graph.py build --root /path/to/target   # write index.html + contexts.md + features/*.md
python3 tidy/scripts/tidy_graph.py find  --root /path/to/target   # write candidates.json
```

`tidy-map/map.md` and `tidy-find/find.md` invoke the same script via `../tidy/scripts/tidy_graph.py` — it lives in one place only.

`--root` defaults to cwd. `check` is the fastest way to smoke-test a script change: point it at a repo with a `.tidy/graph.json` and confirm the validator behaves.

Install all three skills into harness directories:

```bash
./tidy/install.sh --user --link --no-hook          # non-interactive, installs tidy + tidy-map + tidy-find
./tidy/install.sh --hook                           # only wire the post-commit hook into the current repo
```

## Architecture of the `tidy` skill set

**Three sibling skills, not one skill with subcommands.** `tidy-map` (`/tidy-map`), `tidy-find` (`/tidy-find`) and `tidy` (`/tidy <finding>`) are separately discoverable so their descriptions can be specific — a harness picking a skill from a one-line description needs "builds the graph" and "applies a fix" to read differently, which a single shared description across three phases couldn't do. A skill directory's name **is** its slash command (`install.sh`'s `dest="$dir/$SKILL_NAME"`), so this is a directory-level decision, not a routing-logic one.

**One engine, one home.** `tidy_graph.py`, `languages.md` and `graph-format.md` live only in `tidy/` — `tidy-map` and `tidy-find` reference them by relative path (`../tidy/...`). This only works because the three directories are always installed as siblings; `install.sh` enforces that by installing all three together. Never duplicate these files into the other two directories.

**Progressive disclosure is still the design constraint**, now per-skill: each `SKILL.md` is a short router pointing at its one phase file (`map.md` / `find.md` / `fix.md`), plus `languages.md` and `graph-format.md` as reference, read only when needed.

**Language-agnostic by construction.** The graph format, the phases and the script know about files, symbols and edges, never syntax — one graph covers a fullstack, polyglot repo, and features span its languages. Everything that *is* per-ecosystem lives in one file, `languages.md`: §0 detect, §1 read, §2 skip, §3 grep, §4 resolve import→node id, §5 the FIX verification gate. It is a second file loaded alongside `map.md`/`fix.md` when the repo isn't pure JS/TS. Per-language detail belongs there, not in the phase files — `map.md` points at a section instead of listing ecosystems inline.

**One source of truth, everything else derived.** The agent authors exactly two files in a target repo — `.tidy/graph.json` and `.tidy/findings.md`. The script computes reverse edges (`← used by`), degree, shared-module detection, entry points, orphans, feature-level edges, and all rendering. Any change that lets the agent hand-author derived data reintroduces the drift the format exists to eliminate.

**Three phases, one graph:** MAP (`/tidy-map`, writes graph.json, touches no source) → FIND (`/tidy-find`, deterministic set maths over graph.json only, writes noisy `candidates.json` leads) → FIX (`/tidy <ID|type|all|free text>`, the only phase that edits source, gated by the target repo's own typecheck/lint/test and reverting on red). FIX resolves whatever input it's given to specific finding(s) in `findings.md` before touching anything — an exact ID, every open finding of a type, `all` eligible ones, or a free-text description matched against the file; ambiguous free text stops and asks rather than guessing.

**Candidates vs. findings** is a load-bearing distinction. `find` thresholds (`SIMILARITY`, `SHARED_THRESHOLD`, `GOD_USES`, `GOD_SYMBOLS`, top of the script) are deliberately loose because a strict pass reports nothing; the agent is the filter. `fix` reads only the triaged `findings.md`, never `candidates.json`.

### `tidy_graph.py` pipeline

`load` → `validate` (returns problem strings; `check` exits 1, `build` warns and proceeds) → `derive` (builds the enriched model: reverse edges, degrees, shared flags, orphans) → then one of `write_markdown` + `write_html`, or `write_candidates`.

`build` also calls `load_candidates`/`attach_candidates`, so if `find` has run the rendered graph shows finding badges and filters. A finding label with zero hits renders *disabled* rather than absent — "none found" must stay visibly distinct from "never looked".

The generated `index.html` is fully self-contained: graph data embedded, force simulation and canvas rendering inline in the `HTML` template string near the end of the script. **No CDN, no network, no dependencies** — it must open from disk with a double-click. Encoding intentionally does not rely on hue: shape carries `kind`, size carries degree, a double ring marks shared, and every node is labeled.

### Staleness

**MAP is the only hookable phase, and the hook scripts live in `tidy-map/hooks/`.** MAP touches no source, so running it unattended after every commit is safe. FIND writes opinions and FIX edits source under a verification gate — both are invocation-only (`/tidy-find`, `/tidy <input>`) and must never be wired to a git hook or a harness hook. `install.sh --hook` only ever installs the two scripts below, and never the FIND/FIX phases; keep it that way.

`tidy-map/hooks/tidy-stale.sh` is POSIX shell, takes no arguments, and **always exits 0** — it runs from a git `post-commit` hook and optionally a harness Stop hook, so it must never block a commit or an agent turn. It never calls an LLM; it only appends changed paths to `.tidy/stale.txt`, which the next `/tidy-map` consumes for an incremental update.

`tidy-map/hooks/tidy-automap.sh` is the LLM-calling counterpart, also POSIX shell, no arguments, always exits 0. Installed alongside `tidy-stale.sh` in the same `post-commit` hook, it launches a headless `Codex -p "/tidy-map"` **detached in the background** (`nohup ... &`, then the hook returns immediately) so the commit is never blocked waiting on it. It only fires if `.tidy/graph.json` already exists (first mapping stays a deliberate, interactive `/tidy-map`) and the `Codex` CLI is on PATH; it no-ops silently otherwise. Output/errors land in `.tidy/hooks/automap.log`, not the terminal. If it fails or `Codex` isn't installed, `tidy-stale.sh`'s `stale.txt` is still there as the fallback for the next interactive `/tidy-map`.

## Conventions when editing this repo

- **Caveman prose.** The skill's own docs are written the way it asks agents to write graph nodes: dense, table-heavy, no filler. Match that register.
- Token caps are enforced by the validator, not by convention: node `caveman` ≤ 10 tokens, symbol `caveman` ≤ 8. Changing a cap means changing `MAX_NODE_TOKENS` / `MAX_SYMBOL_TOKENS` *and* the schema docs in both `map.md` and `graph-format.md`.
- The script must stay standard-library-only. That constraint is stated in three places (script docstring, `map.md`, `graph-format.md`) — keep them consistent.
- Schema facts are documented twice on purpose: the working subset in `map.md` (what a mapping agent reads) and the full key tables in `graph-format.md`. Update both.
- **Never hardcode a language in the phase files or the script.** Adding support for an ecosystem means adding a row to each `languages.md` table, not a branch anywhere else. If a change can't be expressed as a `languages.md` row, it probably doesn't belong.
- Node ids may not contain `:` — the validator enforces it, because `find` writes `path:symbol` refs and `node_of` splits them on the first colon. `norm_name` strips `::`/`.`/`->`/`#` qualifiers so Go methods and C++/Elixir qualified names compare as bare names.
