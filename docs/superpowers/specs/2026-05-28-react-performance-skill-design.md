# react-performance Skill — Design Spec

**Date:** 2026-05-28
**Author:** OmharRegidor
**Status:** Draft — awaiting user review
**Related:** `skills/react-best-practices.md` (sibling, broader scope), `commands/agents/jazelei.md` (primary consumer), `commands/agents/bryl.md` (planning consumer)

---

## 1. Problem

Audit of `skills/react-best-practices.md` and Jazelei's persona shows only ~3 sentences across both files on the topic of re-renders, `useMemo`, `useCallback`, and `React.memo`. The current guidance is philosophically correct ("don't memoize by default") but practically thin — Jazelei has no decision framework for:

- Identifying what causes a re-render
- Deciding when memoization actually helps vs. when it's pointless
- Recognizing common mistakes (memoizing primitives, defeated `React.memo` from inline objects)
- Knowing the React 18 escape hatches (`useTransition`, `useDeferredValue`)
- Reaching for cheaper alternatives before memoizing (state colocation, component extraction)

Result risk: Jazelei produces code with re-render issues she won't flag, and either over-memoizes (cargo cult) or under-memoizes (perf bugs).

---

## 2. Design choices (locked during brainstorming)

| Decision | Choice | Rationale |
|---|---|---|
| Skill form | **Dedicated single-purpose skill** (`skills/react-performance.md`) | Matches existing pattern (code-reuse-auditor, dead-code-detector, file-size-guard) — focused skills outperform sprawling ones |
| Invocation rule (Jazelei) | **Always mandatory**, wired identically to `frontend-design` | User chose safety over speed — every component goes through the decision tree |
| Invocation rule (Bryl) | **Mandatory in Planning Mode pre-flight**, alongside react-best-practices and typescript-best-practices | Perf risks flagged at plan time, when they're cheapest to fix |
| verify-and-fix-loop wiring | **No separate wiring** | The loop already dispatches Jazelei in Fix Mode; her existing MANDATORY rule will invoke react-performance when she edits any component |
| Version bump | `1.1.0` → `1.2.0` | Backward-compatible feature addition — minor bump per semver |

---

## 3. Skill structure — `skills/react-performance.md`

Six sections plus a measurement appendix:

### Section 1: What causes a re-render
Enumerate the 5 root causes with 1-line diagnosis each:
1. **Parent re-rendered** — child re-renders by default unless wrapped in `React.memo`
2. **State changed** — `useState`/`useReducer` triggers a re-render of the owning component
3. **Context value changed** — every consumer re-renders, even ones that don't read the changed slice
4. **Prop reference changed** — for memoized children, a new object/function/array reference defeats memoization
5. **Key changed** — `key` change unmounts and remounts (a "re-render" in the destructive sense)

### Section 2: The memoization decision tree

A single-page decision flowchart, in markdown form:
```
Should I memoize this value/callback?
├── Is the consumer a React.memo child OR a useEffect/useMemo dependency?
│   ├── No  → DO NOT memoize. Memoization itself has cost.
│   └── Yes → Continue.
│       ├── Does the value change every render anyway (e.g. new object literal)?
│       │   ├── Yes → DO NOT memoize. Fix the source instead (move out of render, useReducer, etc.).
│       │   └── No  → Memoize (useMemo for values, useCallback for fns, React.memo for components).
```

