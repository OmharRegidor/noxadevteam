# Phase 3A — Wave 0 (Spec): PRD + Diagrams

**Status:** Design approved — ready for implementation plan.
**Date:** 2026-06-09
**Part of:** `2026-06-09-team-architecture-roadmap-design.md` (Phase 3, sub-phase A). Depends on Phase 1 (Diwa `recall`) and Phase 2 (triage tiers). Phase 3B (Wave 1 worktree isolation) and 3C (Wave 2 review wave) follow.

Phase 3A makes the team **spec-driven**: before the biggest features are planned, Manny writes a
PRD — problem, users, user stories with acceptance criteria, scope, success metrics, **diagrams**,
and **prior art** — which Bryl's plan then builds on. It adds two skills (`write-prd`, `diagram`)
and a tier-gated Wave 0 PRD step. It does **not** touch execution (3B) or review (3C).

---

## 1. Goal & non-goals

**Goal:**
- A **`write-prd`** skill (Manny) producing `.noxa/<slug>/inputs/prd.md` for **T3** runs.
- A reusable **`diagram`** skill (Mermaid flow / sequence / ERD), used inside the PRD and by Bryl
  for inline plan diagrams.
- Wire the PRD into `/noxa-build` and `/noxa-extend` as a tier-gated Wave 0 step, pulling **prior
  art** from Diwa `recall` (personal vault) + `noxa-memory` (project decisions).
- Bryl's plan **references** the PRD's diagrams when a PRD exists (no duplication).

**Non-goals (later sub-phases / out of scope):**
- Wave 1 worktree isolation (3B) and the Wave 2 independent-review wave (3C).
- A dedicated diagram *persona* or a separate `diagram.md` artifact (diagrams live in `prd.md`).
- A PRD for T0/T1/T2 (T3 only).

## 2. Locked decisions
1. **PRD on T3 only** — T0/T1/T2 plan without a PRD (unchanged).
2. **`diagram` skill, diagrams in the PRD** — one source of truth; Bryl's plan references them.
3. **One `prd.md`** — embeds diagrams + a prior-art section; the UX directive stays its own file.

---

## 3. `write-prd` skill (Manny)

Invoked by the orchestrator's Wave 0 dispatch (Manny writes the file; no solo-command change).

### Output — `.noxa/<slug>/inputs/prd.md`
~~~
# PRD — <feature>

## Problem & why now
<1–3 sentences: the user pain and why it matters>

## Target users
<persona(s) + their job-to-be-done; defer to ux-directive.md if it exists>

## User stories (each with acceptance criteria)
- As a <user>, I want <capability> so that <benefit>.
  - AC: <verifiable> · AC: <verifiable> · AC: <edge/empty/error state>
- ... (3–7 stories)

## Scope & non-goals
- In scope: <bullets>
- Non-goals (explicitly out): <bullets>

## Diagrams
<Flow, Sequence, and ERD via the `diagram` skill — see §4>

## Prior art (from memory)
- From the project (`noxa-memory` decisions/map): <relevant past decisions, reusable pieces>
- From the personal vault (Diwa `recall`): <relevant learnings, or "none logged">

## Success metrics
<how we'll know it worked — qualitative or quantitative>
~~~

### Discipline
- **Every story has acceptance criteria**, including at least one empty/error/edge state.
- The PRD is the WHAT/WHY; it does **not** prescribe file paths or implementation (that's Bryl's plan).
- Keep it under ~150 lines. If a feature is too vague to write stories, say so and ask the user.

## 4. `diagram` skill (reusable)

Mermaid authoring guidance, invoked while writing a PRD (Manny) or an inline plan (Bryl). Produces
the diagram types that fit the feature:
- **Flow** (`flowchart TD`) — the user/decision flow (always, for any feature with a flow).
- **Sequence** (`sequenceDiagram`) — request/response across components (when ≥2 components interact).
- **ERD** (`erDiagram`) — data model (when the feature adds/changes persisted data).

Rules: real entity/field names (no `Foo`/`Bar`); label edges; keep each diagram focused on the
feature, not the whole system. Output raw ```mermaid fenced blocks the caller embeds.

## 5. Persona changes

### `commands/agents/manny.md`
Add a **PRD Mode (Wave 0)** section: when dispatched for Wave 0, write `prd.md` per `write-prd`,
invoking `Skill("diagram")` for the Diagrams section and reading `ux-directive.md` (if present),
`noxa-memory`, and Diwa `recall` output for prior art.

### `commands/agents/bryl.md`
In Planning mode: **if `.noxa/<slug>/inputs/prd.md` exists**, treat it as the source of scope +
diagrams — the plan's ERD/User-Flow sections reference `prd.md` instead of duplicating. **Else**
(no PRD), produce ERD + User Flow inline as today, using `Skill("diagram")` for consistency.

## 6. Integration

### `/noxa-build`
- After Triage (STEP 0.25) and UX Discovery (STEP 0.5), add **STEP 0.6 — Wave 0 PRD (Manny, T3 only)**:
  - **Gate:** run only if `tier == T3`.
  - Dispatch Manny to write `prd.md` (parallel with / after the UX directive). Pass the feature,
    `ux-directive.md` (if present), and the prior-art sources (`noxa-memory` map/decisions + a Diwa
    `recall` on the feature's domain).
  - The pressure-test (STEP 0.75) and Plan (STEP 1) then also read `prd.md` when present.
- **STEP 1 Plan:** Bryl reads `prd.md` if present (scope + diagrams) per §5.

### `/noxa-extend`
Mirror: after Triage (STEP 0.5) and the codebase map, add a **Wave 0 PRD (T3 only)** dispatch before
planning; Bryl's extend-plan references `prd.md` when present. Prior art also includes the per-run
`codebase-map.md`.

## 7. Files
**New:** `skills/write-prd.md`, `skills/diagram.md`
**Modified:** `commands/agents/manny.md`, `commands/agents/bryl.md`, `commands/noxa-build.md`,
`commands/noxa-extend.md`, `AGENTS.md`, `README.md`, `.claude-plugin/plugin.json` (→ **v1.8.0**).

No new commands → no `WRITE_ALLOWED` change. The new `Skill("write-prd")` / `Skill("diagram")`
references resolve once the skill files exist (validator §3). Manny writes `prd.md` via the
orchestrator's Wave 0 dispatch (the orchestrator already has Write), exactly like Gemini writes the
UX directive — so Manny's solo command stays read-only.

## 8. Testing
- **Validator:** `node scripts/validate.mjs` → 0 errors (skill refs resolve, no `\bsonnet\b`, v1.8.0).
- **Dress-rehearsal (T3):** follow `write-prd` + `diagram` for a sample T3 feature
  (`"multi-tenant org workspaces with billing + RBAC"`): produce a `prd.md` with 3–7 stories each
  having acceptance criteria, a Flow + Sequence + ERD (real names), and a prior-art section. Confirm
  a Bryl plan would reference those diagrams (no duplication).
- **Dress-rehearsal (T2):** confirm a T2 feature plans **inline** (ERD + User Flow in the plan) with
  **no** PRD produced.

## 9. Forward / out of scope
- **3B (Wave 1):** hard worktree isolation for builders (replaces Phase 2's advisory overlap check).
- **3C (Wave 2):** independent parallel review wave with veto/kill.
- Out of scope here: any execution or review change; a diagram persona; PRDs below T3.
