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

**Commented-out code blocks >3 consecutive lines:** Grep for `//.*` / `/\*` blocks; flag if a block is >3 lines and looks like commented-out code (has variable assignments, function calls, JSX).

**Orphan TODOs:** Grep for `TODO|FIXME|XXX|HACK` markers; flag any without a ticket reference (e.g., `TODO(#123)` or `TODO(user)`).

### Step 4: Auto-removal (safe items only)

Safe to auto-remove without asking:
- Unused imports
- Commented-out code in this run's files (git keeps the old version)
- Unused params (rename to `_<name>` if function signature is part of an interface; otherwise delete)

NOT safe to auto-remove (flag for human decision):
- Unused exports (might be public API)
- Orphan TODOs (might be intentional reminders)
- Entire unused files

### Step 5: Emit the report

```
## Dead-code report (<file count> files scanned)

### Auto-removed (safe)
- <path>:<line> — unused import `<name>`
- <path>:<line> — unused param `<name>` (renamed to `_<name>`)
- <path>:<line>-<line>: commented-out block (<lines> lines)

### Flagged for human decision
- <path>:<line> — unused export `<name>` (zero references in codebase)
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
