# Review and re-review

Minimize round trips without reducing scope. For small Standard reviews aim for 8–12 model calls when feasible. Treat this as a planning guide, never a cutoff. Within each tool call batch independent reads, then use already-resolved values for dependent operations. Return only decisive evidence. Avoid separate calls for polling, rediscovery, log dumps and cleanup.

1. Establish context, identity, applicable rules, latest history, known refs and tool availability together. Read review and report guidance together.
2. Include practice in the first review, even when bugs are confirmed. Check ownership, unnecessary splitting, type contracts and state/render complexity. Give concrete improvements separately from regressions. Inspect the patch, callers, dependency compatibility, build scripts and test entry points. Use an existing trusted scenario when possible.
3. Run independent checks together. While they run, inspect the outstanding code paths. Wait long enough for normal completion instead of polling every few seconds. Gather the browser matrix in one script with independent pages, consolidated output and automatic cleanup. Test a baseline for suspected regressions. Follow up only on missing or contradictory evidence.
4. For live reviews recheck base and head before reporting. If either moved, revisit affected contracts, callers and tests before carrying a verdict forward, even with an unchanged head. If unavailable, qualify the verdict by the reviewed SHAs and name the gap. Compare reports on matching revisions or inspect the delta before calling a difference a miss. Write the paired report once.

For multi-PR work only, check whether a change in one PR breaks another’s assumptions about a shared contract, even across different files. Where they interact, trace a consumer against the combined result in the intended merge order. A clean Git merge alone cannot establish compatibility. Separate integration-only risks from individual PR defects.

## Large Standard reviews

For very large committed changes start with `review.py --base BASE --head HEAD --summary` (or --merge instead of --base). This counts all files but lists only the top 12 directories by churn. Use scoped --path, full inventory or file windows for coverage. Never infer coverage from the summary. Keep inventories and full logs local. Read focused ranges once and list coverage gaps explicitly. Aim for 10–14 calls when the work permits. In one initial batch combine history, repo identity, merge metadata, script compatibility and the file inventory. For GitHub with verified origin, `review.py --merge MERGE --head HEAD --pr NUMBER --branch TARGET --overview` checks both remote tips, ancestry and tree equality in one pass. Resolve unknown ancestry before claiming integration. A changed merge tree needs separate inspection.

- Use `--files FIRST LAST --limit BYTES` on the same immutable committed comparison instead of repeating path lists. The inclusive file range follows patch order. Batch non-overlapping windows by logical surface with enough output capacity to avoid truncation. Check coverage against the printed totals and inspect binary and omitted changes separately. Use local refs only on subsequent reads. Batch caller and removed-symbol checks across surfaces.
- Start the trusted verification matrix once. While it runs, finish static analysis. Collect the checks with a single long-enough wait (e.g. 30s), preferably in the same tool batch when possible. Inspect only failed cases further. Combine report verification with cleanup in the same model step using separate actions. Skip repeated full scans. Reason about the evidence, not the target turn count.

For inspected, trusted Vite repos with compatible installed dependencies and independent ESLint, tsc -b and Vite build, use `python3 ~/.codex/skills/jxhnny-dev/scripts/verify.py --base BASE --head HEAD [--merge MERGE] [--scenario ABSOLUTE.cjs]` in the repo. Uses temporary git archives and shared node_modules. The optional trusted local Node scenario receives two dist directories (candidate and base). Inspect scenario scope and selectors before relying on results. Use project checks directly for incompatible configurations, untrusted scripts or missing dependencies.

Confirm checkout, provider, target and current SHAs. Batch independent reads with the usage marker. From the target repo use `python3 ~/.codex/skills/jxhnny-dev/scripts/review.py` with one of:

- `--merge MERGE_SHA --head HEAD_SHA` for a verified two-parent PR merge, or `--base BASE --head HEAD` for merge-base comparison. For a single commit use its intended parent. Refresh stale refs before trusting findings.
- `--local` for staged, unstaged and untracked paths plus digest. Read relevant untracked files separately. Use native Git for unborn branches, conflicts, submodules or unsupported refs.

Small patches include changed lines with one context line. Expand uncertain hunks and trace callers. Large patches return inventory instead. Use `--overview` or repeat `--path FILE` to scope; track unread files. For re-review inspect the old-to-new delta first and verify earlier IDs even if lines moved. Expand for changed base, unknown working digest, broad impact or a full pass.

Unless opted out, read `history.py latest HOST/GROUP/REPO pr:123` once (or mr:123, stable local label). Preserve waivers. Treat tickets and descriptions as secondary evidence.

Quick checks direct callers, bugs, practice and obvious performance. Standard adds affected flows, permissions, contracts, regression and separate debt. Start solo. Deep expands dependency and runtime coverage. Delegate distinct risks for complex Standard or Deep when authorized. Verify disputed findings independently.

Batch independent checks and return short results. For UI changes test critical interactions together, including relevant accessibility settings, navigation, empty/error and responsive cases. Reuse matching sessions. Preserve required checks. Verify each issue against baseline, guards, counterexamples and actual framework behavior. Keep unrelated edits safe and clean up only owned temporary checkouts. Follow [report](report.md) once.
