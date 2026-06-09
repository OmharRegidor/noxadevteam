# Phase 3B — Wave 1 Ownership Enforcement Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make exclusive file ownership hard — an `enforce-ownership` skill that, after Wave 1, reverts any file a builder changed outside its contract, replacing Phase 2's advisory check in both pipelines.

**Architecture:** One new `skills/enforce-ownership.md` (instructions) plus targeted edits to the two orchestrators (relabel Execute → "Wave 1", swap the inline advisory overlap-check for `Skill("enforce-ownership")`). No worktrees — post-hoc enforcement on the existing same-tree parallel build.

**Tech Stack:** Claude Code plugin (Markdown skills/commands + frontmatter); Node 18 validator. Spec: `docs/superpowers/specs/2026-06-09-phase3b-ownership-enforcement-design.md`.

---

## Conventions
- **Gate/test is the validator:** after every change run `node scripts/validate.mjs` → `0 errors`.
- **Branch:** continue on `feat/phase3b-ownership-enforcement`. Do not push.
- **Commit after each task.** **No `Co-Authored-By` trailers.**
- Tasks 1–6 are file changes; **Task 7 is a main-session dress-rehearsal**.
- For orchestrator edits (Tasks 2–3): full replacement blocks are given; locate by the exact strings shown — read the region first if needed.

## File structure
| File | Create/Modify | Responsibility |
|------|---------------|----------------|
| `skills/enforce-ownership.md` | Create | The enforcement rule (revert out-of-lane changes + flag). |
| `commands/noxa-build.md` | Modify | STEP 3 → "Wave 1"; swap advisory check for `Skill("enforce-ownership")`. |
| `commands/noxa-extend.md` | Modify | STEP 5 → "Wave 1"; same swap. |
| `AGENTS.md` | Modify | Register `enforce-ownership`. |
| `README.md` | Modify | Upgrade "never collide" → enforced. |
| `.claude-plugin/plugin.json` | Modify | `1.8.0 → 1.9.0`. |

---

## Task 1: Create the `enforce-ownership` skill

**Files:** Create `skills/enforce-ownership.md`

- [ ] **Step 1: Write the file** with EXACTLY this content (between markers, exclude them):

BEGIN-FILE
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
END-FILE

- [ ] **Step 2: Validate** — `node scripts/validate.mjs` → `0 errors`.
- [ ] **Step 3: Commit**
```bash
git add skills/enforce-ownership.md
git commit -m "feat(ownership): add enforce-ownership skill (revert out-of-lane changes)"
```

---

## Task 2: Wire enforcement into `/noxa-build` (Wave 1)

**Files:** Modify `commands/noxa-build.md`

- [ ] **Step 1: Relabel the vocabulary line.** Find:
`- STEP 3 → **PHASE 2** Execute (Jazelei + Omhar)`
Replace with:
```
- STEP 3 → **PHASE 2 / Wave 1** Build — exclusive owners, enforced (Jazelei + Omhar)
```

- [ ] **Step 2: Relabel the STEP 3 heading.** Find:
`## STEP 3 — Execute (Jazelei + Omhar, Opus 4.8, parallel)`
Replace with:
```
## STEP 3 — Wave 1: Build (Jazelei + Omhar, Opus 4.8, parallel, exclusive owners)
```

- [ ] **Step 3: Swap the advisory check for enforcement.** Find this exact bullet (added in Phase 2):
`- **Ownership overlap check (advisory):** cross-check each builder's reported files + `git diff --name-only HEAD` against the contracts' `Owns` globs. Flag in the report: a file matched by ≥2 contracts (overlap), a file written by a non-owner (boundary violation), or a changed file owned by no contract (unassigned). Advisory in Phase 2 — Phase 3 replaces it with hard worktree isolation.`
Replace it with:
```
- **Enforce ownership:** invoke `Skill("enforce-ownership")` — it reverts any file a builder changed outside its contract's `Owns` lane (boundary violations + strays), keeps in-lane work, flags overlapping ownership (P1), and records the result in `execution-report.md`. Auto-corrects, then continues to Verify & Fix.
```

- [ ] **Step 4: Validate** — `node scripts/validate.mjs` → `0 errors` (the `Skill("enforce-ownership")` ref resolves to Task 1).
- [ ] **Step 5: Commit**
```bash
git add commands/noxa-build.md
git commit -m "feat(noxa-build): enforce ownership after Wave 1 (replaces advisory check)"
```

---

## Task 3: Wire enforcement into `/noxa-extend` (Wave 1)

**Files:** Modify `commands/noxa-extend.md`

- [ ] **Step 1: Relabel the STEP 5 heading.** Find:
`## STEP 5 — Phase 2: Execute (Jazelei + Omhar, Opus 4.8, parallel, strict reuse)`
Replace with:
```
## STEP 5 — Phase 2 / Wave 1: Build (Jazelei + Omhar, Opus 4.8, parallel, exclusive owners, strict reuse)
```

