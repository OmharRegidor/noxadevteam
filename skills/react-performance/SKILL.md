---
name: react-performance
description: React render-performance decision framework for React 19 and the React Compiler. Use BEFORE writing, reviewing, or modifying any React component. Covers whether the React Compiler is on and how to adopt it safely, re-render causes, useMemo/useCallback/React.memo decision rules (for code the compiler does not cover), cheaper alternatives, and measurement tools.
---

# React Performance

## Step 0: is the React Compiler on?

React Compiler 1.0 (stable since 7 October 2025) memoizes components and hooks at build time,
including cases manual memoization cannot reach. It supports React 17, 18 and 19 and works with
Babel, Vite, Metro (React Native), Rsbuild, and Next.js 15.3.1 and later.

- **New projects:** turn it on (the framework's flag, or `babel-plugin-react-compiler`) together
  with its ESLint rules (`eslint-plugin-react-hooks` recommended config), and write plain
  components with no `useMemo`/`useCallback`/`React.memo` by default.
- **Existing projects:** adopting it is a plan decision (new build dependency). Turn it on
  incrementally (one directory first, or opt-in with the `"use memo"` directive; the
  incremental-adoption guide on react.dev has the options), run the full test suite and the
  goal checks, and keep existing manual memoization: React's guidance is to leave it in place,
  because removing it can change compilation output and effect timing, or to remove it only with
  careful testing.
- **Escape hatches stay valid:** keep `useMemo`/`useCallback` where a value must stay stable as an
  effect dependency, so the effect does not fire again and again.
- A component the compiler skips (it breaks the Rules of React) is a finding: fix the rule break,
  do not add `"use no memo"` to hide it without a written reason.
- **With the compiler on, the rest of this file applies only to code it does not compile, and to
  the cheaper alternatives below, which still matter** (state placement, context splitting,
  transitions, virtualization).

## When to invoke

- Jazelei: BEFORE writing, reviewing, or modifying ANY React component. Mandatory per her persona.
- Bryl: during `/noxa-build` Phase 1 Planning Mode pre-flight (alongside `react-best-practices` and `typescript-best-practices`), so plans flag hot-path components and memo strategy up front.

## The 5 causes of a re-render

When you see a component re-render unexpectedly, it is ALWAYS one of these five causes:

1. **Parent re-rendered.** By default, every child re-renders when its parent does — regardless of whether props changed. Wrap the child in `React.memo` to opt out (then read the React.memo rules below before you do).
2. **Local state changed.** A `useState`/`useReducer` update in the component itself always triggers its own re-render. There is no way to opt out; instead, move the state or split the component.
3. **Context value changed.** Every consumer of a Context re-renders when the provider's `value` changes, even if the consumer reads a slice of the value that didn't change. Split the Context or memoize the value.
4. **Prop reference changed.** For a `React.memo` child, a new object/function/array reference (even with identical contents) defeats memoization. Stabilize with `useMemo`/`useCallback` — OR fix the source so the reference doesn't churn.
5. **Key changed.** A changed `key` is not a re-render — it's an unmount + remount with fresh state. Usually intentional (resetting form state); occasionally a bug (unstable keys in a list).

## The memoization decision tree

Before adding `useMemo`, `useCallback`, or `React.memo`, run this test:

```
Should I memoize this value/callback/component?
│
├── Is the consumer a React.memo child OR a useEffect/useMemo dependency?
│   │
│   ├── NO  → DO NOT memoize. Memoization adds cost (hook bookkeeping + comparison)
│   │         for no benefit. The consumer doesn't care about reference stability.
│   │
│   └── YES → Continue.
│       │
│       ├── Does the value/callback change every render anyway (e.g. new object literal,
│       │   inline function with closure over changing state)?
│       │   │
│       │   ├── YES → DO NOT memoize. You're paying for memoization without getting
│       │   │         stable references. Fix the source instead (move outside render,
│       │   │         use useReducer, lift the dep to a ref).
│       │   │
│       │   └── NO  → Memoize:
│       │             • useMemo for values
│       │             • useCallback for functions
│       │             • React.memo for components (then verify props are stable)
```

Default position: **do not memoize.** Memoization is opt-in for measured cause, not the safety net.

## `useMemo` rules

### Helps when
- The value is **expensive to compute** (heavy filter, sort, derived chart data, parsed JSON).
- The value is consumed by a **memoized child component** OR listed in **`useEffect`/`useMemo`/`useCallback` dependencies** that would otherwise fire every render.

### Pointless when
- The value is a **primitive** (number, string, boolean). JS interns these — reference equality is free; `useMemo` adds overhead with zero benefit.
- The **dependencies change every render**. You've added overhead AND still recompute every render.
- The **consumer doesn't care about reference stability** (passing to a native DOM element, or to a child that isn't memoized).

### Common mistakes
- `const items = useMemo(() => data.map(transform), [data])` — fine if a memoized child consumes `items`, **wasted overhead** if it's just rendered inline.
- `const config = useMemo(() => ({ theme, locale }), [theme, locale])` — fine if a memoized child consumes `config`, wasted if it's used in this component only.
- Wrapping primitives: `const count = useMemo(() => items.length, [items])` — primitive return, no point.

## `useCallback` rules

