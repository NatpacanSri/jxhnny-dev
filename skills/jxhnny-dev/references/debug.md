# Debug a failing flow

Start from the observed symptom, expected outcome, environment and smallest triggering sequence. Use available logs, source and tests before asking for missing evidence. Redact sensitive input. Follow the host's service controller for server logs and lifecycle.

1. Reproduce with the closest available safe input. Capture the first divergence, error or failing assertion. Identify a working comparison such as another role, input, revision or navigation path.
2. Trace UI event → draft/applied state → query key or request → response mapping → cache → render as relevant. Check route and feature flags, stale closures, retries, remounts and out-of-order completions. Distinguish the failing boundary from secondary errors.
3. Form competing explanations. Pick the cheapest observation that distinguishes them and vary one condition at a time. Use isolated fixtures for destructive or inaccessible flows. Record where the simulation differs. If blocked, report the strongest remaining hypothesis, evidence against it and the missing observation.
4. For diagnosis only, stop with the reproduction, root cause or uncertainty, file/line and smallest fix. For a requested repair follow [change.md](change.md). Address the first faulty assumption, remove temporary instrumentation and rerun the original case plus neighboring cases. Check behavior under retry or rapid interaction where relevant.

Report observed before/after behavior and remaining gaps. A successful build alone cannot demonstrate a runtime fix.