- [ ] **Step 2: Swap the advisory check for enforcement.** Find this exact bullet (added in Phase 2):
`- **Ownership overlap check (advisory):** cross-check each builder's reported files + `git diff --name-only HEAD` against the contracts' `Owns` globs. Flag in the report: a file matched by ≥2 contracts (overlap), a file written by a non-owner (boundary violation), or a changed file owned by no contract (unassigned). Advisory in Phase 2.`
Replace it with:
```
- **Enforce ownership:** invoke `Skill("enforce-ownership")` — it reverts any file a builder changed outside its contract's `Owns` lane (boundary violations + strays), keeps in-lane work, flags overlapping ownership (P1), and records the result in the execution report. Auto-corrects, then continues to Verify & Fix.
```

- [ ] **Step 3: Validate** — `node scripts/validate.mjs` → `0 errors`.
- [ ] **Step 4: Commit**
```bash
git add commands/noxa-extend.md
git commit -m "feat(noxa-extend): enforce ownership after Wave 1 (replaces advisory check)"
```

---

## Task 4: Register the skill in `AGENTS.md`

**Files:** Modify `AGENTS.md`

- [ ] **Step 1: Add a Skills-table row.** Read `AGENTS.md`, find this row:
`| `contract-authoring` | Per-builder contracts with disjoint exclusive file ownership, DONE-WHEN, DO-NOT, REPORT |`
Insert immediately **after** it:
```markdown
| `enforce-ownership` | After Wave 1, revert any file a builder changed outside its contract's Owns lane (hard ownership) |
```

- [ ] **Step 2: Validate** — `node scripts/validate.mjs` → `0 errors`.
- [ ] **Step 3: Commit**
```bash
git add AGENTS.md
git commit -m "docs: register enforce-ownership skill in AGENTS.md"
```

---

## Task 5: Upgrade the README wording

**Files:** Modify `README.md`

- [ ] **Step 1: Upgrade "never collide" to enforced.** Read `README.md`, find this exact sentence fragment inside the triage paragraph:
`Tiers ≥ T1 also get **per-agent contracts** with exclusive file ownership so parallel builders never collide.`
Replace it with:
`Tiers ≥ T1 also get **per-agent contracts** with exclusive file ownership, **enforced after the build** — any change a builder makes outside its lane is reverted (`enforce-ownership`).`

- [ ] **Step 2: Validate** — `node scripts/validate.mjs` → `0 errors`.
- [ ] **Step 3: Commit**
```bash
git add README.md
git commit -m "docs: README — ownership is enforced (not just advisory)"
```

---

## Task 6: Bump version to 1.9.0

**Files:** Modify `.claude-plugin/plugin.json`

- [ ] **Step 1: Bump.** Read the file, change `  "version": "1.8.0",` to `  "version": "1.9.0",`.
- [ ] **Step 2: Validate** — `node scripts/validate.mjs` → `OK  noxadevteam v1.9.0 — N files validated, 0 errors`.
- [ ] **Step 3: Commit**
```bash
git add .claude-plugin/plugin.json
git commit -m "chore: bump noxadevteam to v1.9.0 (Wave 1 ownership enforcement)"
```

---

## Task 7: Dress-rehearsal acceptance (MAIN session)

Behavioral verification by following `enforce-ownership` against sample inputs. No repo files written.

Setup contracts: **Jazelei owns** `src/components/**`; **Omhar owns** `src/api/**`, `src/lib/**`.

- [ ] **Step 1: Boundary violation → revert.** Jazelei's REPORT lists `src/lib/settings.ts` (Omhar's lane). Confirm the rule **reverts** it (`git checkout HEAD -- src/lib/settings.ts`) and flags a boundary violation.
- [ ] **Step 2: In-lane new file → keep.** Jazelei wrote a new `src/components/SettingsTabs.tsx` (under its glob). Confirm it is **kept**.
- [ ] **Step 3: Stray → revert.** A changed `scripts/seed.ts` matches no contract. Confirm it is **reverted** + flagged as a stray.
- [ ] **Step 4: Overlap → keep + flag.** Both contracts list `src/types.ts`. Confirm it is **kept** and flagged **P1** (contract defect), not reverted.
- [ ] **Step 5 (optional, real run):** Once the plugin reloads, a `/noxa-build` whose builders stay in-lane shows an enforcement summary with 0 reverts.

---

## Self-review (completed during planning)
- **Spec coverage:** `enforce-ownership` skill + four-case rule (Task 1), `/noxa-build` Wave 1 + swap (Task 2), `/noxa-extend` Wave 1 + swap (Task 3), AGENTS/README/version (Tasks 4–6), dress-rehearsal incl. all four cases (Task 7). All spec sections map to a task.
- **Naming consistency:** skill `enforce-ownership`; "Wave 1"; `Owns` globs; revert = `git checkout HEAD -- <file>`; execution-report.md — consistent across tasks and matching Phase 2's contract vocabulary.
- **No placeholders:** the skill's full content is inline; both swap blocks are given verbatim; `<…>` tokens are intentional template fields.

## Out of scope (Phase 3B)
Worktree isolation (decided against), the Wave 2 review wave (3C), and the 9-gate chain / Completion
Mandate (Phase 4).
