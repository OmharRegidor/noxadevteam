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

**Code graph first, when one exists** (`codebase-graph`): `graphify query "<the purpose, in words>" --budget 1500` finds existing components, hooks, utils and handlers by what they do, not only by name. Confirm each hit by reading the file, then run the searches below for anything the graph does not cover.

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
