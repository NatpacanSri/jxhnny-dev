# Adapting an existing frontend

Inspect nearby pages first for route ownership, established components, verified personal reference modules and shared hooks. Borrow the responsibility split using the target's stack. Leave unrelated infrastructure alone.

- For page lists coordinate the applied date range, scope and selected item between siblings, keep a draft while filtering, and use existing pagination, sort and refresh paths. Adapt dropdown values at the consumer. Keep modal ownership at the existing coordinating level when several components open it.
- Prefer existing table wrappers for empty states, fixed styling, pagination and sort. Keep search debounce, reset criteria and data loading together at the appropriate owner. Convert screen-specific option types locally. Reuse chart wrappers, tooltip and styling helpers.
- For formatting work inspect visible labels, tooltips and export values. Separate display percentages from CSS percentages, comments and fixtures. Prefer the existing number/date formatter.
- Keep mock builders with the mock feature. For imperative charts or maps, separate setup/teardown, updates and pure data transformations where useful.
- A typical fallback is src/pages/<Page>/{components,hooks,utils}, shared src/components, src/services/<Domain>Service/index.ts and adjacent request/response types, domain models under src/types, shared hooks grouped by concern, domain utilities under src/utils. Create only the parts needed. Keep route conventions in framework-managed apps.
- For a broad request work through named surfaces in verifiable slices. Pause between surfaces only when requested or when an unresolved decision changes scope.
