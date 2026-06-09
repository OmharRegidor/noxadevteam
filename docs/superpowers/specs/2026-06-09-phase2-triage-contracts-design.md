# Phase 2 — Triage + Contracts

**Status:** Design approved — ready for implementation plan.
**Date:** 2026-06-09
**Part of:** `2026-06-09-team-architecture-roadmap-design.md` (Phase 2 — the new spine). Depends on Phase 1 (Diwa), which is merged.

Phase 2 gives Bryl two new capabilities and wires them into both build pipelines:
**triage** (score a request → tier T0–T3 that right-sizes the run) and **contracts**
(turn the plan into per-agent assignments with exclusive file ownership). It adds the spine
**without** the Wave 0/1/2 restructure or hard worktree isolation — those are Phase 3.

---

## 1. Goal & non-goals

**Goal:**
- `triage-tiers` skill: classify each `/noxa-build` and `/noxa-extend` request into **T0/T1/T2/T3**
  and emit the per-tier pipeline plan (which steps run, which agents spawn). Auto-picked, shown
  with a one-line rationale, user-overridable.
- `contract-authoring` skill: from Bryl's plan, write **one contract per builder** with exclusive
  file ownership, types/signatures, DONE-WHEN, DO-NOT, and a REPORT format.
- An **ownership overlap check** after Execute that flags files touched by ≥2 agents (advisory).

**Non-goals (Phase 3, not now):**
- The Wave 0/1/2 execution restructure (PRD agent, diagram agent, independent review wave).
- Hard isolation via per-agent git worktrees (Phase 2 ownership is advisory + checked).
- The 9-gate chain and the blocking Completion Mandate (Phase 4).

## 2. Locked decisions
1. **Aggressive fast-path** — T0 runs one agent inline (no UX, pressure-test, contracts, checkpoint, or multi-agent review); higher tiers add ceremony.
2. **Auto-pick + show + override** — triage picks the tier, prints it with a rationale, proceeds; the user can reply `tier T1` (etc.) to override.
3. **Advisory + overlap check** — contracts are guardrails; collisions are detected after Execute, not physically prevented.
4. **Both pipelines** — `/noxa-build` and `/noxa-extend` get the same wiring.

---

## 3. `triage-tiers` skill

### Inputs
The feature description, `.noxa/<slug>/inputs/feature.md`, and `.noxa/memory/codebase-map.md`
(for file/domain estimates). Invoked as `Skill("triage-tiers")` early in each pipeline.

### Scoring rubric (additive)
| Signal | Points |
|---|---|
| **Files touched** (estimate from the request + map) | 0–1 → 0 · 2–3 → 1 · 4–8 → 2 · 9+ → 3 |
| **Domains** (frontend, backend, data/db, infra, mobile) | 1 → 0 · 2 → 1 · 3+ → 2 |
| **Complexity keywords** (new flow/page, migration, integration, async, state machine, realtime) | +1 each, capped at +2 |
| **Risk flags** (auth, payments/money, PII, infra/deploy, migration, data-delete) | see override |

**Tier from score:** `0 → T0` · `1–2 → T1` · `3–5 → T2` · `6+ → T3`.
**Risk override:** if any risk flag is present, the tier is raised to a **minimum of T2** (never T0/T1).
State the override explicitly when it fires.

