# Plan a change

For planning only, inspect relevant code, instructions and contracts read-only. Deliver the plan in chat unless a file was requested. Begin implementation only when requested, including an explicit combined plan-and-build task.

1. State the user outcome, constraints and concrete acceptance examples. Distinguish verified current behavior from assumptions and unresolved product decisions.
2. Trace the existing entry point, affected callers, reusable UI and data contracts. Identify who owns draft state, shared criteria, request lifecycle and cache updates. Include accessibility, performance, compatibility and migration impact where material.
3. Recommend the smallest design that meets the brief. Compare alternatives only for real tradeoffs. Explain why a proposed boundary reduces complexity and which abstractions can wait.
4. Give dependency-ordered implementation slices with concrete files or modules, expected behavior and a verification step per slice. Include a rollout or rollback approach when persistent state or shared contracts change.
5. Close with the decisions that require human judgment and what can proceed independently. For an explicit combined task, carry the plan into [change.md](change.md) and verify against the acceptance cases.
