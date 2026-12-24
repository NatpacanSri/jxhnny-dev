# Frontend standards

Apply the current brief, explicit project rules, these personal practices,
known refactored reference modules, consistent local conventions, then framework
defaults, in that order. Check the target's dependencies, callers and public
contracts first. Repeated legacy code alone is weak evidence of a team rule.
Challenge a preference when concrete tradeoffs warrant it. Distinguish a
correctness issue, a costly maintenance problem and a cosmetic preference.

## Ownership and file boundaries

- Prefer one main component per file and consistent `ComponentName/index.tsx`
  folders. Use the project's routing, styling, libraries and structure.
  Keep page-only UI, hooks and utilities near their page. Promote shared code
  when there is real reuse and a coherent domain. Avoid empty scaffolding.
- Judge a split by how easily a reader can follow the flow and change one
  responsibility. There is no line-count cutoff. Map state, effects, requests,
  handlers, derived values and render blocks. Extract independently meaningful
  logic or UI and inline fragments that only add jumps. Preserve prop names,
  hook contracts, request criteria and visible behavior during refactors.
- A small, tightly bound local component with no credible external use may
  share the file at module scope. Closely related compound primitives may
  stay together. Move unrelated components apart. A short JSX expression,
  simple cell renderer or hook-free render helper can stay inline.
- Distinguish calling a pure helper (`renderTitle()`) from rendering a
  component defined inside a parent (`<Title />`). The latter can change
  component identity on render. Check the actual render path and subtree for
  remounts, lost state or focus, DOM churn and restarted effects. Escalate
  demonstrated impact or enforced lint failures. Avoid automatic blockers
  based solely on the source layout. Keep hooks in components or custom hooks.
- Separate complex columns, interactive cells, stateful forms, drawers and
  modal bodies when they obscure the main flow. Reuse existing confirmation,
  loading, empty, error, badge, table, chart and filter UI. Keep simple local
  cases inline. Check whether extending shared UI would make its API harder
  for existing callers before adding variants or building a separate component.
- Shared UI owns reusable interactions and presentation. Prefer composition,
  children and appropriate native props over a growing matrix of boolean flags.
  Give feature logic to its feature. Remove pass-through layers only after
  checking for real responsibilities such as accessibility, styling or adapters.
- Destructure props in the signature. Keep control and event wiring visible.
  Group related props such as sorting or pagination when that clarifies the
  child's API. Pass only what the child consumes. Avoid forwarding a whole
  hook result for brevity.

## React and forms

- Derive values directly from existing inputs. Treat redundant synchronized
  state as Must Fix when there is no independent lifecycle. Editable drafts and
  snapshots can have one. Model exclusive modes with a union such as
  `'create' | 'edit' | null`. Use a reducer for complex transitions.
- Handle user actions in event handlers. Inspect added effects for an external
  synchronization need, cascades, missing dependencies, stale closures,
  cleanup and unexplained lint suppressions.
- Local state stays near its consumer. Lift shared coordination to the nearest
  common owner. Reserve global stores for genuine cross-feature state. Use the
  router for shareable URL state when required. Avoid introducing a store to
  avoid a small amount of prop passing.
- Prefer local state for a simple search box, toggle or tab. Use the project's
  form hook for multi-field filters, Apply/Reset, create/edit and validated
  forms. Reuse existing schemas. See [data and performance](data-performance.md)
  for filter lifecycle, query ownership and React Compiler guidance.
- Extract a custom hook when it isolates stateful behavior, enables reuse or
  makes a single complex component easier to scan. A hook used once is fine.
  Prefer a flat return object with explicit names. Question wrappers that
  merely rename a single state pair without clarifying behavior.

## TypeScript and readability

Use `type` by default, with `interface` for specific needs such as merging.
Prefer named arrow components with `FC<Props>` when compatible with the
project and signature. Use separate `const` declarations for readability.

```tsx
type Props = {
  employee: Employee
  onEdit: (id: string) => void
}

export const EmployeeCard: FC<Props> = ({ employee, onEdit }) => {
  const { id, name, status } = employee
  const isActive = status === 'active'

  const handleEdit = () => onEdit(id)

  return <button disabled={!isActive} onClick={handleEdit}>{name}</button>
}
```

- Infer obvious locals. Specify contracts and ambiguous types. Treat avoidable
  `any` with a known type as Must Fix. Narrow unknown input and justify `as`, `!` and double casts with
  evidence. Prefer required nullable fields for designed, present-but-empty
  values. Use optional properties or `undefined` for real absence. Honor wire
  contracts including omitted vs null values on updates.
- Use unions for type-only alternatives, an `as const` object and derived union
  for shared runtime values. Keep props, small constants and single-use helpers
  local. Use `Pick` or `Omit` for deliberate subsets such as component props.
  Preserve independent contracts even where fields happen to coincide.
- Destructure several sibling properties. For a single rename, prefer
  `const employeeName = employee.name`. Keep direct access when it clarifies
  origin or handles optional nesting. Avoid deep patterns, long alias lists
  and comma-chained declarations. Different punctuation alone is low priority.
- Use PascalCase components, `useEmployeeList`, `EmployeeService`, camelCase
  variables and functions, `is`/`has`/`can` booleans, `handleSubmit` handlers,
  `onSubmit` callbacks and named constants such as `DEFAULT_PAGE_SIZE`.
  Name opaque codes, business thresholds and values that must change together.
  Keep obvious literals simple.
- Prefer early returns or a named mapping when nested conditions obscure logic.
  Keep short local helpers as arrow functions near their owner. Export shared
  domain objects such as `DateUtil.format` with arrow methods and direct imports.
  Reuse existing formatters, downloads, query helpers and library transforms
  when clearer and type-safe. Avoid catch-all utilities and speculative dependencies.
- Comment on intent, business constraints or surprising lifecycle choices.
  Remove stale narration and commented-out code in scope. Confirm dynamic
  imports, external consumers and configuration before calling code dead.
  Flag confirmed newly introduced dead code for removal. Check for invented
  fallback data, silent errors, unused compatibility layers and tests that
  assert internal implementation while missing broken user behavior.
