# MAP

Build or patch `.tidy/graph.json`, then run the script. Read this file only when you're actually mapping.

## 0. Detect the stack

Every stack is in scope — any language, any framework, fullstack and polyglot repos included. Only four things vary: what to read, what to skip, what to grep, how to verify.

Glob the root (and each workspace dir) for manifest markers: `package.json` · `pyproject.toml` · `go.mod` · `Cargo.toml` · `pom.xml` · `build.gradle*` · `*.csproj` · `Gemfile` · `composer.json` · `Package.swift` · `pubspec.yaml` · `CMakeLists.txt` · `mix.exs`.

**Read `../tidy/languages.md` unless the repo is pure JS/TS** — it carries the per-ecosystem read/skip/grep/resolve/verify tables the rest of this file assumes. A repo with two manifests in two directories is one graph with two ecosystems, not two graphs.

## 1. Read project context — and only this

Do not open source at random. In order: **agent instructions** (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursorrules`, `.github/copilot-instructions.md`) → **root `README.md`** → **manifests** (deps and scripts sections only — the dep list is your library vocabulary) → **structure config only** (route tables, DI/container registration, supervision trees, module/alias resolution config, `docker-compose.yml`, migrations directory *listing*) → **the filetree**, honoring `.gitignore` and `.tidyignore`.

Per-ecosystem manifest and structure-config names: `../tidy/languages.md` §1. **Route tables, DI registrations and supervision trees outrank any source file** — they name the real entry points and the cross-boundary edges.

**Markdown rule:** only `README.md` and the agent instruction files. Every other `.md` — CHANGELOG, CONTRIBUTING, `docs/**`, ADRs — is skipped unless the user names it.

**Never read:**

| Category | Examples |
| --- | --- |
| Secrets | `.env*` — **the one exception is `.env.local`**, and from it take only *key names*, never values |
| Format/lint config | any — `.prettierrc*`, `.editorconfig`, `eslint.config.*`, `biome.json`, `ruff.toml`, `.flake8`, `.rubocop.yml`, `.golangci.yml`, `gofmt`/`rustfmt.toml`, `.clang-format`, `checkstyle.xml`, `.php-cs-fixer.php`, `analysis_options.yaml`, `.swiftformat`, `.editorconfig` |
| Lockfiles | any — `package-lock.json`, `pnpm-lock.yaml`, `poetry.lock`, `uv.lock`, `Cargo.lock`, `go.sum`, `Gemfile.lock`, `composer.lock`, `pubspec.lock`, `mix.lock` |
| Dependency trees | `node_modules`, `vendor`, `.venv`, `Pods`, `deps`, `third_party` |
| Build output | `dist`, `build`, `out`, `bin`, `obj`, `target`, `.next`, `.turbo`, `.gradle`, `_build`, `.dart_tool`, `DerivedData`, `__pycache__` |
| Generated code | `*.gen.*`, `*.d.ts`, `*.g.dart`, `*.freezed.dart`, `*_pb2.py`, `*.pb.go`, `*.g.cs`, protobuf/prisma/openapi/graphql clients, `__snapshots__` |
| Data blobs | `*.min.*`, i18n bundles, fixtures, seed data, CSV, JSON data dumps |
| Media bytes | never *open* an image, video, audio, font or PDF — but do **map** them as `kind: "asset"` nodes, see §6 |
| Tests & stories | `*.test.*`, `*.spec.*`, `*.stories.*`, `__tests__/`, `test_*.py`, `*_test.go`, `src/test/**`, `spec/`, `e2e/` |
| CI/meta | `.github/workflows`, `LICENSE`, `.gitattributes` |

Per-ecosystem specifics: `../tidy/languages.md` §2.

## 2. Cut the tree into features

A **feature** is a user-visible capability or bounded domain — not a folder, and **not a language**. Derive from, in preference order: routes/pages/screens → domain modules the project already names → API surface groupings → clusters of files that only import each other.

In a fullstack repo one feature spans the whole slice: `billing` owns the web page, the API handler, the service and the migration. Splitting `frontend` from `backend` recreates the folder-shaped features this rule exists to prevent.

Add a feature named **`shared`** for anything used by 3+ features (utils, ui primitives, db client, logger, auth middleware) — it may hold modules from more than one language. Highest-value nodes in the graph. Name features kebab-case, from domain language, not folder names.

## 3. Describe every file in caveman

One line per node. **Keywords, not sentences.** 4–10 comma-separated tokens answering *what would I need to know to decide whether to open this?*

```
lib/auth.ts                  → "better-auth config, session cookie, jwt, google provider"
intake-form.tsx              → "intake property, multi-step, rhf+zod, pdf upload"
internal/billing/invoice.go  → "build invoice, prorate, pdf render, writes db"
app/services/payout.rb       → "payout agent commission, stripe transfer, idempotent"
lib/app/auth/guard.ex        → "plug, verify session, halt 401, assigns current_user"
```

Earns a token: route/entry it serves · library it configures · domain nouns it owns · access control (`rbac: admin`) · side effects (`writes db`, `sends email`) · reusable shape (`multi-step`, `paginated`, `debounced`).

Does not: framework boilerplate ("React component", "Spring service", "Django view"), the language ("Go file" — `stack` already says so), restating the filename, line counts, quality opinions.

Never invent — mark inferred lines with a trailing `?`. The script rejects lines over 10 tokens; if a file needs more, that's a finding about the file.

## 4. Record symbols

Each internal file node gets a `symbols` list: **publicly visible** functions/classes only, each with a 3–8 token caveman line. Names come free from the same grep pass as edges — the per-language pattern is in `../tidy/languages.md` §3 (`export function` · `^def ` at col 0 · `^func [A-Z]` · `^pub fn` · `public class` · declarations in a `.h`). Derive the caveman line from the signature and only read the head when it's opaque.

Where a language has no visibility marker (Ruby, Dart, single-module Swift), take what a sibling file could plausibly call and skip obvious internals.

Symbols are what make duplicate detection possible — **no symbols, no `DUP`/`REUSE` findings.** They're optional in the schema, so old graphs stay valid and a scoped `/tidy` can backfill them feature by feature. When a full scan would be too expensive, record symbols for `shared` and high-degree nodes first.

## 5. Record edges — forward only

From a **single repo-wide search** of import/require/use/include statements, not file by file. `{from, to}` where `from` depends on `to`. Resolve each import string to a node id — alias config, module-path-to-directory, FQCN-mirrors-directory, header-pairs-with-source; the per-language rule is in `../tidy/languages.md` §4. Give external services and datastores their own nodes (`kind: "external"` / `"db"`).

**Cross-boundary edges matter most and no import grep finds them**: frontend → HTTP route → service → table, producer → queue → consumer, DI/autoload registration, constant references in a language without file-level imports. `../tidy/languages.md` §4 lists how to catch each. In a fullstack repo, spend tokens there before opening any source file.

For a compiled language, prefer the granularity the language uses: Go's node is usually the **package directory**, C++'s is the header+source pair.

**Never record reverse edges.** The script computes `used by`, shared detection, entry points, orphans, degrees and feature edges. Edges stay file-level — symbols don't get their own edges.

## 6. Assets — images, video, audio, fonts

Media ships to the user, weighs the most, and rots the quietest — an unreferenced 4 MB hero video is a finding no import graph would ever show. Map it. **Never open the bytes**: the line comes from the path, the extension, the size and the reference that points at it.

| In scope (`kind: "asset"`) | Still skipped |
| --- | --- |
| images — `png jpg webp avif svg gif ico` | fixtures, seed data, CSV, JSON data |
| video — `mp4 webm mov`; audio — `mp3 wav ogg` | i18n / locale bundles |
| fonts — `woff2 ttf otf` | `*.min.*`, source maps, build-output copies of assets |
| lottie / rive / 3d — `glb gltf`, lottie `.json` | anything already skipped as build output (`dist/`, `priv/static/`, `public/build/`) |
| shipped PDFs, favicons, og images, sprite sheets | generated thumbnails / responsive variants |

**One pass, no reads.** List the asset extensions with their sizes — `find . -type f \( -name '*.png' -o -name '*.mp4' -o ... \) -exec ls -lh {} +` (portable; skip the build-output dirs). That listing plus one basename grep is the whole asset layer.

**Granularity.** One node per asset that a human would name — logo, hero video, og image, brand font, anything over ~200 KB. Everything else rolls up per directory into a single node (`public/icons/`, `assets/flags/`) with the count in the caveman line. Cap the asset layer at roughly 40 nodes; past that, roll up harder.

**Caveman line** — same 10-token budget, same register:

```
public/hero.mp4          → "hero video, mp4 1080p, 4mb, autoplay muted"
public/og.png            → "og image, 1200x630, social preview"
assets/fonts/garamond/   → "eb garamond, woff2, 4 weights, self-hosted"
public/icons/            → "icon set, svg, 42 files, rolled up"
public/logo-old.png      → "old logo png, no reference found?"
```

Earns a token: role (`hero`, `og image`, `logo`, `placeholder`) · format + dimensions · weight when heavy · how it's referenced (`next/image`, `css url()`, `<video autoplay>`) · variants (`@2x, dark`). Does not: the extension twice, the filename restated, "image file".

**Edges point *at* assets, never out of them.** Grep the basename across source; add `{from: <referencing file>, to: <asset>}`. Framework asset manifests and non-import reference syntax (`url()`, `//go:embed`, `pubspec.yaml assets:`, `R.drawable.x`, `Assets.xcassets`, `{% static %}`) are in `../tidy/languages.md` §6 — most media is referenced by string, so an import grep alone finds none of it.

An asset never has `symbols` and is never an entry point. One with no incoming edge is either dead weight or referenced dynamically — say which you think it is with a trailing `?` and leave the deletion to a human.

## 7. API surface — routes

Every HTTP/RPC entry point is a `kind: "route"` node, whether the framework declares it by filename or by a registration table (`../tidy/languages.md` §7 has the per-ecosystem syntax). Pages and screens are routes too.

| Field | Put in it |
| --- | --- |
| `id` | the handler file, repo-relative |
| `api` | `POST /api/invoices` — method + path, verbatim. Several methods on one handler: `GET, POST /api/invoices`. RPC/GraphQL: `rpc Billing.CreateInvoice`, `mutation createInvoice` |
| `rbac` | `public` · `auth required` · `admin` · `service token`. Take it from the middleware/guard/decorator, not from a guess |
| `caveman` | what the handler *does* — validation, side effects, what it writes |

**One node per route, not per file.** When one file registers many routes, either split into `<file>@<METHOD /path>` ids or — for a CRUD cluster on one resource — keep one node and put the prefix in `api` (`GET, POST, PATCH /api/invoices/*`). Choose deliberately; don't let a 12-route file hide behind a single line.

Edges both ways matter: **caller → route** (grep the path string in the client — no import finds it) and **route → service / db / lib / env**. A route with no caller in the graph is either an external/public API or a dead endpoint — the generated `## API SURFACE` section makes both visible.

## 8. Libs — dependencies as nodes

The manifest's dep list is already read in §1. Turn it into nodes: `kind: "lib"`, `id` exactly as the manifest spells it (`date-fns`, `github.com/go-chi/chi/v5`, `org.springframework.boot:spring-boot-starter-web` — colons are illegal in ids, so use the artifact name alone), no `feature` (they cut across).

| Map | Skip |
| --- | --- |
| direct runtime deps | transitive deps — the lockfile is not a map |
| direct deps with no import found (caveman ends `no import found?`) | formatters, linters, build tooling, git hooks — never imported, all noise |
| the framework, the ORM, the SDKs, the util libs the code leans on | `@types/*` and type-only stubs |
| | test-only deps — tests aren't mapped, so they'd all read as unused |

```
stripe    → "payments sdk, checkout session, webhooks"
date-fns  → "date math, formatting, tz-safe"
lodash    → "utility fns, only 2 call sites?"
```

Edges: **importing file → lib**, from the same grep pass as §5 — a bare/external specifier resolves to a lib node instead of being dropped. What this buys, from `## LIBS` in the index: deps nothing imports, deps with a single call site, and two libs doing the same job. Cap around 30 nodes; a dep nothing imports still earns one, because that's the whole finding.

`features[].libs` stays as the human-readable summary per feature. The lib **nodes** are what carry the edges.

## 9. Config and env keys

Two kinds, one purpose — the wiring that no import graph shows.

**`kind: "config"`** — a file that shapes the system: route table, DI/container registration, `docker-compose.yml` services, module/alias resolution, deploy manifest, migrations config. Not formatter or lint config, ever. Edge from the config node to whatever it configures.

**`kind: "env"`** — one node per environment key. `id` is `ENV.<KEY>` (the prefix keeps them sorted and can't collide with a path).

| Rule | |
| --- | --- |
| **Key names only, never values.** | `.env.local` / `.env.example` give names; the readers come from a grep (`../tidy/languages.md` §7) |
| caveman = what it configures + scope + whether it's required | `"stripe secret, server only, required"` · `"api base url, client bundle, defaults localhost"` |
| mark client-exposed keys | `NEXT_PUBLIC_` · `VITE_` · `PUBLIC_` · `REACT_APP_` · `EXPO_PUBLIC_` prefixes ship to the browser — say `public` in the line |
| edges point **file → `ENV.KEY`** | one edge per reader |
| over ~40 keys, roll up by prefix | `ENV.AWS_*` as one node |

What the `## ENV` section then answers: keys read but never declared, keys declared but never read, and a secret-shaped key read from a client-side file — the one finding here worth raising immediately.

## 10. Build and report

```bash
python3 ../tidy/scripts/tidy_graph.py build --root <repo root>   # write html + markdown
python3 ../tidy/scripts/tidy_graph.py check --root <repo root>   # validate, write nothing
```

Standard library only. **Fix everything it reports** and re-run until clean. Then summarize: features, files, shared modules, orphans, anything suspicious. Point the user at `.tidy/index.html`.

---

## Schema

The validator enforces the rules, so this is the working subset — the full key tables are in `../tidy/graph-format.md` if a validator message isn't enough.

```json
{
  "repo": "chuwii-real-estate",
  "updated": "2026-07-27",
  "stack": "next 15, typescript, postgres/prisma, better-auth",

  "features": [
    { "name": "auth", "route": "/login, /signup", "rbac": "public", "libs": ["better-auth"] },
    { "name": "shared", "libs": ["date-fns", "zod"] }
  ],

  "nodes": [
    { "id": "app/login/page.tsx", "feature": "auth", "kind": "route",
      "caveman": "/login, dialog, email+password, google btn, redirect /dash" },
    { "id": "utils/format.ts", "feature": "shared", "kind": "file",
      "caveman": "format number, format date, currency THB, phone mask",
      "symbols": [
        { "name": "formatTHB",  "caveman": "format number, currency THB, 2dp" },
        { "name": "formatDate", "caveman": "format date, dd/mm/yyyy, th locale" }
      ] },
    { "id": "better-auth", "kind": "external",
      "caveman": "auth provider, oauth google, session jwt" },
    { "id": "public/hero.mp4", "feature": "auth", "kind": "asset",
      "caveman": "login bg video, mp4 720p, 2mb, muted loop" },
    { "id": "app/api/login/route.ts", "feature": "auth", "kind": "route",
      "api": "POST /api/login", "rbac": "public",
      "caveman": "verify password, set session cookie, rate limited" },
    { "id": "better-auth-cli", "kind": "lib", "caveman": "auth sdk, session helpers" },
    { "id": "ENV.AUTH_SECRET", "kind": "env",
      "caveman": "session signing key, server only, required" }
  ],

  "edges": [
    { "from": "app/login/page.tsx", "to": "utils/format.ts" },
    { "from": "app/login/page.tsx", "to": "app/api/login/route.ts", "label": "on submit" }
  ]
}
```

Required: `repo`, `updated`, `stack`, `features`, `nodes`, `edges`. Node `id` is the repo-relative path (a short stable name for services), `caveman` is **max 10 tokens**, symbol `caveman` is **max 8**. `kind` ∈ `file` (default) · `route` · `db` · `external` · `job` · `config` · `asset` · `lib` · `env`. A route may also carry `api` (`"POST /api/invoices"`) and `rbac`. `feature` must match a declared one; omit it for externals. Both edge endpoints must exist as nodes; self-loops are rejected.

The example above is JS/TS-shaped; nothing in the schema is. A fullstack feature mixes languages freely, and the interesting edges are the ones that cross:

```json
{ "name": "billing", "route": "/billing, POST /api/invoices", "libs": ["stripe", "sqlc"] }
```
```json
{ "id": "internal/billing/invoice.go", "feature": "billing", "kind": "file",
  "caveman": "build invoice, prorate, pdf render, writes db" }
{ "id": "postgres", "kind": "db", "caveman": "invoices, line_items, payments" }
```
```json
{ "from": "app/billing/page.tsx", "to": "internal/api/invoice_handler.go", "label": "POST /api/invoices" }
{ "from": "internal/billing/invoice.go", "to": "postgres", "label": "writes invoices" }
```

`stack` carries the languages, so no node needs to repeat them.

## Token Budget

A full scan is the most expensive thing here. Reading a whole file is the **last** resort.

1. **Grep before reading.** One repo-wide pass for imports/exports/routes/access-control markers yields nearly the whole graph for a fraction of the tokens.
2. **Heads, not wholes.** The first ~60 lines carry everything a caveman line needs.
3. **Sample and generalize.** 20 files sharing a shape — read 2–3, infer the rest, mark inferred lines `?`, spot-check one at the end.
4. **Skip the long tail.** Files under ~10 lines get a line from the grep pass. Roll up `locales/`, `icons/`, `migrations/`, generated clients and protobuf output into a single node each.
5. **Never quote code.** The graph holds descriptions. Don't echo file contents back into the conversation.
6. **Let the script do the bookkeeping.** Everything it computes is free.
7. **Do the cheap layers first.** Libs, env keys and assets cost one manifest read and one grep each, and they answer questions no source read would. Spend there before opening a file.
8. **Prefer incremental.** Check `stale.txt` first. Full rebuilds are once per repo, not once per session.
9. **Budget out loud.** Over ~500 files, say the scan is big and offer to scope it. Don't silently burn a context window.

## Incremental Updates

When `stale.txt` has content: read only those paths → patch their nodes, symbols and **outgoing** edges in `graph.json`, add new files, drop deleted ones → re-run `build` → bump `updated`, empty `stale.txt`. Don't rewrite untouched nodes; keep the diff small.

## Running as a Post Hook

**MAP is the only hooked phase.** FIND opines and FIX edits source; both stay invocation-only, never wired to a commit. Hook scripts live here, in `hooks/`.

Install with `../install.sh --hook`, which copies both into the target repo's `.tidy/hooks/` and appends them to git `post-commit` (works for any agent and for humans):

| Script | Calls an LLM | Does |
| --- | --- | --- |
| `tidy-stale.sh` | no | Appends changed paths to `.tidy/stale.txt`. Fast, free, always runs. |
| `tidy-automap.sh` | yes, detached | Launches headless `claude -p "/tidy-map"` with `nohup ... &` so the commit returns immediately. Only fires if `.tidy/graph.json` already exists and `claude` is on PATH; logs to `.tidy/hooks/automap.log`. |

Layered on purpose: if `claude` is missing or the background run fails, `stale.txt` is still correct and the next interactive `/tidy-map` picks it up.

Optional **harness stop hook**, so uncommitted work is tracked too. Claude Code, in `.claude/settings.json`:

```json
{ "hooks": { "Stop": [ { "hooks": [{ "type": "command", "command": ".tidy/hooks/tidy-stale.sh" }] } ] } }
```

Other harnesses: point their post-turn hook at the same `.tidy/hooks/tidy-stale.sh`. Wire only `tidy-stale.sh` here — an automap on every turn would remap mid-task. Both scripts are plain POSIX shell, take no arguments, and always exit 0.

## Mistakes

- **Authoring reverse edges.** `used by` is computed.
- **Reading every markdown file.** `README.md` + agent instruction files only.
- **Opening files the grep pass already answered.**
- **Touching `.env*` or formatter configs.** Only `.env.local`, only key names.
- **Prose instead of caveman.** "This file handles authentication using better-auth" costs 3× "better-auth config, session, jwt" and says less.
- **Folder-shaped features.** `components/` is not a feature. `/login` is.
- **Language-shaped features.** `frontend` and `backend` are not features either. One feature owns its whole vertical slice.
- **Assuming JS/TS.** Detect the stack first; read `../tidy/languages.md` when it isn't JS/TS.
- **Stopping at import statements.** In a fullstack repo the HTTP, queue and DI edges are the ones worth having.
- **Reading asset bytes.** Map media from the `find` listing and the reference grep. Opening a PNG buys nothing.
- **One node per icon.** 42 SVGs in one folder are one rolled-up node, not 42.
- **Mapping transitive deps.** Direct manifest entries only — the lockfile is not a map.
- **Recording an env value.** Names only, always. Values never enter the graph.
- **One route node for a file that registers twelve.** Split it or say `\*` in `api`; don't let the count vanish.
- **Mapping generated code.** Protobuf/ORM/OpenAPI output is one rolled-up node — edge from the caller to the real service instead.
