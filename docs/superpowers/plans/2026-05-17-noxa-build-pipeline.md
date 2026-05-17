# `/noxa-build` Pipeline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the `/noxa-build` end-to-end pipeline command (Plan → Execute → Review → Test) with 6 new skills, 5 persona edits, and supporting docs.

**Architecture:** A new `commands/noxa-build.md` orchestrator spawns existing personas across 4 phases with one human checkpoint after planning. Capabilities live in 6 standalone `skills/*.md` files loaded on demand. Bryl plans on Opus 4.7; Jazelei + Omhar execute on Sonnet; Custodio + Franco + Gemini review; Franco runs Playwright. Backwards-compatible — only additions to existing persona files; no behavior changes to existing commands.

**Tech Stack:** Claude Code plugin (markdown commands + skills + agent persona files), Mermaid diagrams in plan.md, Playwright MCP for E2E.

**Spec reference:** `docs/superpowers/specs/2026-05-17-noxa-build-pipeline-design.md`

---

## File Structure

### New files (7)
- `commands/noxa-build.md` — master orchestrator command
- `skills/react-best-practices.md` — knowledge skill
- `skills/typescript-best-practices.md` — knowledge skill
- `skills/code-reuse-auditor.md` — procedural skill, PRE-WRITE
- `skills/dead-code-detector.md` — procedural skill, POST-WRITE
- `skills/file-size-guard.md` — procedural skill, POST-WRITE
- `skills/playwright-e2e.md` — procedural skill, TEST phase

### Edited files (7)
- `commands/agents/bryl.md` — add Planning Mode
- `commands/agents/omhar.md` — add Mode B (Build)
- `commands/agents/jazelei.md` — add 3 skill-result lines to Mode B
- `commands/agents/franco.md` — add Mode B (Test Authoring)
- `commands/franco.md` — add Bash(npx:*) + Playwright MCP to allowed-tools
- `README.md` — document `/noxa-build`
- `.gitignore` — add `.noxa/*/artifacts/`

### File responsibilities
- **Skills** are isolated knowledge/procedure units loaded by agents on demand. Each is self-contained.
- **Persona edits** only *add* sections; never modify or remove existing ones.
- **Master command** is the only orchestration logic; agents and skills know nothing about pipeline structure.

---

## Phase A — Pre-flight

### Task A1: Verify repo state and branch

- [ ] **Step 1: Check working tree is clean**

