# Data ownership and performance

## Follow the data through the feature

1. The page coordinates shared filters, selected entities, top-level dialogs
   and data needed by several sections. An independent feature section can own
   its query, loading, retry and local sort or pagination. Shared presentation
   receives data and callbacks. Avoid adding a section wrapper for ceremony.
   Trace when each query can start. A parent loading gate can accidentally
   serialize independent requests.
2. Route requests through a typed domain service such as `EmployeeService`
   using the project's HTTP client. Keep endpoint criteria, URL construction
   and wire models close to the service. Prefer separate request and response
   types per endpoint when contracts can evolve independently. Share a type
   where the contract itself is shared. Explicitly select outgoing fields,
   especially for updates. Map transport naming and shape once in a service
   or mapper. Introduce a UI model only where useful.
3. Use the existing data library. With TanStack Query, prefer a domain query
   hook for query keys, loading, cancellation and cache policy. Avoid redundant
   wrappers. Destructure a single result when clear. Name multiple results
   such as `employeeQuery` and `summaryQuery` to keep origin visible. Reuse
   dropdown hooks that map options and expose loading or refresh functions.
   Adapt primitive option values near the consumer. Keep shared APIs stable.
4. For Apply/Reset, separate draft fields from applied criteria. Derive badges
   and requests from applied values. Reset the page when effective filtering
   or search changes. Preserve sorting and pagination contracts. Reuse table
   helpers for page, limit, totals, reset and mapping sort fields to UI props.
   Parse shareable URL filters through the existing router with typed defaults.
5. Default mutation split, adaptable to the project: the service sends the
   request, the mutation hook coordinates affected caches, and the feature
   handles success messages, closing, resetting forms and navigation. Follow
   the central error path once. Protect against duplicate submissions and
   preserve input on failure. Refresh affected lists, details and aggregates.
   Update caches directly only if the response and ordering rules suffice.
   Decide whether the UI should wait for refresh. Keep cache correctness
   independent of whether the initiating dialog stays mounted.

## Verify the lifecycle

Trace initial loading, disabled or deferred query, success, empty results,
failure and retry. Distinguish initial loading from background refresh. Keep
usable prior data during refresh when appropriate, with visible stale/error
feedback. Never show another account's or permission scope's cached content.
Keep independent sections usable when one fails. Exercise rapid filter changes,
out-of-order responses, navigation and save followed by reopen. Verify old
results cannot overwrite the latest state.

## Investigate costly paths

Choose checks by the changed flow. Identify what grows with record count,
interactions or concurrent requests before assigning severity.

- **Network.** Inspect request counts, payload bytes and returned vs displayed
  rows. For large lists check server-side pagination, filters, sorting, field
  selection and aggregates against actual API support. A client-side slice
  still downloads the payload. A smaller bounded dataset can justify local
  filtering. Check hidden tabs, unopened dialogs and uncontrolled typeahead.
- **Waterfalls.** Compare request start times and prerequisites. Run independent
  work in parallel when needed together. Preserve genuine dependencies and
  authorization checks. Moving the same request between components alone
  doesn't reduce payload size.
- **Cache.** Verify key inputs including applied scope, filters, sort and page.
  Check query client identity, freshness, retention, mount/focus refetches,
  retries, invalidation breadth and cancellation signal propagation. Multiple
  consumers may share one request. Confirm the actual requests before claiming
  duplication. Avoid universal timeout settings.
- **Rendering.** Check DOM size, stable keys, expensive render work, state
  placement and subscriptions. Consider pagination or virtualization for
  large rendered collections. Verify compiler configuration and relevant code
  paths before assuming automatic memoization. Add manual memoization for a
  demonstrated cost, dependency or identity-sensitive boundary. Check why
  existing memoization exists before removal. Passing an object as a prop
  does not clone its contents.
- **CPU and memory.** Inspect repeated joins, nested scans, deep clones,
  object rest, duplicate server state and unbounded caches. Compare a lookup
  map with repeated scans at representative sizes. Preserve missing-value,
  duplicate-key and ordering behavior. Account for map allocation overhead.

When warranted, reproduce against the reviewed revision with browser network
traces, a profiler or an isolated benchmark. Compare equivalent inputs and
cache conditions, repeat samples, verify output equivalence and report units,
data size and environment. Label synthetic measurements explicitly. Distinguish
observed impact from plausible scaling risks and unmeasured hypotheses.
Record what could not be checked and where a human can verify it.