### Tier → pipeline plan
| Tier | UX discovery | Pressure-test | Plan + checkpoint | Builders | Review |
|---|---|---|---|---|---|
| **T0** solo | — | — | — (inline, show diff) | 1 (most-relevant specialist) | static only (tsc/lint/build) |
| **T1** pair | if UI | — | yes | 1–2 + contracts | verify-fix light (Franco functional + static) |
| **T2** squad | if UI | yes | yes | 2 + contracts | Gemini · Franco · Custodio (today's loop) |
| **T3** full | if UI | yes | yes | 2–3 + contracts | all reviewers; **security always**; +Manny scope, +Gab if infra, +Android if mobile |

Derived flags the orchestrator consumes: `run_ux = (tier ≥ T1) AND ui_facing`,
`run_pressure_test = (tier ≥ T2)`, `run_plan_and_checkpoint = (tier ≥ T1)`,
plus the `builders` and `review_lanes` lists above.

### Output — `.noxa/<slug>/inputs/triage.md`
```
# Triage — <slug>
Tier: T2 (squad)
Score: 4  (files: 1, domains: 1, complexity: 0)
Risk flags: [auth]  → override applied (min T2)
Run: ux=yes (ui-facing) · pressure-test=yes · plan+checkpoint=yes
Builders: Jazelei (frontend), Omhar (backend)
Review lanes: Gemini (visual), Franco (QA), Custodio (security: auth)
Rationale: small surface but touches auth, so squad-level review is warranted.
```

### Banner + override (auto-pick + show + override)
The orchestrator prints one line after triage:
`🧭 Triage: T2 (squad) — 1 file · frontend+backend · touches auth → proceeding. Reply 'tier T1' to override.`
If the user replies with `tier T<n>`, overwrite the tier in `triage.md`, recompute the derived
flags, and continue. No blocking prompt (it proceeds unless the user interjects).

---

## 4. `contract-authoring` skill

### When
Invoked by Bryl inside the Plan step (after the file-by-file task list exists), for tiers ≥ T1.
Writes a `## Per-agent contracts` section into `.noxa/<slug>/plan.md`.

### Contract format (one per builder)
```
### Contract: <Agent> (<domain>)
- Owns (exclusive): <glob/path list — files this agent may create/modify>
- Types & signatures: <interfaces/props/route shapes this agent implements, from the plan>
- DONE-WHEN: <verifiable checklist — derived from the plan's test scenarios + breakdown>
- DO-NOT: <guardrails — other domains, protected files, shared tokens, scope creep>
- REPORT: files written · which DONE-WHEN items pass · any deviations
```

### Disjoint ownership rule
The union of `Owns` globs across contracts **must be disjoint** — no file is owned by two agents.
If a file is needed by both (e.g. a shared type), Bryl assigns it to exactly one owner and the
other consumes it through the **Types & signatures** interface. Bryl verifies disjointness at
authoring time and resolves any overlap before finishing the plan.

### Consumption
The existing Execute step passes each builder its own contract (from `plan.md`). The builder must
stay inside its `Owns` set, satisfy DONE-WHEN, respect DO-NOT, and return the REPORT.

---

## 5. Ownership overlap check (after Execute)

A new orchestrator step after both builders return:
1. Collect each builder's **REPORT** file list + run `git diff --name-only HEAD`.
2. For each changed file, match it against the contracts' `Owns` globs and flag:
   - a file matched by **≥2** contracts' globs (overlapping ownership — an authoring miss),
   - a changed file **not owned** by the agent who reported writing it (boundary violation),
   - a changed file owned by **no** contract (unassigned change).
3. Bryl records flags in the execution report. **Advisory** in Phase 2 (does not block); Phase 3
   replaces this with hard worktree isolation so collisions cannot occur.

---

## 6. Integration

### `/noxa-build`
- **New STEP 0.25 — Triage** (after STEP 0 Init): invoke `Skill("triage-tiers")`, write `triage.md`,
  print the banner, apply any override. Sets `tier` + derived flags.
- **STEP 0.5 UX Discovery:** prefix with "run only if `run_ux`".
- **STEP 0.75 Pressure-test:** prefix with "run only if `run_pressure_test`".
- **STEP 1 Plan:** for `tier ≥ T1`, Bryl additionally invokes `Skill("contract-authoring")` and
  appends the `## Per-agent contracts` section to `plan.md`.
- **STEP 2 Checkpoint:** run only if `run_plan_and_checkpoint` (T0 skips).
- **STEP 3 Execute:** pass each builder its contract; after both return, run the **overlap check**.
- **STEP 4 Verify & Fix:** select review lanes from the tier's `review_lanes` (T0 = static only;
  T1 = light; T2 = today; T3 = all + security always).
- **T0 fast-path:** when `tier == T0`, skip STEP 0.5–4's machinery — dispatch ONE specialist
  (chosen by the dominant domain) to implement inline, then show `git diff` + a static check
  (`tsc --noEmit` / lint / build) and the final report. No checkpoint.

### `/noxa-extend`
Mirror the same wiring onto its steps: add Triage after the Phase 0 codebase map, gate the
pressure-test + review depth by tier, have Bryl emit contracts in its plan, and run the overlap
check after Execute. The regression sweep is unchanged.

### `commands/agents/bryl.md`
- **Triage awareness:** a short "Triage mode" note — how Bryl scores and emits `triage.md` via
  the skill (Planning mode already exists; this is a sibling).
- **Contract-authoring in Planning mode:** after the file-by-file task list, produce the
  `## Per-agent contracts` section using `Skill("contract-authoring")`, enforcing disjoint ownership.

---

## 7. Files

**New:**
- `skills/triage-tiers.md`
- `skills/contract-authoring.md`

**Modified:**
- `commands/noxa-build.md` — STEP 0.25, tier gates, contracts, overlap check, T0 fast-path
- `commands/noxa-extend.md` — mirror
- `commands/agents/bryl.md` — triage + contract-authoring notes
- `AGENTS.md` — register the two new skills
- `README.md` — brief "triage tiers + contracts" note in the pipeline description
- `.claude-plugin/plugin.json` — version `1.6.0 → 1.7.0`

No new commands → no `WRITE_ALLOWED` change. The new `Skill("triage-tiers")` and
`Skill("contract-authoring")` references resolve once the skill files exist (validator §3).

---

## 8. Testing

- **Validator:** `node scripts/validate.mjs` → 0 errors (skill refs resolve, no `\bsonnet\b`,
  banner shows v1.7.0).
- **Dress-rehearsal — triage scoring** (follow `triage-tiers` on four sample requests, verify the tier + gates):
  1. `"fix a typo in the footer copy"` → **T0** (0 files-ish, 0 risk) → inline path.
  2. `"add a settings page with profile + notifications tabs"` → **T2** (UI, multi-state, fe+be).
  3. `"change the session cookie max-age to 7 days"` → small, but **risk flag auth** → **T2 via override**.
  4. `"add multi-tenant org workspaces with billing and role-based access"` → **T3** (many files, 3+ domains, payments+auth).
- **Dress-rehearsal — contracts:** from a sample two-component + one-route plan, produce two
  contracts and assert their `Owns` globs are disjoint and every planned file is owned by exactly one.
- **Dress-rehearsal — overlap check:** given two REPORTs where both claim `src/lib/types.ts`,
  assert the check flags the collision.

## 9. Forward interface (Phase 3/4)
- Phase 3 replaces the advisory overlap check with **hard worktree isolation** and restructures
  Execute into Waves 0/1/2; the tier still selects depth, and contracts still define ownership.
- Phase 4 adds the 9-gate chain + blocking Completion Mandate; the tier selects gate strictness.

## 10. Out of scope (Phase 2)
PRD/diagram agents, independent review wave, worktree isolation, the 9-gate chain, and the
Completion Mandate. Triage right-sizes the **existing** pipeline; contracts are advisory.
