# Phase 4 — 9-Gate + Completion Mandate + Persistence

**Status:** Design approved — ready for implementation plan.
**Date:** 2026-06-10
**Part of:** roadmap Phase 4 (the **final** phase). Depends on Phase 1 (Diwa) + Phase 3 (Waves 0/1/2).
Roadmap: `docs/superpowers/specs/2026-06-09-team-architecture-roadmap-design.md` §3, §6, §7 (row 4), §8.

Phase 4 completes the back-half of the contract-driven pipeline: a formal **blocking 9-Gate**
quality check after Build, a **blocking Completion Mandate** that cleans the work and proves it
still passes, and **Persistence** (ADR + per-run session log + Diwa learning). After this phase the
roadmap is fully realized.

## 1. Goal & non-goals
**Goal:** add two new skills — `nine-gate-quality` (Wave 1 deterministic gate) and
`completion-mandate` (blocking finish) — wire both plus persistence into `/noxa-build`,
`/noxa-extend`, `/noxa-verify`, and restructure `verify-and-fix-loop` so Wave 2 is pure judgment review.
**Non-goals:** new personas (none — Bryl owns gate-routing + mandate + persistence; Diwa logs
learnings); the deferred AI-review specialist (roadmap §8); broadening veto/kill (Phase 3C); a new
build command (roadmap §2 — upgrade existing internals only); multi-vault / Obsidian ADR mirroring.

## 2. Locked decisions (from brainstorming)
1. **9-Gate placement = Wave 1 checkpoint** (roadmap-faithful). A formal blocking step **after Build,
   before Wave 2**. The deterministic gates move **out of** the verify-loop **into** the gate; Wave 2
   keeps only judgment review.
2. **Missing tooling = graceful skip + flag.** A gate whose tool/script is absent reports
   `n/a (not configured)` and does not block. Gates that ARE present are hard-blocking.
3. **Completion Mandate = auto-apply + re-verify.** Apply mechanical cleanups, then **re-run the
   9-Gate** to prove nothing broke; surface ambiguous/behavior-changing review items; complete only
   when clean + gates green. A cleanup that breaks a gate is fixed or reverted — never shipped broken.
4. **ADRs persist in-repo only** (`.noxa/memory/decisions.md`). Diwa logs the run's **key learning**
   to Obsidian separately (a learning, not an ADR mirror). Repo = decisions; vault = learnings.

## 3. The 9-Gate — `skills/nine-gate-quality.md` (new)
Reconciles the roadmap's nine named gates with decision #1:
- **Wave 1 enforces gates 1–7 (deterministic):** `1 fmt · 2 lint · 3 tsc · 4 unit · 5 intg · 6 build ·
  7 e2e`. Each **present** gate is hard-blocking; **absent** tooling → `n/a (not configured)`, non-blocking.
- **Gates 8 (security) + 9 (review) are delegated to Wave 2** — Custodio's security lane + the review
  lanes already cover them. The gate report marks 8 & 9 as `→ Wave 2` (the nine-gate framework stays
  conceptually whole; the Wave 1 checkpoint owns 1–7).
- **`/simplify` is NOT a gate here** — it lives in the Completion Mandate (avoids double-running).
- **Detection per gate** (graceful): read `package.json` scripts + config presence.
  - `fmt` → `format`/`prettier --check` script or prettier config; else n/a.
  - `lint` → `lint` script / eslint config; else n/a.
  - `tsc` → TypeScript present (`tsconfig.json`) → `tsc --noEmit`; else n/a.
  - `unit` → `test`/`test:unit` script (vitest/jest); else n/a.
  - `intg` → `test:integration`/`test:int` script; else n/a.
  - `build` → `build` script; else n/a.
  - `e2e` → Playwright config + `test:e2e`/`e2e` script (or `playwright-e2e` specs); else n/a.
