# Phase 3B — Wave 1 Ownership Enforcement

**Status:** Design approved — ready for implementation plan.
**Date:** 2026-06-09
**Part of:** `2026-06-09-team-architecture-roadmap-design.md` (Phase 3, sub-phase B). Depends on Phase 2 (contracts + the advisory overlap check this upgrades). Phase 3C (Wave 2 review wave) follows.

Phase 3B makes exclusive file ownership **hard**: after the Wave 1 build, any file a builder changed
outside its contract is **reverted** (not merely flagged). It does this with a reusable
`enforce-ownership` skill — **not** worktree isolation.

---

## 1. Goal & non-goals

**Goal:**
- An **`enforce-ownership`** skill that, after Execute, reverts out-of-lane changes and flags them.
- Both `/noxa-build` and `/noxa-extend` call it (replacing Phase 2's inline *advisory* overlap check).
- Relabel the Execute step **"Wave 1 — Build (exclusive owners, enforced)"** for vocabulary parity.

**Non-goals (explicitly decided against / later):**
- **Worktree isolation** — considered (Approach A/C) and **rejected** for a distributed plugin:
  per-builder worktrees + merge-back add environment dependence (sandbox/permission) and merge
  orchestration for modest marginal gain once contracts are disjoint. Post-hoc enforcement delivers
  the real goal (ownership *enforced*) reliably in any repo.
- The Wave 2 independent-review wave (3C) and the 9-gate chain / Completion Mandate (Phase 4).

## 2. Locked decision
**B — post-hoc enforcement.** Keep the existing parallel same-tree build; after it, revert any change
a builder made outside its contract's `Owns` globs, and flag it. Auto-correct + continue (not a halt).

---

## 3. `enforce-ownership` skill

Invoked by the orchestrator after both Wave 1 builders return. Reads the contracts (the
`## Per-agent contracts` section of `plan.md`) and the builders' REPORTs.

### Rule (per changed file from `git diff --name-only HEAD`)
| Case | Action |
|---|---|
| File is inside the writing builder's own `Owns` globs (incl. new files under a directory glob) | **keep** |
| File changed by a builder that does **not** own it (owned by another contract) — boundary violation | **revert** (`git checkout HEAD -- <file>`) + flag |
| File outside **all** contracts' `Owns` globs — stray | **revert** + flag |
| File matched by **≥2** contracts' globs — overlapping ownership (a contract-authoring defect) | **keep but flag P1** (reverting is ambiguous; the verify loop + user decide) |

- "Which builder wrote a file" comes from the builders' REPORTs; cross-check against `git diff`.
- **Auto-correct + continue:** apply the reverts, record every revert/flag in
  `.noxa/<slug>/execution-report.md`, then proceed to Verify & Fix. This is **not** a halt.
- **Output:** a short enforcement summary — files kept, files reverted (with the owner that should
  have made the change), and any overlapping-ownership flags.

### Why this is safe
Phase 2 contracts own **directory globs** (e.g. `src/components/Settings/**`), so a builder's
legitimately-new files fall *inside* its lane and are kept. Only genuine out-of-lane strays are
reverted. If a revert ever removes needed work, that signals a **contract** defect (the plan didn't
assign the file) — surfaced by the flag for the next planning pass.

## 4. Wave 1 labeling
The Execute step gains the label **"Wave 1 — Build (exclusive owners, enforced)"** in its heading and
the orchestration vocabulary, completing the wave naming (Wave 0 = PRD · Wave 1 = build · Wave 2 =
review, the last in 3C). No behavioral change beyond the label + the enforcement swap.

## 5. Integration
- **`/noxa-build` STEP 3 (Execute → "Wave 1"):** replace the inline advisory overlap-check block
  (the "Ownership overlap check (advisory)" bullet added in Phase 2) with `Skill("enforce-ownership")`.
- **`/noxa-extend` STEP 5 (Execute → "Wave 1"):** same replacement.
- Both already pass each builder its contract (Phase 2) — unchanged.

## 6. Files
**New:** `skills/enforce-ownership.md`
**Modified:** `commands/noxa-build.md`, `commands/noxa-extend.md`, `AGENTS.md`, `README.md`,
`.claude-plugin/plugin.json` (→ **v1.9.0**).

No new commands → no `WRITE_ALLOWED` change. The new `Skill("enforce-ownership")` references resolve
once the skill exists (validator §3). The orchestrator already has the Bash/Edit tools needed to run
`git checkout`.

## 7. Testing
- **Validator:** `node scripts/validate.mjs` → 0 errors (skill ref resolves, no `\bsonnet\b`, v1.9.0).
- **Dress-rehearsal** (follow `enforce-ownership` against sample inputs):
  1. Contracts: Jazelei owns `src/components/**`; Omhar owns `src/api/**`, `src/lib/**`.
  2. **Boundary violation:** Jazelei's REPORT lists `src/lib/settings.ts` (Omhar's) → **reverted** + flagged.
  3. **In-lane new file:** Jazelei wrote `src/components/SettingsTabs.tsx` (new, under its glob) → **kept**.
  4. **Stray:** a changed `scripts/seed.ts` matched by no contract → **reverted** + flagged.
  5. **Overlap:** both contracts list `src/types.ts` → **kept**, flagged P1 (contract defect).

## 8. Forward / out of scope
- **3C (Wave 2):** independent parallel review wave with veto/kill.
- **Phase 4:** 9-gate chain + blocking Completion Mandate.
- Out of scope here: worktree isolation (decided against), any review/gate change.
