---
name: react-best-practices
description: React 18+ patterns and anti-patterns to enforce. Use when planning a React feature or before writing/modifying any JSX/TSX component.
---

# React Best Practices

## When to invoke
- Planning a React feature (Bryl, /noxa-build Phase 1)
- Before writing or modifying any component (Jazelei, Phase 2)
- During code review of React files (Jazelei, /noxadevteam or Phase 3)

## Hooks correctness
- **No `useEffect` for derived state.** Derive during render. Effects are for *external* synchronization.
- **No `useState` for server data.** Use a server-data library (TanStack Query, SWR, RSC). `useState` is for client UI state only.
- **Dependency arrays must be exhaustive.** No suppressed eslint warnings without a written justification comment.
- **Cleanup every subscription.** Return a cleanup function from `useEffect` for timers, listeners, subscriptions, aborts.
- **No stale closures.** Capture latest values via refs or include in deps; never rely on closure-stale snapshots.
- **Hooks are top-level only.** No conditional or loop-nested hooks. Custom hooks must be `useX` prefixed.

## State patterns
- **Lift state up only when shared.** Otherwise keep it local.
- **`useReducer` over multiple coupled `useState`** when state transitions are interdependent.
- **No prop drilling beyond 3 levels.** Use context or composition.
- **Context values must be memoized.** Inline `value={{ a, b }}` causes re-render storms.

## Component composition
- **No god components.** Hard limits: >10 props OR >3 `useState` OR >300 lines → split.
- **Composition over configuration.** Prefer `<Card><Card.Header /></Card>` over `<Card header={...} />` when slots vary.
- **`children` over render props** for layout slots; render props only when you need to pass data to children.
- **Single responsibility per component.** A component renders one concept.

## Performance
- **`memo` / `useCallback` / `useMemo` only with measured cause.** Default is to not memoize. Memoization itself has cost.
- **Stable keys in lists.** Never use array index unless the list is static and never reordered.
- **Lazy-load route-level components.** `React.lazy` + `Suspense` for code-splitting.
- **Virtualize lists >100 items.** Use `react-virtual` or equivalent.

## Boundaries
- **Error boundaries** around any async or risky subtree (data fetch, third-party widget).
- **Suspense boundaries** around any `lazy()` component or RSC.

## Server vs Client components (Next.js / RSC)
- **Default to server.** Mark `"use client"` only when you need hooks, browser APIs, or event handlers.
- **Keep `"use client"` at the leaf.** Server components can render client components; client components cannot directly render server components.
- **No data fetching in client components when a server component can fetch instead.**

## Anti-patterns to reject
- `useEffect(() => setState(deriveFromProps(props)), [props])` — derive during render.
- `useState` initialized from props without `key` reset strategy — usually a bug.
- `useEffect(() => { fetch(...).then(setData) }, [])` for initial load — use a server-data library or RSC.
- Inline object/array as JSX prop without memoization when child is memoized.
- Mutating state directly (`state.push(x)`) — always return new references.
- `dangerouslySetInnerHTML` without sanitization.
- Class components in new code — function components only.