### Section 3: `useMemo` rules
- **Helps when:** value is expensive to compute (heavy filter, sort, derived chart data) OR the reference is consumed by a memoized child / hook deps
- **Pointless when:** value is a primitive (numbers, strings, booleans — JS interns them, ref equality is free)
- **Pointless when:** deps change every render (you've just added overhead to recompute every render)
- **Common mistake:** wrapping `[a, b].map(...)` for a non-memoized child renderer — child doesn't care about reference stability

### Section 4: `useCallback` rules
- **Helps when:** the callback is (a) passed to a memoized child component, (b) listed in `useEffect`/`useMemo` deps, OR (c) holds expensive closure setup
- **Pointless otherwise** — the inline function would have been GC'd cheaply; you've just added a Map lookup
- **Common mistake:** wrapping every event handler "just in case" — most handlers are passed to native DOM elements which don't care about reference stability

### Section 5: `React.memo` rules
- **Wrap when:** the component renders frequently due to parent updates AND its props are stable AND its render is non-trivial
- **Do NOT wrap when:** props always change (inline objects, inline functions defeat shallow comparison)
- **Custom comparator:** use sparingly — `React.memo(Component, (prev, next) => ...)`. Deep equality is usually worse than just letting it re-render.
- **Anti-pattern:** wrapping every component → memo-comparison overhead outweighs render savings on most leaf components

### Section 6: Cheaper alternatives — reach for these BEFORE memoizing

1. **Push state down** — move state to the smallest component that needs it. Local state doesn't cause parent re-renders.
2. **Extract a child component** — isolate the changing part so its re-renders don't propagate to siblings.
3. **`key` reset pattern** — instead of syncing state via effects, change `key` to force a fresh component instance with fresh state.
4. **`useTransition`** (React 18) — mark non-urgent updates so they don't block urgent ones (typing, clicks).
5. **`useDeferredValue`** (React 18) — defer expensive derived values (filtered lists from a search input).
6. **Split contexts** — one big Context with `{ user, theme, settings, cart }` causes every consumer to re-render on any change. Split into 4 contexts.

### Appendix: Measurement
- **React DevTools Profiler** — record an interaction, look at the flame graph, find unexpected re-renders. The single most useful tool.
- **`why-did-you-render`** — a runtime library that logs why a component re-rendered. Add temporarily during investigation, remove before commit.
- **`performance.mark` + `performance.measure`** — for measuring specific render costs in production-like conditions.

---

## 4. Persona wiring

### Jazelei (`commands/agents/jazelei.md`)

Under the existing "**Plugins (MANDATORY, not optional):**" block, add one line alongside the `frontend-design` rule:

```
- You MUST invoke the `react-performance` skill via the Skill tool **before** writing,
  reviewing, or modifying ANY React component. No exceptions.
```

Same enforcement model as `frontend-design`. The two skills serve complementary purposes (one for visual craft, one for render correctness) and run in sequence per component.

### Bryl (`commands/agents/bryl.md`)

In **Planning Mode → Pre-flight**, the existing line:

```
3. Invoke `Skill("react-best-practices")` and `Skill("typescript-best-practices")` 
   so planning is stack-aware.
```

…becomes:

```
3. Invoke `Skill("react-best-practices")`, `Skill("typescript-best-practices")`, 
   and `Skill("react-performance")` so planning is stack-aware AND perf-aware.
```

Plans for React features now include a "Performance considerations" hint when hot-path components are detected (lists >10 items, frequently-updating UIs, Context providers, anything with measurable cost).

### verify-and-fix-loop (no wiring change)

The loop spawns Jazelei in Fix Mode. Her existing MANDATORY rule will invoke `react-performance` on touched files automatically. No skill-file changes needed.

---

## 5. README update

The current README does not enumerate skills in a dedicated section — they're mentioned inline as they're invoked (e.g. "Each invokes `code-reuse-auditor` before writing… `dead-code-detector` and `file-size-guard` after"). To stay consistent with that pattern:

- In the **"Build a new feature"** subsection of `## Usage`, update the description of `Execute` (currently around line 67) to mention `react-performance` alongside the other mandatory skills. One-line edit.
- No new section needed; do not add a skills table (existing README has no such section, and we shouldn't restructure for one skill).

---

## 6. Files changed

| File | Status | Lines |
|---|---|---|
| `skills/react-performance.md` | **Create** | ~150 |
| `commands/agents/jazelei.md` | Modify | +2 |
| `commands/agents/bryl.md` | Modify | +1 (one-line replacement) |
| `README.md` | Modify | +1-2 |
| `.claude-plugin/plugin.json` | Modify | +1 (version bump) |
| `docs/superpowers/specs/2026-05-28-react-performance-skill-design.md` | **Create** | this file |

Total: 1 new skill file + 4 small edits + 1 spec doc.

---

## 7. Out of scope

- Other React optimization topics not about re-renders (Suspense, RSC streaming, bundle splitting — already in `react-best-practices.md`)
- Core Web Vitals (LCP/INP/CLS) — already in Jazelei's persona Focus Areas
- Auto-running a profiler during builds (the skill *teaches* Jazelei to recommend it; doesn't execute it)
- Mobile/Android-specific render perf (Android agent's domain)
- Server-side rendering perf (separate concern; can be a future `nextjs-rsc-performance` skill if needed)

---

## 8. Success criteria

When this is live:
1. Every component Jazelei writes or reviews has been checked against the decision tree
2. Bryl's plans for React features call out memo strategy for hot-path components
3. Jazelei's Mode A (Review) output includes an explicit "render-perf" finding bucket — even if it says "no issues"
4. The decision tree prevents both over-memoization (cargo cult `useCallback` on every handler) and under-memoization (a memoized child defeated by an inline prop)
5. Users invoking `/noxa-build` on a React feature see Bryl's plan mention performance considerations in the relevant sections

---

## 9. Risks

- **Latency:** wiring it as MANDATORY adds a Skill() invocation per component during build. For a 10-component feature, that's 10 extra Skill calls. Mitigation: the skill itself is short (~150 lines) and structured as a decision tree — Jazelei can scan it quickly. The "Always mandatory" choice is the user's explicit preference for safety over speed.
- **Skill content drift:** as React evolves (React 19+), the rules will need updating. Mitigation: version the plugin appropriately; a major React update would warrant a `2.0.0` bump.
- **Overlap with react-best-practices:** today's `react-best-practices.md` has ~4 lines on memoization. After this skill lands, we should consider trimming those lines and redirecting to `react-performance` to avoid duplication. (Tracked as a follow-up, not blocking.)