Run: `git status`
Expected: `nothing to commit, working tree clean` (or only this plan file modified — that's fine)

- [ ] **Step 2: Confirm we're on main**

Run: `git branch --show-current`
Expected: `main`

- [ ] **Step 3: Create skills directory if it doesn't exist**

Run: `mkdir -p skills`
Expected: directory exists (no error)

---

## Phase B — Skill files

Six skills, each its own task and commit. Order doesn't matter functionally — they're independent — but written in this order for review continuity.

### Task B1: skills/react-best-practices.md

**Files:**
- Create: `skills/react-best-practices.md`

- [ ] **Step 1: Write the skill file**

```markdown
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
```

- [ ] **Step 2: Verify file exists and parses**

Run: `git status skills/react-best-practices.md`
Expected: shows as untracked

Read the file back and confirm it has:
- YAML frontmatter with `name:` and `description:` fields
- All section headings present (When to invoke, Hooks correctness, etc.)

- [ ] **Step 3: Commit**

```bash
git add skills/react-best-practices.md
git commit -m "Add skills/react-best-practices: React 18+ patterns for /noxa-build

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

### Task B2: skills/typescript-best-practices.md

**Files:**
- Create: `skills/typescript-best-practices.md`

- [ ] **Step 1: Write the skill file**

```markdown
---
name: typescript-best-practices
description: TypeScript strictness rules to enforce. Use when planning a TypeScript feature or before writing/modifying any .ts/.tsx file.
---

# TypeScript Best Practices

## When to invoke
- Planning a TypeScript feature (Bryl, /noxa-build Phase 1)
- Before writing or modifying any .ts/.tsx file (Jazelei, Omhar, Phase 2)
- During code review (any reviewer, Phase 3)

## No escape hatches
- **No `any`.** Use `unknown` and narrow.
- **No `as any`.** No `as unknown as X`. If you genuinely cannot type something, document why in a one-line comment.
- **No non-null assertion `!`.** Narrow with `if (x === null) throw …` or `x ?? defaultValue`.
- **No `// @ts-ignore` / `// @ts-expect-error` without a one-line justification comment** linking to the underlying issue.

## Type narrowing
- **Discriminated unions over optional-field soup.**
  ```ts
  // Bad
  type Result = { ok?: boolean; data?: T; error?: Error };

  // Good
  type Result<T> = { ok: true; data: T } | { ok: false; error: Error };
  ```
- **Exhaustive switches with `never` check.**
  ```ts
  function assertNever(x: never): never { throw new Error(`Unhandled: ${x}`); }
  switch (kind) {
    case "a": return …;
    case "b": return …;
    default:  return assertNever(kind);
  }
  ```

## Inference over annotation
- **`satisfies` over annotation** when you want inference *and* a constraint.
  ```ts
  const config = { port: 3000, host: "localhost" } satisfies ServerConfig;
  // config.port is `number` (inferred), still checked against ServerConfig
  ```
- **No redundant annotations.** `const x: string = "y"` — drop the annotation.

## Branded types for IDs
- IDs of different entities are different types, not all `string`:
  ```ts
  type UserId = string & { readonly __brand: "UserId" };
  type PostId = string & { readonly __brand: "PostId" };
  ```
- A function that takes `UserId` must reject `PostId` at compile time.

## No enums
- **Use literal unions or `as const` objects.** Enums have runtime cost and odd type behavior.
  ```ts
  // Bad
  enum Status { Active, Inactive }

  // Good
  const Status = { Active: "active", Inactive: "inactive" } as const;
  type Status = (typeof Status)[keyof typeof Status];
  ```

## React types
- **`ReactNode`** for anything renderable (string, number, JSX, array, null).
- **`ReactElement`** for *only* a JSX element (rare; usually `ReactNode` is right).
- **`JSX.Element`** is what JSX expressions evaluate to; use as return type of components.
- **Props type after `React.FC` debate is settled:** prefer explicit `function Foo(props: Props): JSX.Element` over `React.FC<Props>` — clearer, no implicit `children`.

## Strict mode
- `tsconfig.json` MUST have:
  ```json
  { "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true,
    "exactOptionalPropertyTypes": true
  } }
  ```

## Anti-patterns to reject
- `Function` or `Object` as a type — use a specific signature or `Record<string, unknown>`.
- `any[]` as parameter — use `unknown[]` and narrow.
- `as` for "I know better than the compiler" without a one-line comment.
- Optional fields used where a discriminated union would model the state better.
- `enum` in new code.
```

- [ ] **Step 2: Verify file exists and parses**

Read the file back, confirm frontmatter and all section headings present.

- [ ] **Step 3: Commit**

```bash
git add skills/typescript-best-practices.md
git commit -m "Add skills/typescript-best-practices: strictness rules for /noxa-build

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

### Task B3: skills/code-reuse-auditor.md

**Files:**
- Create: `skills/code-reuse-auditor.md`

- [ ] **Step 1: Write the skill file**

```markdown
---
name: code-reuse-auditor
description: Scan the codebase for existing reusable code before writing new code. Use BEFORE creating any new component, util, hook, or style. Returns REUSE / EXTEND / BUILD NEW verdict.
---

# Code Reuse Auditor

## When to invoke
**Before** writing any new component, util, hook, style, or module. This is the #1 defense against duplicate code and dead CSS in the codebase.

Called by Jazelei and Omhar in /noxa-build Phase 2 once per intended new artifact.

## Procedure

### Step 1: Restate the intent
In one sentence, what are you about to build? Example: "A primary CTA button with loading state."

### Step 2: Search by artifact type

**For a UI component:**
- `Glob` patterns: `**/components/**/*.{tsx,jsx}`, `**/ui/**/*.{tsx,jsx}`
- `Grep` for component names that match the purpose: `Button|Cta|Action` for a button
- `Grep` for the JSX role: `role="button"`, `<button`, `forwardRef` patterns
- Check design-system / token folders: `theme/`, `tokens/`, `styles/`, `tailwind.config.*`

**For a utility function:**
- `Glob`: `**/{utils,lib,helpers}/**/*.ts`
- `Grep` for the verb: `format|parse|debounce|throttle|clamp` etc.

**For a hook:**
- `Glob`: `**/hooks/use*.ts`, `**/use*.ts`
- `Grep` for the concept: `useDebounce|useDeferred|useLocalStorage` etc.

**For a style or design token:**
- Read the tailwind config, theme file, or `:root` CSS variables
- Grep for existing utility class patterns

**For a backend handler / route:**
- `Glob`: `**/{routes,handlers,controllers,api}/**/*.ts`
- `Grep` for the resource: `users|orders|payments` etc.

### Step 3: Score matches
For each candidate found, assess:
- **Exact match** — same purpose, same shape → REUSE
- **Partial match** — same purpose, slightly different shape (props/variants) → EXTEND
- **Concept overlap only** — superficial similarity, different purpose → not a match

### Step 4: Emit the verdict

One of:

**REUSE**
```
Verdict: REUSE
Existing: <path/to/existing.tsx>:<line>
Why: <one-line justification>
Action: Import and use the existing implementation. Do NOT create a new file.
```

**EXTEND**
```
Verdict: EXTEND
Existing: <path/to/existing.tsx>:<line>
Why: <one-line justification>
Action: Add prop `<prop>` (or variant `<variant>`) to the existing component.
        Do NOT create a parallel implementation.
Diff sketch: <2-5 lines showing the proposed extension>
```

**BUILD NEW**
```
Verdict: BUILD NEW
Searched: <list of paths/patterns checked>
Why: <one-line justification — what's actually missing>
Action: Build at <proposed-path>. Cite this verdict in the Build mode rationale.
```

### Step 5: Citation requirement
The agent's Build mode output MUST include the verdict block above in its "Code-reuse-auditor verdict" field. Reviewers will check it during Phase 3.

## Anti-patterns this skill prevents
- Creating a second `Button` because the agent didn't grep for the first.
- Writing new Tailwind utility classes when design tokens cover them.
- Duplicating a `formatDate` util in two folders.
- Adding parallel API handlers for the same resource.
- Writing new CSS files when the project uses utility-first styles.
```

- [ ] **Step 2: Verify file**

Read back, confirm frontmatter + all 5 procedure steps present.

- [ ] **Step 3: Commit**

```bash
git add skills/code-reuse-auditor.md
git commit -m "Add skills/code-reuse-auditor: pre-write reuse check for /noxa-build

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

### Task B4: skills/dead-code-detector.md

**Files:**
- Create: `skills/dead-code-detector.md`

- [ ] **Step 1: Write the skill file**

```markdown
---
name: dead-code-detector
description: Find unused exports, unused params, unused imports, dead branches, orphan TODOs. Use AFTER writing or modifying code, before commit.
---

# Dead Code Detector

## When to invoke
**After** writing or modifying any code, BEFORE marking a phase or commit complete.

Called by:
- Jazelei and Omhar at the end of /noxa-build Phase 2
- Reviewers as an audit verification pass in Phase 3 (and in /noxadevteam reviews)

## Procedure

### Step 1: Identify changed files
Run: `git diff --name-only` (uncommitted) or `git diff --name-only HEAD~1` (last commit).
Filter to source files (`.ts`, `.tsx`, `.js`, `.jsx`, `.py`, etc.).

### Step 2: Run the static analyzer if available
Try in this order, use the first that succeeds:
1. `npx ts-prune` — fastest, surfaces unused exports.
2. `npx knip` — broader (unused exports, files, deps).
3. `npx tsc --noEmit --strict` — catches unused params if `noUnusedParameters` is on.

If none available, fall back to manual greps below.

### Step 3: Manual scan for each changed file

**Unused exports:** For each `export` in the file, run `Grep` for the symbol name across the codebase (excluding the file itself). If zero matches → flag.

**Unused imports:** Check for imports whose names don't appear in the file body.

**Unused params:** For each function param, check it's referenced in the body. Skip if prefixed with `_` (convention for intentional unused).

**Commented-out code blocks >3 consecutive lines:** Grep for `//.*` / `/\\*` blocks; flag if a block is >3 lines and looks like commented-out code (has variable assignments, function calls, JSX).

**Orphan TODOs:** Grep for `TODO|FIXME|XXX|HACK` markers; flag any without a ticket reference (e.g., `TODO(#123)` or `TODO(user)`).

### Step 4: Auto-removal (safe items only)

Safe to auto-remove without asking:
- Unused imports
- Unused params (rename to `_<name>` if function signature is part of an interface; otherwise delete)

NOT safe to auto-remove (flag for human decision):
- Unused exports (might be public API)
- Commented-out code blocks (might be reference material)
- Orphan TODOs (might be intentional reminders)
- Entire unused files

### Step 5: Emit the report

```
## Dead-code report (<file count> files scanned)

### Auto-removed (safe)
- <path>:<line> — unused import `<name>`
- <path>:<line> — unused param `<name>` (renamed to `_<name>`)

### Flagged for human decision
- <path>:<line> — unused export `<name>` (zero references in codebase)
- <path>:<line>-<line> — commented-out block (<lines> lines)
- <path>:<line> — orphan TODO without ticket ref

### Tool used
<ts-prune | knip | tsc | manual>
```

If everything is clean: `## Dead-code report: clean (<N> files scanned, 0 findings)`.

## Anti-patterns this skill prevents
- Shipping unused exports that bloat bundle size.
- Leaving commented-out code that misleads future readers.
- Accumulating untracked TODOs that never get addressed.
- Importing modules that aren't actually used.
```

- [ ] **Step 2: Verify file**

Read back, confirm sections present.

- [ ] **Step 3: Commit**

```bash
git add skills/dead-code-detector.md
git commit -m "Add skills/dead-code-detector: post-write audit for /noxa-build

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

### Task B5: skills/file-size-guard.md

**Files:**
- Create: `skills/file-size-guard.md`

- [ ] **Step 1: Write the skill file**

```markdown
---
name: file-size-guard
description: Enforce file size limits — 500 lines warn, 1000 lines block. Use AFTER any file write to suggest splits before files become unmaintainable.
---

# File Size Guard

## When to invoke
**After** writing or modifying any source file, BEFORE marking a phase or commit complete.

Called by:
- Jazelei and Omhar at the end of /noxa-build Phase 2
- Reviewers as audit verification in Phase 3

## Thresholds
| Lines (non-blank, non-comment) | Verdict | Action                            |
|--------------------------------|---------|-----------------------------------|
| 0–499                          | OK      | None                              |
| 500–999                        | WARN    | Suggest split; agent decides       |
| ≥1000                          | BLOCK   | Agent MUST split before commit     |

## Counting rules
- Count lines that contain code.
- Skip blank lines.
- Skip pure comment lines (lines whose only non-whitespace content is `//`, `#`, `/*…*/`, etc.).
- Do not skip JSX or template strings — those are code.

Quick count command:
- TypeScript/JavaScript: `grep -cvE '^\s*(//|/\*|\*|$)' <file>`
- Python: `grep -cvE '^\s*(#|$)' <file>`

## Procedure

### Step 1: Identify changed files
`git diff --name-only` then filter to source files.

### Step 2: Count and classify
For each file, run the count command above. Classify into OK / WARN / BLOCK.

### Step 3: For WARN files, suggest splits
Look at the file's structure:
- **Multiple sub-components in one file** → extract each to `<File>/<Sub>.tsx`, leave `<File>/index.tsx` as the barrel.
- **Component + many hooks** → extract hooks to `hooks/use<Name>.ts`.
- **Component + large type definitions** → extract types to co-located `types.ts`.
- **Component + large constant tables** → extract to co-located `constants.ts`.

### Step 4: For BLOCK files, split before continuing
Agent MUST execute the split. Procedure:
1. Identify natural seams (sub-components, hooks, types, constants).
2. Create new file(s) for each seam.
3. Move code with proper imports.
4. Verify the original file is now <1000 lines.
5. Run type-check: `npx tsc --noEmit` to confirm no breakage.

### Step 5: Emit the report

```
## File-size report

### Block (must split)
- <path> — <N> lines — suggested split: <strategy>

### Warn (consider split)
- <path> — <N> lines — suggested split: <strategy>

### OK
<count> files under 500 lines.
```

If all OK: `## File-size report: clean (<N> files, all under 500 lines)`.

## Anti-patterns this skill prevents
- Files that grow past 1000 lines and become unmaintainable.
- "Just one more thing" additions that push a file from 600 to 1200 without anyone noticing.
- Components doing 5 jobs because they were never split.
```

- [ ] **Step 2: Verify file**

Read back, confirm sections.

- [ ] **Step 3: Commit**

```bash
git add skills/file-size-guard.md
git commit -m "Add skills/file-size-guard: 500/1000 line enforcement for /noxa-build

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

### Task B6: skills/playwright-e2e.md

**Files:**
- Create: `skills/playwright-e2e.md`

- [ ] **Step 1: Write the skill file**

```markdown
---
name: playwright-e2e
description: Generate and run Playwright E2E tests from a plan. Use during /noxa-build Phase 4 to author tests/e2e specs covering golden path, validation errors, loading/empty/error states, and auth/permission cases.
---

# Playwright E2E

## When to invoke
- During /noxa-build Phase 4 (Franco)
- Whenever generating new E2E specs for a feature

## Prerequisites
- Playwright installed in the project: check `package.json` for `@playwright/test`. If missing, scaffold via `npm init playwright@latest` (interactive — confirm with user before running in /noxa-build).
- `tests/e2e/` directory exists or will be created.
- Dev server can be started — check `package.json` for `dev` script.

## Procedure

### Step 1: Read the plan
Open `.noxa/<slug>/plan.md` and locate:
- "User Flow" Mermaid diagram → identifies the golden path.
- "Test scenarios" section → enumerates required cases.

### Step 2: Match existing patterns
List `tests/e2e/` if it exists. Read 1–2 existing specs to identify:
- Page Object Model (POM) usage or inline selectors.
- Fixture patterns (auth helpers, test data).
- Base URL convention.
- Wait/assertion idioms (`expect(locator).toBeVisible()` vs `waitForSelector`).

Match the existing style. Do NOT introduce a new convention.

### Step 3: Generate the spec file

Create `tests/e2e/<slug>.spec.ts` with this structure:

```ts
import { test, expect } from "@playwright/test";

test.describe("<feature description>", () => {
  test("golden path: <one-line description>", async ({ page }) => {
    await page.goto("/<starting-route>");
    // <steps for happy path>
    await expect(page.getByRole("<role>", { name: "<accessible name>" })).toBeVisible();
  });

  test("validation error: <case>", async ({ page }) => {
    // <trigger invalid input>
    await expect(page.getByText("<expected error message>")).toBeVisible();
  });

  test("loading state shows briefly", async ({ page }) => {
    // <trigger slow request via route interception>
    await page.route("**/api/<endpoint>", route => setTimeout(() => route.continue(), 500));
    // <assert skeleton or spinner visible>
  });

  test("empty state when no data", async ({ page }) => {
    await page.route("**/api/<endpoint>", route => route.fulfill({ json: [] }));
    await expect(page.getByText("<empty state copy>")).toBeVisible();
  });

  test("error state when request fails", async ({ page }) => {
    await page.route("**/api/<endpoint>", route => route.fulfill({ status: 500 }));
    await expect(page.getByRole("alert")).toBeVisible();
  });

  // If feature has auth gates:
  test("redirects unauthenticated users to login", async ({ page }) => {
    await page.goto("/<protected-route>");
    await expect(page).toHaveURL(/\/login/);
  });
});
```

### Step 4: Selector discipline
- Prefer `getByRole`, `getByLabel`, `getByText` — accessibility-aligned.
- Use `data-testid` only when semantic selectors are impossible.
- Avoid CSS class selectors (brittle to refactors).

### Step 5: Run the tests

```bash
npx playwright test tests/e2e/<slug>.spec.ts --reporter=line
```

If a dev server is needed and Playwright config has `webServer` set, Playwright will start it. Otherwise the test author must ensure it's running.

### Step 6: Diagnose failures
For each failing test:
1. Read the assertion that failed.
2. Capture screenshot: `--screenshot=only-on-failure` (default in most configs).
3. Classify:
   - **Real bug** (implementation doesn't match plan) → flag in report; do NOT modify the test to pass.
   - **Selector drift** (UI changed but test didn't) → fix the selector.
   - **Timing/flake** (passes on rerun) → flag as flaky; add `await expect(...).toBeVisible({ timeout: 5000 })` rather than `page.waitForTimeout`.
   - **Test bug** (assertion wrong) → fix.

### Step 7: Emit the report to `.noxa/<slug>/test-report.md`

```
# Test Report: <slug>

**Outcome:** PASS (n/n) | FAIL (m/n)
**Spec:** tests/e2e/<slug>.spec.ts

## Results
| Test | Status | Duration | Notes |
|------|--------|----------|-------|
| golden path | ✅ PASS | 2.3s | |
| validation error | ✅ PASS | 1.1s | |
| loading state | ❌ FAIL | 5.0s | Skeleton not shown; real bug — see screenshot |
| empty state | ✅ PASS | 0.9s | |
| error state | ✅ PASS | 1.0s | |

## Failures
### loading state shows briefly
**Diagnosis:** Real bug — component renders nothing during loading instead of skeleton.
**Suggested fix:** Add `if (isLoading) return <Skeleton />` to <component> at <path>.
**Screenshot:** .noxa/<slug>/artifacts/loading-state-failed.png

## Flaky tests
None.
```

## Anti-patterns this skill prevents
- Tests that "just check the page loads" with no real assertions.
- Brittle CSS selectors that break on refactor.
- Tests that pass because they wait for nothing in particular (`waitForTimeout`).
- Modifying tests to make them pass when there's a real bug.
- Skipping non-golden-path scenarios.
```

- [ ] **Step 2: Verify file**

Read back, confirm all 7 procedure steps present.

- [ ] **Step 3: Commit**

```bash
git add skills/playwright-e2e.md
git commit -m "Add skills/playwright-e2e: test authoring + run procedure for /noxa-build

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Phase C — Persona edits

### Task C1: Add Planning Mode to commands/agents/bryl.md

**Files:**
- Modify: `commands/agents/bryl.md` — append new section

- [ ] **Step 1: Read current state**

Read `commands/agents/bryl.md` to identify the last section's closing line. Pick a stable insertion point (end of file is safest).

- [ ] **Step 2: Append Planning Mode section**

Use `Edit` with `old_string` = last 2-3 lines of the file (to anchor uniquely), `new_string` = those same lines + a blank line + the new section:

```markdown

---

## Planning Mode (invoked by /noxa-build Phase 1)

When invoked from `/noxa-build` Phase 1, you are the technical planner.

### Pre-flight (MANDATORY before writing plan.md)
1. Read `.noxa/<slug>/inputs/` for prior context.
2. Run `git ls-files | head -50`, read `package.json`, and skim 2-3 representative existing source files to understand framework, design system, and existing patterns.
3. Invoke `Skill("react-best-practices")` and `Skill("typescript-best-practices")` so planning is stack-aware.

### Output structure — produce `.noxa/<slug>/plan.md` with EXACTLY this skeleton:

```
# Plan: <feature>

## Scope & Non-goals
- In scope: <bullet list>
- Non-goals (explicitly out): <bullet list>

## ERD (Mermaid)
\`\`\`mermaid
erDiagram
    EXAMPLE_ENTITY {
        string id PK
        string name
    }
\`\`\`

## User Flow (Mermaid)
\`\`\`mermaid
flowchart TD
    Start --> Action1
    Action1 --> Decision{Valid?}
    Decision -->|Yes| Success
    Decision -->|No| Error
\`\`\`

## Component breakdown (Jazelei's deliverables)
For each component:
- **Name:** `<ComponentName>`
- **File path:** `<src/components/.../File.tsx>`
- **Props sketch:** `{ <prop>: <type>; ... }`
- **Design reference anchor:** <Linear | Stripe | Vercel | Arc | Raycast | Mercury | Apple HIG>
- **Preliminary verdict:** REUSE `<path>` | EXTEND `<path>` | NEW
  (code-reuse-auditor confirms during execution)

## Backend breakdown (Omhar's deliverables)
For each route/handler/migration:
- **Path:** `<src/api/.../route.ts>` or `<migrations/...sql>`
- **Request shape:** `{ ... }`
- **Response shape:** `{ ... }`
- **Data model touch points:** <tables / columns affected>

## File-by-file task list (ordered)
1. <path> — <one-line description>
2. <path> — <one-line description>
...

## Test scenarios (Franco's Phase 4 input)
- Golden path: <description>
- Validation errors: <list>
- Loading state: <expected UI>
- Empty state: <expected UI>
- Error state: <expected UI>
- Auth/permission cases: <list, or "N/A">

## Risks & scope-creep watch
- <Risk>: <mitigation>
- <Scope creep candidate>: <how to recognize, when to reject>
```

### Discipline rules
- The plan MUST be concrete: real file paths, real type sketches, real test scenarios. No "TBD".
- Reference anchors are mandatory — every component must cite a design reference, never "make it look nice".
- If the feature is too vague to plan, say so explicitly and ask the user to clarify before producing plan.md.
```

- [ ] **Step 3: Verify both old and new sections present**

Read the modified file. Confirm:
- Original "Outputs" / "Boundaries" sections still present.
- New "Planning Mode" section present at end.

- [ ] **Step 4: Commit**

```bash
git add commands/agents/bryl.md
git commit -m "Bryl: add Planning Mode for /noxa-build Phase 1

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

### Task C2: Add Mode B (Build) to commands/agents/omhar.md

**Files:**
- Modify: `commands/agents/omhar.md` — append Mode B to Outputs section

- [ ] **Step 1: Read current state**

Read `commands/agents/omhar.md`. Locate the `## Outputs` section. Identify where the current output block ends (likely the closing backticks of the code block, followed by `## Boundaries` or similar).

- [ ] **Step 2: Insert Mode B after the existing Outputs block**

Use `Edit` with `old_string` anchored to the existing Outputs section's closing fence + the heading that follows, and `new_string` inserting Mode A label + Mode B between them:

Pattern (adjust to actual file structure):

`old_string`:
````
```

## Boundaries
````

`new_string`:
````
```

### Mode B — Build / Improve (invoked by /noxa-build Phase 2)

When invoked from `/noxa-build` Phase 2 (or directly asked to implement), default to Mode B output instead of the review table.

MANDATORY skill order:
1. `Skill("code-reuse-auditor")` BEFORE writing any new file or function
2. Write the code
3. `Skill("dead-code-detector")` AFTER writing
4. `Skill("file-size-guard")` AFTER writing

```
## Omhar's Backend Implementation

**Code-reuse-auditor verdict:** [REUSE / EXTEND / NEW] — cite path + rationale
**Skills invoked:** code-reuse-auditor (pre), dead-code-detector (post), file-size-guard (post)

### Implementation
[Complete files — handlers, migrations, types, tests. Paste-ready, not snippets.]

### API contract (for Jazelei to bind to)
[Request/response shapes per endpoint:
  - Method + path
  - Request body schema
  - Response body schema
  - Error responses]

### Data model changes
[Migration summary if any: tables added, columns added, indexes added]

### Dead-code report
[from dead-code-detector]

### File-size report
[from file-size-guard]
```

## Boundaries
````

- [ ] **Step 3: Verify**

Read modified file. Confirm Mode A (the original Outputs block), Mode B (the new block), and the existing Boundaries section are all present in that order.

- [ ] **Step 4: Commit**

```bash
git add commands/agents/omhar.md
git commit -m "Omhar: add Mode B (Build) for /noxa-build Phase 2

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

### Task C3: Add 3 skill-result lines to Jazelei's Mode B in commands/agents/jazelei.md

**Files:**
- Modify: `commands/agents/jazelei.md` — extend existing Mode B output template

- [ ] **Step 1: Read current state**

Read `commands/agents/jazelei.md`. Locate the existing `### Mode B — Build / Improve` section (added in a previous commit). Identify its output template block.

- [ ] **Step 2: Add skill-result fields**

The current Mode B template likely has lines like `**Reference anchor:**`, `**Skill invoked:**`, etc. Insert 3 new fields.

Use `Edit` with `old_string` = the existing `**Skill invoked:**` line, `new_string` = that line + 1 new line after for the auditor verdict + the existing "Implementation" block must be followed by 2 more fields before "What makes this Lovable":

For the auditor verdict, insert after `**Skill invoked:**`:

`old_string`:
```
**Skill invoked:** `frontend-design`
```

`new_string`:
```
**Skill invoked:** `frontend-design`
**Code-reuse-auditor verdict:** [REUSE / EXTEND / NEW] — cite path + rationale
**Post-write skills:** dead-code-detector + file-size-guard
```

Then add the report fields. Locate `### What makes this *Lovable*` (or the section that follows Implementation):

`old_string`:
```
### What makes this *Lovable* (not just functional)
```

`new_string`:
```
### Dead-code report
[from dead-code-detector]

### File-size report
[from file-size-guard]

### What makes this *Lovable* (not just functional)
```

- [ ] **Step 3: Verify**

Read modified file. Confirm both insertions present, and no existing content was removed.

- [ ] **Step 4: Commit**

```bash
git add commands/agents/jazelei.md
git commit -m "Jazelei: wire Mode B to code-reuse-auditor and post-write skills

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

### Task C4: Add Mode B (Test Authoring) to commands/agents/franco.md

**Files:**
- Modify: `commands/agents/franco.md` — append Mode B

- [ ] **Step 1: Read current state**

Read `commands/agents/franco.md`. Locate the Outputs section.

- [ ] **Step 2: Add Mode B section**

Insert Mode B parallel to how Omhar's was structured. Use `Edit` with `old_string` anchored at the end of the existing Outputs block + the next heading:

Pattern (adjust to actual file):

`old_string`:
````
```

## Boundaries
````

`new_string`:
````
```

### Mode B — Test Authoring (invoked by /noxa-build Phase 4)

When invoked from `/noxa-build` Phase 4, you are the E2E test author and runner.

MANDATORY before generating tests:
1. Read `.noxa/<slug>/plan.md` (especially "Test scenarios" and "User Flow").
2. Read `tests/e2e/` if it exists, to identify the project's spec conventions.
3. Invoke `Skill("playwright-e2e")` — it contains the full procedure.

```
## Franco's E2E Tests

**Plan scenarios covered:** [list from plan.md]
**Existing test patterns followed:** [POM | inline | fixture style observed]
**Spec generated:** tests/e2e/<slug>.spec.ts

### Test results
[from running: npx playwright test tests/e2e/<slug>.spec.ts --reporter=line]

| Test | Status | Notes |
|------|--------|-------|
| golden path | ✅/❌ | |
| validation error | ✅/❌ | |
| loading state | ✅/❌ | |
| empty state | ✅/❌ | |
| error state | ✅/❌ | |
| (auth case if applicable) | ✅/❌ | |

### Failures (if any)
[Per-test diagnosis: real bug vs selector drift vs timing vs test bug]
[Suggested fixes with file:line]

### Test report written to
`.noxa/<slug>/test-report.md`
```

## Boundaries
````

- [ ] **Step 3: Verify**

Read modified file. Confirm Mode A (original), Mode B (new), Boundaries (existing) all present.

- [ ] **Step 4: Commit**

```bash
git add commands/agents/franco.md
git commit -m "Franco: add Mode B (Test Authoring) for /noxa-build Phase 4

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

### Task C5: Add Playwright MCP + npx to commands/franco.md allowed-tools

**Files:**
- Modify: `commands/franco.md` — update frontmatter `allowed-tools` line

- [ ] **Step 1: Read current state**

Read `commands/franco.md`. Capture the current `allowed-tools:` value verbatim.

- [ ] **Step 2: Replace the allowed-tools line**

Use `Edit` with the exact current value:

`old_string`: the current `allowed-tools: ...` line (read it first)

`new_string`:
```
allowed-tools: Agent, Read, Grep, Glob, Bash(git:*), Bash(npm:*), Bash(npx:*), Bash(ls:*), Edit, Write, LSP, mcp__plugin_playwright_playwright__*
```

(If the current line is already structured differently, adapt — preserve any other tools that were present.)

- [ ] **Step 3: Verify**

Read the file. Confirm:
- Frontmatter still parses (delimiter `---` lines intact).
- New tools present: `Bash(npx:*)` and `mcp__plugin_playwright_playwright__*`.
- All previously allowed tools still present.

- [ ] **Step 4: Commit**

```bash
git add commands/franco.md
git commit -m "Franco solo command: allow npx and Playwright MCP

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Phase D — Master command

### Task D1: Create commands/noxa-build.md orchestrator

**Files:**
- Create: `commands/noxa-build.md`

- [ ] **Step 1: Write the command file**

```markdown
---
description: Plan -> Execute -> Review -> Test a feature end-to-end with Noxa's Dev Team
allowed-tools: Agent, Read, Edit, Write, Grep, Glob, AskUserQuestion, Bash(git:*), Bash(ls:*), Bash(mkdir:*), Bash(npx:*), Bash(npm:*)
argument-hint: <feature description in quotes>
---

# /noxa-build — End-to-end feature pipeline

You are orchestrating Noxa's Dev Team across 4 phases. The user's feature request is in `$ARGUMENTS`.

If `$ARGUMENTS` is empty, ask via `AskUserQuestion`: "What feature would you like to build? (one sentence)".

## Slug derivation
`slug` = lowercase, kebab-case version of the feature description, truncated to ~40 chars.
Example: `"Add Stripe checkout for premium users"` → `add-stripe-checkout-for-premium-users` → `add-stripe-checkout` (truncate at word boundary).

---

## STEP 0 — Initialize

1. Create directories:
   - `mkdir -p .noxa/<slug>/inputs`
   - `mkdir -p .noxa/<slug>/artifacts`
2. Capture context:
   - Run `git status` and `git log -5 --oneline`. Save outputs.
   - Run `git ls-files | wc -l` to gauge codebase size.
3. Write `.noxa/<slug>/inputs/feature.md` with:
   ```
   # Feature Request
   <original $ARGUMENTS>

   ## Captured at start
   - Branch: <current branch>
   - Last 5 commits: <list>
   - Working tree clean: <yes/no>
   ```

---

## STEP 1 — Plan (Bryl, Opus 4.7)

Spawn Bryl as a subagent:

```
Agent({
  description: "Bryl planning <slug>",
  model: "opus",
  prompt: "<read commands/agents/bryl.md and follow it>

           You are invoked in PLANNING MODE for /noxa-build Phase 1.

           Feature: <$ARGUMENTS>
           Inputs:  .noxa/<slug>/inputs/feature.md  (read it)

           Follow your Planning Mode procedure EXACTLY:
             1. Read .noxa/<slug>/inputs/feature.md
             2. Run pre-flight (git ls-files, package.json, sample files)
             3. Invoke Skill('react-best-practices') and Skill('typescript-best-practices')
             4. Produce .noxa/<slug>/plan.md per the exact skeleton in your persona

           Return: path to plan.md + a 5-line summary."
})
```

Read `.noxa/<slug>/plan.md` after Bryl returns.

---

## STEP 2 — Checkpoint (the ONLY human gate)

Display to the user:
- Plan summary (scope + count of components + count of backend tasks + test scenarios).
- Path to the full plan: `.noxa/<slug>/plan.md`.

Ask via `AskUserQuestion`:
- Question: "Approve plan and proceed with execution?"
- Options:
  - **Approve** — continue to Phase 2
  - **Revise** — describe what to change; re-spawn Bryl with revision notes
  - **Cancel** — halt; .noxa/<slug>/ preserved

If **Revise**:
- Ask: "What would you like changed in the plan?"
- Re-spawn Bryl with: original prompt + revision notes + "Update .noxa/<slug>/plan.md in place."
- Re-display, re-ask.
- After 3 revise cycles, ask: "Continue revising or cancel?"

If **Cancel**:
- Output: "Pipeline cancelled. Artifacts preserved at .noxa/<slug>/."
- Halt.

If **Approve**: continue to STEP 3.

---

## STEP 3 — Execute (Jazelei + Omhar, Sonnet, parallel)

Read `.noxa/<slug>/plan.md` and determine work split:
- `has_frontend_work` = true if "Component breakdown" section has any tasks (non-empty list)
- `has_backend_work`  = true if "Backend breakdown"  section has any tasks

Spawn BOTH agents in a SINGLE message (parallel):

```
[when has_frontend_work]
Agent({
  description: "Jazelei building <slug>",
  model: "sonnet",
  prompt: "<read commands/agents/jazelei.md and follow it>

           You are invoked in MODE B (Build) for /noxa-build Phase 2.

           Plan: .noxa/<slug>/plan.md  (read fully)
           Your tasks: the 'Component breakdown' section.

           MANDATORY skill order, per component:
             1. Skill('code-reuse-auditor')  BEFORE writing each component
             2. Skill('frontend-design')      BEFORE writing any JSX
             3. Write the component
           After all components are written:
             4. Skill('dead-code-detector')
             5. Skill('file-size-guard')

           Output your Mode B template. Cite the auditor verdict per component.
           Return: paths to files written + Build report (Mode B format)."
})

[when has_backend_work]
Agent({
  description: "Omhar building <slug>",
  model: "sonnet",
  prompt: "<read commands/agents/omhar.md and follow it>

           You are invoked in MODE B (Build) for /noxa-build Phase 2.

           Plan: .noxa/<slug>/plan.md  (read fully)
           Your tasks: the 'Backend breakdown' section.

           MANDATORY skill order, per file:
             1. Skill('code-reuse-auditor')  BEFORE writing
             2. Write the code
           After all files are written:
             3. Skill('dead-code-detector')
             4. Skill('file-size-guard')

           Output your Mode B template. Cite the auditor verdict per file.
           Return: paths to files written + Build report (Mode B format)."
})
```

After both return:
- Write `.noxa/<slug>/execution-report.md` consolidating both Build reports (one section per agent).
- Capture `git diff --stat HEAD` and append to the report.

**Halt condition:** if any agent returned a `file-size-guard` BLOCK that wasn't resolved → display the report and halt before Phase 3.

---

## STEP 4 — Review (Custodio + Franco + Gemini if frontend, Sonnet + Opus for Gemini, parallel)

Determine reviewers:
- Always: Custodio (security), Franco (test plan review only — no test execution yet).
- If `has_frontend_work`: add Gemini.

Spawn in a single message (parallel):

```
Agent({
  description: "Custodio reviewing <slug>",
  model: "sonnet",
  prompt: "<read commands/agents/custodio.md and follow it>
           Plan: .noxa/<slug>/plan.md
           Execution report: .noxa/<slug>/execution-report.md
           Changed files: git diff --stat HEAD
           Produce P0-P3 review. Keep under 500 words."
})

Agent({
  description: "Franco reviewing test plan for <slug>",
  model: "sonnet",
  prompt: "<read commands/agents/franco.md and follow it>
           You are in REVIEW mode (Mode A), NOT Mode B (no test generation yet).
           Plan: .noxa/<slug>/plan.md
           Execution report: .noxa/<slug>/execution-report.md
           Changed files: git diff --stat HEAD
           Review the test scenarios for completeness and the code for testability.
           Produce P0-P3 review. Keep under 500 words."
})

[if has_frontend_work]
Agent({
  description: "Gemini reviewing UI of <slug>",
  model: "opus",
  prompt: "<read commands/agents/gemini.md and follow it>
           Plan: .noxa/<slug>/plan.md
           Execution report: .noxa/<slug>/execution-report.md
           Changed files: git diff --stat HEAD
           Produce P0-P3 design review. Keep under 500 words."
})
```

After all reviewers return:
- Synthesize into `.noxa/<slug>/review.md` grouped by severity (P0 first), with ship verdict (READY / FIX REQUIRED / BLOCKED).
- Also run `dead-code-detector` and `file-size-guard` as orchestrator audit passes (in the main session, no subagent — these skills are cheap to invoke). Append findings to review.md.

**Halt condition:** if any P0 → display review.md and halt before Phase 4 (don't waste tokens on Playwright when code is broken).

---

## STEP 5 — Test (Franco, Sonnet)

Only run if Phase 4 was not halted by P0.

```
Agent({
  description: "Franco testing <slug>",
  model: "sonnet",
  prompt: "<read commands/agents/franco.md and follow it>

           You are invoked in MODE B (Test Authoring) for /noxa-build Phase 4.

           Plan: .noxa/<slug>/plan.md  (read 'Test scenarios')
           Implementation: git diff --stat HEAD (and the files listed there)

           MANDATORY: invoke Skill('playwright-e2e')

           Generate: tests/e2e/<slug>.spec.ts
           Run:      npx playwright test tests/e2e/<slug>.spec.ts --reporter=line
           Write:    .noxa/<slug>/test-report.md

           Return: test pass/fail summary + path to report."
})
```

---

## STEP 6 — Final report

Read all four artifacts:
- .noxa/<slug>/plan.md
- .noxa/<slug>/execution-report.md
- .noxa/<slug>/review.md
- .noxa/<slug>/test-report.md (if Phase 4 ran)

Display to the user:

```
# /noxa-build: <slug> — Complete

## Outcome
**Ship verdict:** READY | FIX REQUIRED | BLOCKED
**Tests:** PASS (n/n) | FAIL (m/n) | NOT RUN

## What was built
- Files changed: <count>  ·  Lines: +<add>/-<del>
- Frontend: <component count>  ·  Backend: <route/handler count>

## Phase artifacts (committed to .noxa/<slug>/)
- plan.md             — Bryl's approved plan
- execution-report.md — Build report
- review.md           — P0-P3 findings + auditor passes
- test-report.md      — Playwright results (if run)

## SLC verdict
| Pillar    | Status | Notes                              |
|-----------|--------|------------------------------------|
| Simple    | ✅/⚠️/❌ | <scope match vs plan.md>           |
| Lovable   | ✅/⚠️/❌ | <polish per Gemini + frontend-design> |
| Complete  | ✅/⚠️/❌ | <all states covered + tests passing>  |

## Action items
[List P0/P1 from review.md + any test failures, each with file:line and fix]

## Suggested next step
- READY:        commit + ship
- FIX REQUIRED: address P0/P1 items, then re-run individual phases as needed
- BLOCKED:      see review.md, decide manually
```

---

## Failure handling

| Failure | Halts at | User sees |
|---|---|---|
| Bryl can't produce plan.md | End of Phase 1 | Bryl's error + raw context |
| User chooses REVISE 3 times | Step 2 | "Continue or cancel?" |
| file-size-guard BLOCK unresolved | End of Phase 2 | execution-report + blocked file path |
| Review finds P0 | End of Phase 3 | review.md, no Phase 4 |
| Playwright fails | End of Phase 4 | test-report with diagnosis |

The pipeline never auto-fixes failures. It produces clear artifacts and lets the user decide.
```

- [ ] **Step 2: Verify file**

Read back. Confirm:
- Frontmatter present and valid (3 `---`-delimited blocks: open, fields, close).
- All 6 STEP sections present (0 through 6 — that's 7 sections actually: Initialize through Final report).
- Slug derivation example present.
- Halt conditions table present.

- [ ] **Step 3: Commit**

```bash
git add commands/noxa-build.md
git commit -m "Add /noxa-build: end-to-end Plan/Execute/Review/Test pipeline

Master orchestrator that runs Bryl (Opus, plan) -> Jazelei+Omhar
(Sonnet, build) -> Custodio+Franco+Gemini (review) -> Franco
(Playwright). One human checkpoint after planning. Halt-on-P0
before test phase. Artifacts under .noxa/<slug>/.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Phase E — Documentation & .gitignore

### Task E1: Update .gitignore for .noxa artifacts

**Files:**
- Modify: `.gitignore`

- [ ] **Step 1: Read current .gitignore**

Read `.gitignore` to confirm it exists and see what's in it.

- [ ] **Step 2: Append .noxa artifacts pattern**

Use `Edit` with `old_string` = last 1-2 lines of current .gitignore (to anchor uniquely), `new_string` = those lines + new entries:

```

# /noxa-build pipeline — keep .md reports tracked, ignore artifacts
.noxa/*/artifacts/
```

- [ ] **Step 3: Verify**

Read back. Confirm:
- New section present.
- `.noxa/*/artifacts/` line present.
- Original .gitignore content unchanged.

- [ ] **Step 4: Commit**

```bash
git add .gitignore
git commit -m ".gitignore: ignore .noxa/*/artifacts (keep .md reports tracked)

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

### Task E2: Document /noxa-build in README.md

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Read current README**

Read `README.md`. Locate the "Usage" section. We'll add a new "End-to-end pipeline" subsection before the existing "Team review" subsection.

- [ ] **Step 2: Insert /noxa-build section**

Use `Edit` with `old_string` = the `### Team review (coordinated multi-agent)` line and a few lines before/after for unique anchoring, `new_string` = the new subsection + the existing one:

`old_string`:
```
## Usage

### Team review (coordinated multi-agent)
```

`new_string`:
```
## Usage

### End-to-end pipeline (Plan → Execute → Review → Test)

```
/noxa-build "add Stripe checkout for premium users"
/noxa-build "build a settings page with profile + notifications tabs"
```

`/noxa-build` runs a 4-phase pipeline:

1. **Plan** — Bryl (Opus 4.7) writes `.noxa/<slug>/plan.md` with scope, ERD (Mermaid), user flow, component spec, file-by-file tasks, and test scenarios.
2. **Checkpoint** — you approve, revise, or cancel the plan. *(The only human gate.)*
3. **Execute** — Jazelei (frontend) + Omhar (backend) run in parallel on Sonnet. Each invokes `code-reuse-auditor` before writing (no duplicate code), `dead-code-detector` and `file-size-guard` after (no dead code, no >1000-line files).
4. **Review** — Custodio (security), Franco (test plan), and Gemini (UI if frontend touched) review in parallel. Pipeline halts on P0 findings.
5. **Test** — Franco generates and runs Playwright E2E tests covering the plan's scenarios.

Artifacts land in `.noxa/<slug>/`. Screenshots and logs are gitignored; the `.md` reports are committed.

**Cost shape:** ~140k tokens per typical feature (~30% Opus, ~70% Sonnet) — ~60-65% cheaper than running every agent on Opus.

### Team review (coordinated multi-agent)
```

- [ ] **Step 3: Verify**

Read modified README. Confirm:
- New `### End-to-end pipeline` section present with all 5 phases listed.
- Original `### Team review` section still present and intact below it.
- All other sections unchanged.

- [ ] **Step 4: Commit**

```bash
git add README.md
git commit -m "README: document /noxa-build end-to-end pipeline

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Phase F — Smoke test

### Task F1: Verify plugin structure loads cleanly

**Files:** none modified — verification only.

- [ ] **Step 1: List all new + edited files**

Run: `git log --name-only -10`
Expected: see all skills/*, commands/agents/*, commands/noxa-build.md, README.md, .gitignore in recent commits.

- [ ] **Step 2: Verify all 7 skills present**

Run: `ls skills/`
Expected output includes all 6 files:
```
code-reuse-auditor.md
dead-code-detector.md
file-size-guard.md
playwright-e2e.md
react-best-practices.md
typescript-best-practices.md
```

- [ ] **Step 3: Verify YAML frontmatter parses on every new/modified command and skill**

For each of these files, read the first 10 lines and confirm valid YAML between `---` delimiters:
- `commands/noxa-build.md`
- `commands/franco.md`
- `skills/react-best-practices.md`
- `skills/typescript-best-practices.md`
- `skills/code-reuse-auditor.md`
- `skills/dead-code-detector.md`
- `skills/file-size-guard.md`
- `skills/playwright-e2e.md`

Each must have:
- Opening `---` line
- At least `name:` (skills) or `description:` (commands) field
- Closing `---` line

- [ ] **Step 4: Confirm no existing content was lost in persona edits**

For each modified persona file, grep for a known-original section heading to confirm it still exists:
- `commands/agents/bryl.md`: should still contain its original `## Traits` (or whatever the first existing section is — verify by reading)
- `commands/agents/omhar.md`: original sections present + new "Mode B" present
- `commands/agents/jazelei.md`: original Mode A present + extended Mode B
- `commands/agents/franco.md`: original sections + new "Mode B — Test Authoring"

- [ ] **Step 5: Final smoke check — display the new command in a doc context**

Read `commands/noxa-build.md` fully. Walk through the orchestration steps in your head:
- Can a fresh reader (or fresh agent) follow each step?
- Are all skill names referenced (`code-reuse-auditor`, `frontend-design`, etc.) actually defined as skill files in `skills/`?
- Are all agent file references (`commands/agents/<name>.md`) actually present?

If any reference is broken, fix it before considering the plan done.

- [ ] **Step 6: No commit needed** — this task is verification only.

---

## Verification summary

After all phases complete:
- **13 commits** on `main` (6 skills + 5 persona/command edits + 1 master command + 1 docs + 1 .gitignore)
- **7 new files** in `skills/` and `commands/`
- **7 edited files** under `commands/` + README + .gitignore
- **Zero behavior changes** to existing commands (verified by Phase F smoke test)
- **Pipeline ready to invoke** as `/noxa-build "<feature description>"` after Claude Code reloads the plugin

Future enhancements (NOT in this plan, deferred per spec):
- `/noxa-fix` — auto-apply review fixes
- `/noxa-build --resume-from <phase>` — resume from a specific phase
- CI hook
- Mobile (Android) agent integration
