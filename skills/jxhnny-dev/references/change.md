# Implement and refactor

## Implement

Start from the user-visible outcome and the smallest testable acceptance cases. Trace the existing route, neighboring feature, callers, data contracts, design components and tests before deciding where changes belong. Use the project's language, libraries, tokens, i18n and accessibility patterns. Ask only for a material unresolved product decision. State meaningful assumptions.

Build the complete requested path through the normal entry point. Examples include a new screen with navigation, a form with validation and save feedback, typed API integration, or an isolated bug fix. Add only relevant pieces. Verify field names, permission boundaries and empty/null behavior against actual contracts. For missing endpoints, identify the missing contract and complete independent work. Use mock data only for requested mockups or isolated tests. Do not invent production responses or silently substitute successful states.

For bugs reproduce or trace the failing case first, identify the root cause, make a focused fix and check the original case plus a working neighbor. For performance, compare the same workload before and after when feasible. Keep API, dependency, storage and schema changes within the request.

## Refactor

Map responsibility, state ownership, public props, hook results, side effects and callers. Identify behavior to preserve, including request criteria, focus, event order and loading/error states. Use small cohesive changes and check each risky slice. Keep changes local when a consumer can adapt to existing shared APIs. For large files weigh navigation across files against the complexity removed. Merge trivial wrappers when helpful. Never split by line count. Preserve generated or vendor boundaries. For special cases use [adaptation.md](adaptation.md).

## Finish both modes

Inspect the final diff for accidental churn, dead code, over-splitting, missing states and regressions. Run relevant repo scripts and focused checks. Add tests when requested, required, or needed to catch a specific missed regression. For high-risk shared behavior obtain an independent review when supported and authorized. Resolve confirmed in-scope findings and rerun affected checks. Stop when acceptance criteria pass or a concrete blocker remains. Report behavior, checks, gaps and significant decisions. Keep commits, pushes, PR comments, approvals and deployments tied to explicit requests.
