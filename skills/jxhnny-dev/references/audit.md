# Audit a frontend or a subsystem

Use the checked-out tree or a specified revision as the subject, including existing code. Record the revision and whether local edits were included. A PR review instead focuses on the change against its base.

1. Map entry points, feature boundaries, shared dependencies, state, data services and tests. Inventory the requested scope before sampling. Exclude generated output and vendored files, and state what was skipped.
2. Prioritize shared paths with many consumers, frequently changed modules, expensive data paths and known incidents. For broad audits divide non-overlapping surfaces among independent reviewers when authorized, then inspect their cross-feature dependencies together.
3. Trace representative flows from interaction to service and back. Check ownership, correctness, duplicate representations, unnecessary abstractions, rendering, error recovery, keyboard interaction, type boundaries and gaps in behavior tests. If the user requests a narrower lens, keep that focus.
4. Verify suspected duplication against contracts, feature flags, dynamic imports and actual consumers. Large files and search hit counts are leads. For each proposed consolidation check whether coupling or extra file navigation would outweigh the benefit. Follow the verification and counterexample guidance in [review.md](review.md).
5. Report the highest-impact findings first, grouped by root cause. Give locations, who is affected, evidence, confidence, smallest useful change and a verification step. Distinguish quick wins from changes requiring coordination. End with coverage, unchecked areas and decisions for the user. Use an audit verdict scoped to the evidence. Skip merge votes and PR history for standalone audits.

An audit is read-only unless fixes are requested. If asked to fix, use [change.md](change.md) for the selected issues and verify independently.
