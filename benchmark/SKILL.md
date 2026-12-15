---
name: benchmark
description: "Before/after benchmark of a change as a table: web, iOS, backend, security, CPU/RAM. Use on /benchmark or when a change claims a perf, size, query or security win. Invoked as /benchmark [PR | branch | commits | metric]."
---

# Benchmark

Same machine, same input, before vs after. Numbers, not vibes.

## Flow

```
1 Pick domain + metrics → 2 Before (base worktree) → 3 After (branch) → 4 Compare → 5 Table
```

1. **Pick** the domain(s) below and the metrics the change claims to move, plus one guard metric it could break.
2. **Before.** Base commit in its own worktree (`git worktree add ../<repo>.worktrees/bench-base <base>`). Never the user's checkout.
3. **After.** The change's branch, same command, data, device and build mode.
4. **Compare.** Warm up once, then ≥ 5 runs each, alternating sides. Median, plus p95 for latency. Security scans run once (deterministic).
5. **Table.** Below. Remove the baseline worktree after.

Prefer the repo's own scripts (`bench`, `size-limit`, `analyze`, CI perf jobs) over the tools below.

## Web

| Metric                 | Tool                                                                 |
| ---------------------- | -------------------------------------------------------------------- |
| INP, LCP, CLS          | Playwright + `web-vitals` (scripted interaction) · Lighthouse (TBT as INP proxy) |
| Bundle / chunk size    | production build output · `source-map-explorer` · gzip + brotli      |
| Render / re-renders    | React Profiler · Chrome Performance trace                            |
| Build time             | `hyperfine` on the build command                                     |

## iOS

Physical iPhone only, Release build. No Simulator.

| Metric                 | Tool                                                                 |
| ---------------------- | -------------------------------------------------------------------- |
| Launch time            | XCTest `measure(metrics: [XCTApplicationLaunchMetric()])`            |
| Scroll hitches         | `XCTOSSignpostMetric.scrollingAndDecelerationMetric`                 |
| App size               | App Thinning Size Report (`xcodebuild -exportArchive`)               |
| Build time             | `hyperfine` on `xcodebuild` (clean + incremental)                    |

## Backend

| Metric                     | Tool                                                             |
| -------------------------- | ---------------------------------------------------------------- |
| Latency p50/p95/p99, RPS   | `oha` · `autocannon` · `k6`                                      |
| DB query                   | `EXPLAIN (ANALYZE, BUFFERS)` · rows scanned · queries per request |
| CPU hotspots               | `--cpu-prof` · `pprof` · `py-spy`                                |
| Cold start                 | `hyperfine` on process start → first healthy response            |
| Function / CLI             | `vitest bench` · `tinybench` · `go test -bench` · `hyperfine`    |

## Security

Counts, not timings. Lower is better.

| Metric                     | Tool                                                             |
| -------------------------- | ---------------------------------------------------------------- |
| Vulnerable deps (by severity) | `osv-scanner` · `npm audit` / `pnpm audit` · `pip-audit`      |
| Code findings              | `semgrep --config auto`                                          |
| Leaked secrets             | `gitleaks detect`                                                |
| Response headers, TLS      | `curl -sI` (CSP, HSTS, X-Frame-Options) · `testssl.sh`           |
| Dependency count           | lockfile package count                                           |
| Auth cost (e.g. hashing)   | `hyperfine` / bench: slower can be the goal, say so              |

## CPU / RAM (any domain)

Report peak and average, same workload both sides.

| Target         | Tool                                                                 |
| -------------- | -------------------------------------------------------------------- |
| Any process    | `/usr/bin/time -l` (peak RSS, CPU time) · `hyperfine` (user/sys)     |
| Web page       | Chrome Performance trace (CPU) · Memory tab heap snapshot · `performance.measureUserAgentSpecificMemory()` |
| iOS app        | `XCTCPUMetric`, `XCTMemoryMetric` · Instruments Allocations / Time Profiler |
| Server / API   | CPU % + RSS under load (`ps`, `docker stats`) while `oha` / `k6` runs |

## Rules

- Release / production builds. Same env, data and device both sides.
- Dedicated ports for servers; never kill active ones. Stop them after.
- Δ inside run-to-run noise (~5% spread or overlapping ranges) → write `(noise)` after it, not a win.
- Never invent or estimate a number. Can't measure → `—` and say why below the table.
- Lab INP is a proxy; say so.

## Table

One table per domain.

```md
| Metric                 | Before | After  | Δ            |
| ---------------------- | ------ | ------ | ------------ |
| INP (open menu)        | 280 ms | 120 ms | −57%         |
| `/dashboard` JS (gzip) | 412 kB | 298 kB | −28%         |
| Peak RAM (server)      | 310 MB | 220 MB | −29%         |
| Write `order` (guard)  | 4.1 ms | 4.3 ms | +5% (noise)  |
```

Under it, one line each: **Setup** (machine/device, runs, build mode, data), **Commands** (exact, rerunnable), **Commits** (before SHA → after SHA).
