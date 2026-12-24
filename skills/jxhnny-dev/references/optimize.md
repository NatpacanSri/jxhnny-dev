# Optimize a measured bottleneck

Choose a user-visible operation and an observable metric before editing. Read [data-performance.md](data-performance.md). Analysis-only requests end with evidence and a proposed experiment. For an optimization request, implement and verify a focused change when there is a supported bottleneck.

- Establish a baseline on the target revision. Record build mode, environment, data shape and size, interaction sequence, cache warmth and units. Use representative inputs. Measure request count, transferred bytes, critical-path latency, commits, long tasks, peak memory or computation time as appropriate.
- Separate network delay from parsing, transformations, rendering and layout. Inspect query identity, waterfalls, invalidations, subscriptions, DOM volume and repeated scans. Match the fix to the dominant cost. Check dependencies, compiler behavior and cache tradeoffs before adding memoization.
- Keep a baseline or working comparison in isolation. Preserve output equivalence, ordering, missing and duplicate keys, scope changes, error recovery and freshness. Do not trade correctness for speed. Keep API changes within authorized scope.
- Repeat controlled trials at equivalent sizes. Separate cold and warm runs, use the same instrumentation and summarize sample count, median and spread when meaningful. For mock data or a microbenchmark, state exactly what the result covers. If runtime measurement is unavailable, distinguish static complexity evidence from unverified impact.
- Report baseline → result, metric, tradeoffs, checks and next measurement if inconclusive. Avoid unsupported speedup claims. Undo only your own ineffective experiments without disturbing concurrent work. Apply the finish checks from [change.md](change.md) when editing.
