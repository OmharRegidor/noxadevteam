---
name: enforce-ownership
description: After Wave 1 (Execute), enforce the per-agent contracts' exclusive file ownership. Diff the working tree, and for each changed file revert (git checkout HEAD -- <file>) anything a builder changed outside its Owns globs — a boundary violation (owned by another contract) or a stray (owned by none). Files inside the writer's own lane are kept; a file matched by two contracts (overlapping ownership) is kept but flagged P1. Records every revert/flag in the execution report, then continues to Verify & Fix (not a halt). Used by /noxa-build and /noxa-extend.
---

# Enforce Ownership

Make exclusive file ownership real. Phase 2 contracts assign each builder a disjoint set of `Owns`
globs; this skill ensures the build respected them, reverting anything that strayed.

## Inputs
- The `## Per-agent contracts` section of `.noxa/<slug>/plan.md` (each builder's `Owns` globs).
- Each builder's REPORT (the files it reported writing).
- The working tree after Execute.

## Procedure
1. List changed files: `git diff --name-only HEAD`.
2. For each changed file, decide using the contracts + the REPORTs:

   | Case | Action |
   |---|---|
   | Inside the writing builder's own `Owns` globs (incl. new files under a directory glob) | **keep** |
   | Changed by a builder that does not own it (matches another contract's globs) | **revert** + flag (boundary violation) |
   | Outside every contract's `Owns` globs (stray) | **revert** + flag |
   | Matched by >= 2 contracts' globs (overlapping ownership — a contract defect) | **keep**, flag **P1** |

   - "Which builder wrote a file" comes from the REPORTs; if a changed file appears in no REPORT and
     is outside every `Owns` glob, treat it as a stray (revert + flag).
   - **Revert** = `git checkout HEAD -- <file>` (restore the file to its pre-Execute state).
3. Append an **Ownership enforcement** section to `.noxa/<slug>/execution-report.md`:
   - Reverted: `<file>` — written by `<builder>`, owned by `<owner or none>`.
   - Flagged (overlap): `<file>` — claimed by `<builders>`.
   - Kept: `<n>` files within their owners' lanes.
4. **Continue** to Verify & Fix. Enforcement auto-corrects; it does not halt.

## Boundaries
- Never revert a file that is inside its writer's own `Owns` lane — that is legitimate work.
- A revert that removes needed work signals a **contract** defect (the plan failed to assign that
  file); the flag surfaces it for the next planning pass. Do not "fix" by re-assigning here.
- This skill enforces ownership only; it does not review code or run the build.
