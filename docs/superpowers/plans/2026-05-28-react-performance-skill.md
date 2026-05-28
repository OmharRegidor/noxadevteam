# react-performance Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a `react-performance` skill to the noxadevteam plugin that gives Jazelei and Bryl a structured decision framework for re-renders, `useMemo`, `useCallback`, and `React.memo` — eliminating both cargo-cult memoization and missed perf issues.

**Architecture:** New single-purpose skill file (`skills/react-performance.md`) sitting alongside existing skills. Wired as MANDATORY in Jazelei's persona (matching `frontend-design` enforcement) and added to Bryl's Planning Mode pre-flight. No new agents, no new commands.

**Tech Stack:** Markdown files only. Claude Code plugin format (YAML frontmatter + structured rules). No JS/TS, no build, no test runner — verification is via `grep` for expected content + persona-side smoke check.

**Reference spec:** `docs/superpowers/specs/2026-05-28-react-performance-skill-design.md`

---

## File structure

| File | Status | Responsibility |
|------|--------|----------------|
| `skills/react-performance.md` | **Create** | The decision framework: re-render causes, memoization decision tree, useMemo/useCallback/React.memo rules, cheaper alternatives, measurement appendix |
| `commands/agents/jazelei.md` | Modify | Append a MANDATORY skill rule for `react-performance` alongside the existing `frontend-design` rule |
| `commands/agents/bryl.md` | Modify | Update Planning Mode pre-flight step 3 to include `Skill("react-performance")` |
| `README.md` | Modify | One-line tweak to the Execute description so users discover the skill |
| `.claude-plugin/plugin.json` | Modify | Bump version `1.1.0` → `1.2.0` for the release |

---

## Task 1: Create `skills/react-performance.md`

**Files:**
- Create: `skills/react-performance.md`

This is the biggest task — write the full skill file with all 6 sections plus the measurement appendix.

- [ ] **Step 1: Verify the file does not exist**

