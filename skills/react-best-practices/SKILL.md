---
name: react-best-practices
description: React 19 patterns and anti-patterns to enforce, including Actions, useActionState, useOptimistic, use, useEffectEvent and Activity, and the React Compiler. Use when planning a React feature or before writing/modifying any JSX/TSX component.
---

# React Best Practices

## When to invoke
- Planning a React feature (Bryl, /noxa-build Phase 1)
- Before writing or modifying any component (Jazelei, Phase 2)
- During code review of React files (Jazelei, /noxadevteam or Phase 3)

Target React 19 for new code. On an older version, follow the same rules with that version's APIs.
Data loading and sending follow `frontend-data-safety`; page rendering follows `rendering-strategy`;
speed follows `react-performance` and `main-thread-performance`.

## Hooks correctness
- **No `useEffect` for derived state.** Derive during render. Effects are for *external* synchronization.
- **No `useState` for server data.** Use a server-data library (TanStack Query, SWR) or server components. `useState` is for client UI state only.
- **Dependency arrays must be exhaustive.** No suppressed eslint warnings without a written justification comment.
- **Cleanup every subscription.** Return a cleanup function from `useEffect` for timers, listeners, subscriptions, aborts.
- **No stale closures.** Need the latest props or state inside an effect without restarting it: `useEffectEvent` (React 19.2), called only from inside effects, never passed to other components, never used to skip real dependencies. Otherwise include the value in the dependencies.
- **Effects must survive running twice.** Strict Mode runs them twice in development on purpose; a broken result means a missing cleanup.
- **Hooks are top-level only.** No conditional or loop-nested hooks (except `use`, which may be called conditionally). Custom hooks must be `useX` prefixed.

## Forms and mutations (React 19)
- **Actions for submits.** `<form action={fn}>` with `useActionState` for the result and errors, and `useFormStatus` for the pending state in the submit button. No hand-made `isSubmitting` flags when an Action does it.
- **`useOptimistic`** for instant feedback that rolls back on failure, only where the server almost always agrees (`frontend-data-safety` section 6).
- **`use(promise)`** to read a promise passed from a server component, inside `<Suspense>`; never create the promise during the client render.
- Every create, pay, book or send still carries an idempotency key (`frontend-data-safety` section 3).

## State patterns
- **Lift state up only when shared.** Otherwise keep it local.
- **`useReducer` over multiple coupled `useState`** when state transitions are interdependent.
- **URL state for what should survive a reload or be shareable** (filters, tabs, search, page).
- **No prop drilling beyond 3 levels.** Use context or composition.
- **Context values must be stable** (the React Compiler handles it, otherwise memoize), and split by how often they change.

## Component composition
- **No god components.** Hard limits: >10 props OR >3 `useState` OR >300 lines → split.
- **Composition over configuration.** Prefer `<Card><Card.Header /></Card>` over `<Card header={...} />` when slots vary.
- **`children` over render props** for layout slots; render props only when you need to pass data to children.
- **Single responsibility per component.** A component renders one concept.
- **`ref` is a normal prop in React 19**; no `forwardRef` in new code.

## Performance
- **React Compiler on for new projects**; memoization rules and safe adoption in `react-performance`.
- **Stable keys in lists.** Never use array index unless the list is static and never reordered.
- **Lazy-load route-level and heavy components.** `React.lazy` + `Suspense` for code-splitting.
- **Virtualize lists >100 items.** TanStack Virtual or equivalent (`main-thread-performance`).
- **`<Activity mode="hidden">`** (React 19.2) to keep hidden tabs and panels' state without rendering them.

## Boundaries
- **Error boundaries** around any async or risky subtree (data fetch, third-party widget), each with a "Try again".
- **Suspense boundaries** around any `lazy()` component, `use()` read, or streamed server component.

## Server vs Client components (Next.js / RSC)
- **Default to server.** Mark `"use client"` only when you need state, effects, browser APIs, or event handlers.
- **Keep `"use client"` at the leaf.** Server components can render client components; client components cannot directly render server components (pass them as `children`).
- **No data fetching in client components when a server component can fetch instead.**
- **Server-only code stays server-only** (`import 'server-only'` in modules with database access or secrets).

## Anti-patterns to reject
- `useEffect(() => setState(deriveFromProps(props)), [props])` — derive during render.
- `useState` initialized from props without `key` reset strategy — usually a bug.
- `useEffect(() => { fetch(...).then(setData) }, [])` for initial load — use a server-data library or a server component.
- An effect that sets state listed in its own dependencies with no stopping condition — a render loop.
- Inline object/array as JSX prop without memoization when child is memoized and the compiler is off.
- Mutating state directly (`state.push(x)`) — always return new references.
- `dangerouslySetInnerHTML` without sanitization.
- A submit handler with no pending state, which lets a double click send twice.
- Class components in new code — function components only.
