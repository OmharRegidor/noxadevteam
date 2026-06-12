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