- **FAIL routing:** each failing present gate → a finding (owner inferred from file path:
  frontend→Jazelei · backend→Omhar · infra/CI→Gab · test failures→Franco). Bryl dispatches owners to
  fix (reuse the verify-loop's Jazelei∥Omhar fix-pass machinery, plus Gab/Franco as needed), then
  **re-run the gates**. Bounded at **cap 3 rounds**. Still failing → verdict `BLOCKED`.
- **Order & batching:** run gates in listed order; within a round, run all applicable gates and collect
  every failure (don't stop at the first) so one fix-pass can address them together.
- **Output:** `.noxa/<slug>/gate-report.md` (committed) — per-gate `PASS | FAIL | n/a` + the round
  history. **Verdict:** `PASS` (proceed to Wave 2) | `BLOCKED` (gates unfixable after cap).
- **Inputs:** `slug`, `target` (changed files), `cap` (default 3). **Tiering:** runs at **T1+** (T0 solo
  copy-tweaks skip the gate, consistent with how T0 skips waves).

## 4. Restructure `verify-and-fix-loop.md` (Wave 2 = pure judgment)
- **Remove the deterministic static lane** (`tsc --noEmit`, lint, build) — the 9-Gate now owns it and
  runs upstream. `dead-code-detector` + `file-size-guard` move to their natural homes (build post-write
  already runs them; `dead-code-detector` is also a Mandate step).
- Wave 2 lanes are now: **visual** (Gemini), **functional + regression** (Franco runtime), **security +
  veto/kill** (Custodio), **clarity** (when `ux_directive`). These are the judgment lanes.
- **GATE conditions:** drop "Static lane passes (typecheck + lint + build)" — that is now a **precondition
  guaranteed by the upstream 9-Gate** (note it as such). All other GREEN conditions unchanged.
- **Inputs:** add an assumption note that `verify-and-fix-loop` is entered only **after** the 9-Gate
  returned `PASS` (deterministic quality already green). `/noxa-verify` runs the gate first, then the loop.
- Veto/kill (Phase 3C) is unchanged.

## 5. Completion Mandate — `skills/completion-mandate.md` (new)
Runs **only when Wave 2 verdict = GREEN** (skip on VETOED/KILLED/ESCALATE/BLOCKED), **before** the
final report; the team is **not "done" until the mandate finishes**.
Steps, in order:
1. **`/simplify`** — apply simplification / reuse / efficiency cleanups to the run's changed files.
2. **`/code-review`** — review changed files for bugs; apply **clear** fixes, **surface** ambiguous /
   behavior-changing findings in the mandate report (do not silently auto-apply judgment calls).
3. **`code-reuse-auditor`** — flag new code duplicating existing artifacts; consolidate the obvious ones.
4. **`dead-code-detector`** — remove unused exports/imports/params/dead blocks introduced by the run.
5. **Re-run the 9-Gate** (`nine-gate-quality`) — prove the cleanups didn't break anything. A gate that
   the cleanup broke is **fixed or the offending cleanup is reverted** (never ship a broken simplify),
   bounded by the gate's own cap.
6. **Diwa vault-learning** — Diwa (`knowledge-vault`, `log` mode) records the run's **key learning** to
   Obsidian `Learnings/Dev/`. **Graceful no-op** if no vault is configured.
- **Output:** `.noxa/<slug>/mandate-report.md` (committed) — what each step changed + surfaced items.
  **Verdict:** `COMPLETE` (clean + gates green) | `BLOCKED` (a cleanup couldn't be made safe → report it).
- **Tiering:** runs at **T1+** (T0 skips, like the gate). The mandate edits the working tree; the
  calling command owns commits.

## 6. Persistence (Bryl + Diwa) — integrates with existing `noxa-memory`
After the mandate completes on a successful run, **before/at** the final report:
- **ADR** — Bryl appends any architectural decision from this run to `.noxa/memory/decisions.md` in
  ADR format (`## ADR-NNN <title>` → Context / Decision / Consequences / Date). **In-repo only.** This
  formalizes the entries `noxa-memory mode=refresh` already appends — `noxa-memory` is updated to write
  decisions in this ADR format (single source of truth; no duplication).
- **Session log** — Bryl writes `.noxa/<slug>/session.md`: tier, gates summary, Wave 2 verdict, mandate
  result, what was built/reused, key decisions, and the fix history. New committed artifact.
- **Learnings** — Diwa → Obsidian `Learnings/Dev/` (this **is** Mandate step 6; surfaced here so the
  persistence model is complete). Vault is the learnings home; repo is the decisions home.

## 7. Orchestrator wiring
- **`/noxa-build`** — insert **STEP 3.5 — 9-Gate** (after STEP 3 Build, before STEP 4 Wave 2) and
  **STEP 4.5 — Completion Mandate** (after the loop returns GREEN, before STEP 5 Final Report). Add
  **Persistence** to/just before STEP 5. Update the "Orchestration vocabulary" map + Failure-handling
  table (`BLOCKED` at the gate; mandate `BLOCKED`).
- **`/noxa-extend`** — insert **STEP 5.5 — 9-Gate** and **STEP 6.5 — Completion Mandate**; persistence
  before STEP 7. Same vocabulary + failure-table updates.
- **`/noxa-verify`** — the roadmap's "back half": run **9-Gate → Wave 2 → Completion Mandate →
  Persistence** (no build). Add the gate + mandate + persistence steps.
- **`commands/agents/bryl.md`** — note Bryl owns: 9-Gate FAIL routing, Mandate ownership, ADR + session
  persistence.
- **`commands/agents/diwa.md`** — note Diwa's Mandate vault-learning step (Persistence learnings owner).
- **`skills/noxa-memory.md`** — `decisions.md` entries written in ADR format; coordinate with session.md.

## 8. Files
**New:** `skills/nine-gate-quality.md`, `skills/completion-mandate.md`.
**Modified:** `skills/verify-and-fix-loop.md`, `skills/noxa-memory.md`, `commands/noxa-build.md`,
`commands/noxa-extend.md`, `commands/noxa-verify.md`, `commands/agents/bryl.md`,
`commands/agents/diwa.md`, `AGENTS.md`, `README.md`, `.claude-plugin/plugin.json` (→ **v1.11.0**).
New skills are registered in `AGENTS.md`'s Skills table. No new commands → no `WRITE_ALLOWED` change.
(If the validator cross-checks `Skill("X")` references, create both new skills before the commands that
reference them — the Phase 3A ordering gotcha.)

## 9. Tiering
- **9-Gate + Completion Mandate + Persistence run at T1+.** T0 (solo copy-tweak) skips all three, the
  same way T0 skips the waves. Consistent with Phase 2's tier model.
- Gates degrade gracefully per tooling presence regardless of tier.

## 10. Testing
- **Validator green at v1.11.0** after every change (`node scripts/validate.mjs` → `0 errors`).
- **Dress-rehearsals (trace through the written skill/command text):**
  1. **Gate PASS:** TS project with lint+tsc+build+unit present, e2e absent → gates 1–6 PASS, gate 7
     `n/a`, gates 8–9 `→ Wave 2` → verdict `PASS` → Wave 2 runs.
  2. **Gate FAIL→fix:** a `tsc` error → finding owned by Omhar → fix-pass → re-run → PASS within cap.
  3. **Gate BLOCKED:** a build error unfixable in 3 rounds → verdict `BLOCKED`, no Wave 2.
  4. **Mandate auto-clean:** GREEN run → `/simplify` + dead-code remove unused helper → re-gate green →
     Diwa logs learning → `COMPLETE` → session.md + ADR written.
  5. **Mandate self-protect:** a simplify edit breaks `tsc` on re-gate → revert that cleanup, flag it →
     still `COMPLETE` (clean state shipped).
  6. **No vault:** mandate step 6 finds no Obsidian vault → graceful no-op, mandate still `COMPLETE`.

## 11. Forward / out of scope
- **Roadmap complete** after this phase. No Phase 5 planned.
- Out of scope: AI-review Wave 2 specialist (roadmap §8, deferred until an AI feature lands); Obsidian
  ADR mirroring; coverage-threshold tuning inside unit/intg gates; multi-vault selection.