### Helps when
- The callback is **passed to a memoized child component** (`React.memo`-wrapped) as a prop — without `useCallback`, every render creates a new function reference, defeating the memo.
- The callback is listed in **`useEffect`/`useMemo` dependencies** — without `useCallback`, the effect re-runs every render.
- The callback holds **expensive closure setup** (rare; usually a refactor smell).

### Pointless when
- The callback is **passed to a native DOM element** (`<button onClick={...}>`). Native DOM doesn't care about reference stability.
- The callback is **passed to a non-memoized child** — the child re-renders on parent re-render anyway; reference stability changes nothing.
- The component itself **only renders rarely** — micro-optimizing handlers on a config page is wasted work.

### Common mistakes
- Wrapping every event handler "just in case" — most are passed to native elements which don't memoize on reference.
- `const onSubmit = useCallback((e) => { ... }, [])` with a dependency-less callback that captures `state` — you've just built a stale closure bug.
- Mismatching deps between `useCallback` and its consumer's `useEffect` — leads to either stale closures or effects that fire too often.

## `React.memo` rules

### Wrap when
- The component **renders frequently** because its parent updates often.
- Its **props are stable** (primitives, or memoized references).
- Its **render is non-trivial** (deep tree, expensive layout, complex DOM).

### Do NOT wrap when
- Props always change (inline objects, inline arrays, inline functions) — shallow comparison fails on every render. The memo adds comparison cost with zero benefit.
- The component is a **trivial leaf** (one element, short markup). Comparison cost > render cost.
- The component reads from a **frequently-changing Context** — memo doesn't stop Context-triggered re-renders.

### Custom comparator
- Use `React.memo(Component, (prev, next) => ...)` sparingly. Deep equality is usually worse than just letting the component re-render.
- If you reach for a custom comparator, ask first: *can I stabilize the props instead?*

### Anti-pattern
- Wrapping every component in `React.memo` defensively. Memo-comparison overhead outweighs render savings on leaf components, and a single unstable prop (inline object) silently defeats it everywhere.

## Cheaper alternatives — reach for these BEFORE memoizing

Memoization is the LAST tool to reach for. Try these first:

1. **Push state down.** Move state to the smallest component that needs it. Local state doesn't cause parent re-renders. A `useState` lifted to a parent re-renders the entire subtree; the same state in a child re-renders only the child.
2. **Extract a child component.** Isolate the changing part so its re-renders don't propagate to siblings. If a parent has 5 children and only 1 needs to re-render on state change, extracting the stateful concern into a 6th child keeps the other 5 quiet.
3. **The `key` reset pattern.** Instead of syncing state via `useEffect`, change the `key` of a component to force a fresh instance with fresh state. Cleaner than effect-based resets.
4. **`useTransition`** (React 18). Mark non-urgent updates (filtering a list, switching tabs) so they don't block urgent ones (typing, clicks). The slow render is still slow, but the input stays responsive.
5. **`useDeferredValue`** (React 18). Defer an expensive derived value (a filtered list driven by a search input) so the input updates immediately and the list catches up.
6. **`<Activity mode="hidden">`** (React 19.2). Keep a hidden tab, panel or screen's state without unmounting and remounting it, instead of rendering it hidden with CSS or rebuilding it each time.
7. **Split contexts.** A single Context with `{ user, theme, settings, cart }` causes every consumer to re-render when any field changes. Split into 4 Contexts so consumers only re-render on changes they care about.

## Measurement (the appendix)

You cannot optimize what you cannot measure. Before adding any of the above:

- **React DevTools Profiler.** The single most useful tool. Record an interaction; look at the flame graph; find components that re-rendered when they shouldn't have. The "Why did this render?" tooltip explains each one.
- **`why-did-you-render`.** Runtime library — patches React to log every re-render with its cause. Install temporarily during investigation; remove before commit.
- **`performance.mark` + `performance.measure`.** Use for measuring specific render costs in production-like conditions when DevTools isn't available (CI, headless, real-device perf testing).

## Anti-patterns to reject in review

- Wrapping every callback in `useCallback` and every value in `useMemo` "for safety" — cargo cult, adds overhead.
- A `React.memo` child receiving inline objects/functions/arrays as props — memo is silently defeated; either stabilize the props or remove the memo.
- A single bloated Context provider with 6+ unrelated fields — every consumer re-renders on every change.
- `useState` initialized from props with no `key` reset strategy — usually a bug; the state won't update when the prop changes.
- `useEffect` that calls `setState` from a value derivable during render — should be derived, not synced.
- A list rendered with `key={index}` that can be reordered — leads to wrong-component re-renders and state corruption.

## Output for review mode

When invoked during a Jazelei review (Mode A), include a `Render-perf` finding bucket in the output even if the verdict is "no issues":

```
### Render-perf
- [Issue]: [File:Line] -- [Cause from the 5 above] -> [Fix from the decision tree or alternatives list]
- (or: "No issues — all memoization is justified, props are stable for memoized children, no Context bloat detected.")
```

## Output for build mode

When invoked during a Jazelei build (Mode B), the Implementation report's "Why this isn't generic" section MUST include one line per non-trivial component citing which decision-tree branch was taken:

```
- <ComponentName>: render-perf review — [verdict, e.g. "Not memoized, only renders on user action"
  / "useMemo on derivedItems because <ChildList> is React.memo'd"
  / "Context split into UserContext + ThemeContext because consumers care about different slices"]
```