Run: `ls C:/Users/regid/Desktop/noxadevteam-plugin/skills/react-performance.md 2>&1`
Expected: file not found error (we're creating, not modifying).

- [ ] **Step 2: Write the file with the full content**

Use the Write tool to create `C:/Users/regid/Desktop/noxadevteam-plugin/skills/react-performance.md` with this EXACT content (everything between the BEGIN/END markers below, not including the markers themselves):

```
BEGIN FILE CONTENT
---
name: react-performance
description: React render-performance decision framework. Use BEFORE writing, reviewing, or modifying any React component. Covers re-render causes, useMemo/useCallback/React.memo decision rules, cheaper alternatives, and measurement tools.
---

# React Performance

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
6. **Split contexts.** A single Context with `{ user, theme, settings, cart }` causes every consumer to re-render when any field changes. Split into 4 Contexts so consumers only re-render on changes they care about.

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
END FILE CONTENT
```

When writing the file, do NOT include the `BEGIN FILE CONTENT` and `END FILE CONTENT` markers, and do NOT include the surrounding triple-backtick code fence. The file content starts with `---` (the frontmatter) and ends with the final triple-backtick block (the build-mode output template).

- [ ] **Step 3: Verify the file was written correctly**

Run these grep checks:
- `grep -c "^## " skills/react-performance.md` — expect at least 9 (When to invoke, 5 causes, decision tree, useMemo, useCallback, React.memo, alternatives, measurement, anti-patterns, output sections — at least 9 H2 headings)
- `grep -n "^name: react-performance" skills/react-performance.md` — expect 1 match on line 2 of frontmatter
- `grep -n "decision tree" skills/react-performance.md` — expect at least 2 matches
- `grep -n "useMemo" skills/react-performance.md` — expect at least 5 matches
- `grep -n "useCallback" skills/react-performance.md` — expect at least 5 matches
- `grep -n "React.memo" skills/react-performance.md` — expect at least 5 matches
- `grep -n "useTransition" skills/react-performance.md` — expect at least 1 match
- `grep -n "useDeferredValue" skills/react-performance.md` — expect at least 1 match
- `grep -n "Profiler" skills/react-performance.md` — expect at least 1 match (case-sensitive)

If any check fails, re-write the file and re-verify before committing.

- [ ] **Step 4: Validate frontmatter parses cleanly**

Open the file and confirm:
- Line 1: `---`
- Line 2: `name: react-performance`
- Line 3: `description:` followed by a single-line description
- Line 4: `---`
- Line 5: blank
- Line 6+: the `# React Performance` heading and content

Compare structure to `skills/react-best-practices.md` (a sibling skill) — the frontmatter shape must match.

- [ ] **Step 5: Commit**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add skills/react-performance.md
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Add react-performance skill with memoization decision framework"
```

---

## Task 2: Wire Jazelei to invoke `react-performance` as MANDATORY

**Files:**
- Modify: `commands/agents/jazelei.md`

- [ ] **Step 1: Find the existing MANDATORY plugins block**

In `commands/agents/jazelei.md`, locate the block titled `**Plugins (MANDATORY, not optional):**` (around line 7). Note the structure:

```
**Plugins (MANDATORY, not optional):**
- You MUST invoke the `frontend-design` skill via the Skill tool **before** writing or modifying ANY JSX, Tailwind, or CSS for a new or changed component. No exceptions.
- Use the `code-simplifier` skill to refine recently modified code for clarity and consistency.
- Use `Context7` MCP for up-to-date library docs (React, Tailwind, Radix, etc.).
- **Skipping `frontend-design` is the #1 cause of generic AI-template output. There is no shortcut.**
```

- [ ] **Step 2: Add the new MANDATORY rule for `react-performance`**

Edit `commands/agents/jazelei.md` to insert one new bullet immediately AFTER the existing `frontend-design` bullet. The new bullet must be:

```
- You MUST invoke the `react-performance` skill via the Skill tool **before** writing, reviewing, or modifying ANY React component. No exceptions.
```

After this edit, the Plugins block should read:

```
**Plugins (MANDATORY, not optional):**
- You MUST invoke the `frontend-design` skill via the Skill tool **before** writing or modifying ANY JSX, Tailwind, or CSS for a new or changed component. No exceptions.
- You MUST invoke the `react-performance` skill via the Skill tool **before** writing, reviewing, or modifying ANY React component. No exceptions.
- Use the `code-simplifier` skill to refine recently modified code for clarity and consistency.
- Use `Context7` MCP for up-to-date library docs (React, Tailwind, Radix, etc.).
- **Skipping `frontend-design` is the #1 cause of generic AI-template output. There is no shortcut.**
```

- [ ] **Step 3: Verify**

Run:
- `grep -n "react-performance" commands/agents/jazelei.md` — expect at least 1 match (the new bullet)
- `grep -c "MUST invoke" commands/agents/jazelei.md` — expect at least 2 (frontend-design rule + new react-performance rule)
- `grep -n "frontend-design" commands/agents/jazelei.md` — confirm still present (not accidentally removed)

- [ ] **Step 4: Commit**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add commands/agents/jazelei.md
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Wire react-performance as MANDATORY in Jazelei persona"
```

---

## Task 3: Update Bryl's Planning Mode pre-flight to invoke `react-performance`

**Files:**
- Modify: `commands/agents/bryl.md`

- [ ] **Step 1: Find the existing Planning Mode pre-flight step 3**

In `commands/agents/bryl.md`, locate the line in Planning Mode → Pre-flight:

```
3. Invoke `Skill("react-best-practices")` and `Skill("typescript-best-practices")` so planning is stack-aware.
```

(It's around line 123 in the current file.)

- [ ] **Step 2: Replace that line**

Replace the exact line above with:

```
3. Invoke `Skill("react-best-practices")`, `Skill("typescript-best-practices")`, and `Skill("react-performance")` so planning is stack-aware AND perf-aware.
```

- [ ] **Step 3: Verify**

Run:
- `grep -n "react-performance" commands/agents/bryl.md` — expect exactly 1 match (the updated Planning Mode line)
- `grep -n "react-best-practices" commands/agents/bryl.md` — confirm still present
- `grep -n "typescript-best-practices" commands/agents/bryl.md` — confirm still present
- `grep -n "perf-aware" commands/agents/bryl.md` — expect 1 match

- [ ] **Step 4: Commit**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add commands/agents/bryl.md
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Add react-performance to Bryl Planning Mode pre-flight"
```

---

## Task 4: Update README and bump plugin version

**Files:**
- Modify: `README.md`
- Modify: `.claude-plugin/plugin.json`

- [ ] **Step 1: Update the Execute description in README.md**

In `README.md`, find this exact line (it's part of the `### Build a new feature` section, currently around line 67):

```
3. **Execute** — Jazelei (frontend) + Omhar (backend) run in parallel on Sonnet. Each invokes `code-reuse-auditor` before writing (no duplicate code), `dead-code-detector` and `file-size-guard` after (no dead code, no >1000-line files).
```

Replace with:

```
3. **Execute** — Jazelei (frontend) + Omhar (backend) run in parallel on Sonnet. Each invokes `code-reuse-auditor` before writing (no duplicate code). Jazelei also invokes `frontend-design` and `react-performance` per component (design quality + render-perf decisions). After writing: `dead-code-detector` and `file-size-guard` (no dead code, no >1000-line files).
```

- [ ] **Step 2: Bump version in plugin.json**

In `.claude-plugin/plugin.json`, find:

```
  "version": "1.1.0",
```

Replace with:

```
  "version": "1.2.0",
```

- [ ] **Step 3: Verify**

Run:
- `grep -n "react-performance" README.md` — expect at least 1 match
- `grep -n "\"version\": \"1.2.0\"" .claude-plugin/plugin.json` — expect 1 match
- `grep -n "\"version\": \"1.1.0\"" .claude-plugin/plugin.json` — expect 0 matches (the old version is gone)

- [ ] **Step 4: Commit both files together (single commit, the README + version bump are one release unit)**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add README.md .claude-plugin/plugin.json
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Document react-performance in README and bump plugin to 1.2.0"
```

---

## Task 5: End-to-end smoke check (manual)

**Files:**
- None changed — verification only.

This is a manual user-driven task. Unlike `/noxa-extend`, the `react-performance` skill doesn't introduce a new slash command — it's invoked by Jazelei and Bryl via the `Skill` tool. So the smoke check is lighter:

- [ ] **Step 1: Reload the plugin or restart Claude Code**

In Claude Code, run `/plugin` → Installed tab → noxadevteam → Update now. Confirm version reads `1.2.0` after update.

(If the version doesn't roll over, fully exit Claude Code and reopen.)

- [ ] **Step 2: Confirm the skill loads in the available-skills list**

In a new Claude Code session, the system prompt's available-skills list should now include `noxadevteam:react-performance` (or similar namespaced form). Type `/` and look for autocomplete; if the slash command browser surfaces skills by name, search for `react-performance`. If it does NOT surface skills (skills aren't slash-commands), proceed to Step 3.

- [ ] **Step 3: Invoke Jazelei directly and confirm she invokes the new skill**

In a project with at least one React component, run:

```
/jazelei review <path-to-a-react-component>
```

Expected:
- Jazelei's output should include a `Render-perf` finding bucket (even if "no issues")
- Or, she should explicitly mention invoking `Skill('react-performance')` somewhere in her output

If Render-perf isn't mentioned, the persona wiring may have a gap — re-check Task 2 step 2.

- [ ] **Step 4: Invoke Bryl in planning context and confirm perf-awareness**

Run:

```
/bryl plan a feature: a settings page with a long preferences list (100+ rows) and a search input that filters it client-side
```

Expected:
- Bryl's plan output should mention list virtualization and/or `useDeferredValue` and/or `useTransition` for the search-driven filter — these are exactly the cases react-performance teaches him to flag.

If perf considerations are completely absent from a plan that obviously needs them, Task 3 wiring may have a gap.

- [ ] **Step 5: Document the smoke check outcome**

Note in chat (no file needed):
- Did Jazelei mention Render-perf? Y/N
- Did Bryl flag list-perf concerns in the planning test? Y/N
- Any unexpected output, errors, or missing artifacts?

If both checks pass, the skill is live and wired correctly. If either fails, return to the relevant task and patch the persona wiring (not the skill content — the content is well-tested by static review).
