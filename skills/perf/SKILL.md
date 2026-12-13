---
name: perf
description: Make code measurably faster or lighter without guessing - set a target, build a repeatable benchmark, profile to find where the time or memory actually goes, change one thing at a time, and keep only changes the numbers support. Covers backend latency, database queries, frontend load and render, memory, and build or test speed. Use when something is slow, uses too much memory, costs too much to run, or before a launch with performance targets.
---

# Perf

Most slow code is slow in one place, and it is rarely the place you would guess. Measure, find it, fix it, measure again.

## 1. Set the target

Write down what "fast enough" means before changing anything: "p95 of `GET /orders` under 200 ms at 50 requests per second", "dashboard Largest Contentful Paint under 2.5 s on a mid-range phone", "test suite under 3 minutes". Without a target there is no point at which to stop.

## 2. Make it repeatable

Build a benchmark that reproduces the slow case with realistic data size, and run it three times to see the noise:

| Kind | Tool that usually fits |
|---|---|
| Function or module | the stack's bench tool: `pytest-benchmark`, `vitest bench`, `go test -bench`, `criterion` |
| HTTP endpoint | `k6`, `oha`, `hey` or `ab` against a local instance with production-like data |
| Database query | `EXPLAIN ANALYZE` (Postgres), `EXPLAIN` (MySQL), query logs with timings |
| Web page | Lighthouse or the browser's Performance panel, throttled to a mid-range phone |
| Build or tests | the runner's own timing report (`pytest --durations=20`, `vitest --reporter verbose`) |

Record the baseline numbers in the plan. If a run varies by more than about 10%, fix the noise (warm-up, fixed data, quiet machine) before trusting any comparison.

## 3. Profile, then read the profile

Use a sampling profiler on the benchmark (`py-spy`, `cProfile`, `node --cpu-prof`, `pprof`, `perf`, the browser's flame chart). Look for the widest frames you own. The usual culprits, in rough order of how often they turn out to be it:

1. **Queries**: N+1 loops, missing indexes, fetching whole tables, no pagination.
2. **I/O in a loop**: one network call or file read per item instead of a batch.
3. **Repeated work**: the same value computed or fetched many times; cache or hoist it.
4. **Wrong data structure**: list lookups in a loop (use a set or dict), repeated string concatenation.
5. **Too much sent to the browser**: large bundles, unoptimized images, render-blocking scripts, re-renders on every keystroke.
6. **Serialization**: large JSON payloads, deep copies.

## 4. Change one thing, measure, keep or revert

One change per measurement. Keep it only if the benchmark improves beyond the noise and tests still pass. A change that adds complexity for a 3% gain usually is not worth it; say so and revert. Caches need an invalidation story before they ship.

## 5. Guard it

Leave the benchmark in the repo in the project's style, and where the project has CI, add a budget check that fails on a large regression (bundle size limit, query count assertion in a test, a benchmark threshold with generous margin).

## Report

```
Target: <the goal>
Before -> after: <numbers, same benchmark, same machine>
Cause: <what the profile showed>
Changes: <each kept change and its gain>
Tried and reverted: <with numbers>
```
