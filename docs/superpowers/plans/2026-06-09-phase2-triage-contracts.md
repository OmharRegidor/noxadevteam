# Phase 2 — Triage + Contracts Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give Bryl two new skills — `triage-tiers` (score a request into T0–T3 that right-sizes the run) and `contract-authoring` (per-builder contracts with disjoint exclusive file ownership) — and wire them into `/noxa-build` and `/noxa-extend`.

**Architecture:** Two new `skills/*.md` files (instructions, no executable code) plus targeted edits to the two orchestrator commands and the Bryl persona. Triage runs early and sets a `tier` + derived gates (`run_ux`, `run_pressure_test`, `run_plan_and_checkpoint`); contracts are appended to `plan.md` and consumed by the existing Execute step, with an advisory post-Execute overlap check. No wave restructure (Phase 3).

**Tech Stack:** Claude Code plugin (Markdown commands/agents/skills + frontmatter); Node 18 validator (`scripts/validate.mjs`). Spec: `docs/superpowers/specs/2026-06-09-phase2-triage-contracts-design.md`.

---

## Conventions for this plan
- **The test/gate is the validator.** After every file change run `node scripts/validate.mjs` and require `0 errors`. It verifies `Skill("…")` references resolve, frontmatter is valid, and no stale model strings (`\bsonnet\b`) slipped in.
- **Branch:** continue on `feat/phase2-triage-contracts`. Do not push; the user pushes when ready.
- **Commit after each task** (each task leaves the validator green).
- **No `Co-Authored-By` trailers** (repo owner's global rule). Clean commit messages.
- Tasks 1–8 are file changes (subagent-automatable). **Task 9 is a main-session dress-rehearsal** (behavioral verification by following the skills).
- For the orchestrator-file edits (Tasks 4–5): the full text of every inserted block is given here. Locate insertions by the **stable `## STEP …` headings** named in each step — read the file region first, then insert/prefix exactly as specified.

## File structure
| File | Create/Modify | Responsibility |
|------|---------------|----------------|
| `skills/triage-tiers.md` | Create | Scoring rubric → tier + derived gates; writes `triage.md`. |
| `skills/contract-authoring.md` | Create | Per-builder contracts with disjoint ownership; writes `## Per-agent contracts` into `plan.md`. |
| `commands/agents/bryl.md` | Modify | Triage note + contract-authoring step in Planning mode. |
| `commands/noxa-build.md` | Modify | STEP 0.25 Triage, tier gates, contracts, overlap check, T0 fast-path. |
| `commands/noxa-extend.md` | Modify | Mirror of the same wiring. |
| `AGENTS.md` | Modify | Register the two new skills. |
| `README.md` | Modify | One-line triage+contracts note. |
| `.claude-plugin/plugin.json` | Modify | Version `1.6.0 → 1.7.0`. |

---

## Task 1: Create the `triage-tiers` skill

**Files:** Create `skills/triage-tiers.md`

- [ ] **Step 1: Write the file** with EXACTLY this content (between the markers, exclude them):

BEGIN-FILE
---
name: triage-tiers
description: Score a build request into a tier (T0 solo, T1 pair, T2 squad, T3 full) that right-sizes the pipeline. Adds points for files touched, domains, and complexity keywords; a risk flag (auth, payments, PII, infra, migration, data-delete) forces a minimum of T2. Writes .noxa/<slug>/inputs/triage.md with the tier plus which steps and agents run. Auto-picked, shown with a one-line rationale, user-overridable. Used by /noxa-build and /noxa-extend at the start of a run.
---

# Triage Tiers

Right-size the run before investing in it. A copy tweak should not spin up a squad; an auth change
should never be a solo. This skill scores the request and picks a tier the orchestrator uses to
gate the rest of the pipeline.

## Inputs
- The feature description (the run's `$ARGUMENTS` / `feature.md`).
- `.noxa/memory/codebase-map.md` if it exists (to estimate files + domains touched).

## Score (additive)
| Signal | Points |
|---|---|
| Files touched (estimate) | 0–1 → 0 · 2–3 → 1 · 4–8 → 2 · 9+ → 3 |
| Domains (frontend, backend, data/db, infra, mobile) | 1 → 0 · 2 → 1 · 3+ → 2 |
| Complexity keywords (new flow/page, migration, integration, async, state machine, realtime) | +1 each, capped at +2 |

**Tier from total:** `0 → T0` · `1–2 → T1` · `3–5 → T2` · `6+ → T3`.

## Risk override
If the request touches any of — **auth/login/session, payments/money/billing, PII/personal data,
infra/deploy/CI, database migration, data deletion** — raise the tier to a **minimum of T2** (never
T0/T1), regardless of score. State the override when it fires. The override only raises, never lowers.

## Tier → pipeline plan
| Tier | UX discovery | Pressure-test | Plan + checkpoint | Builders | Review |
|---|---|---|---|---|---|
| T0 solo | no | no | no (inline) | 1 (dominant domain) | static only |
| T1 pair | if UI | no | yes | 1–2 + contracts | verify-fix light (Franco + static) |
| T2 squad | if UI | yes | yes | 2 + contracts | Gemini · Franco · Custodio |
| T3 full | if UI | yes | yes | 2–3 + contracts | all reviewers; security always; +Manny, +Gab if infra, +Android if mobile |

Derived flags the orchestrator reads: `run_ux = tier ≥ T1 AND ui_facing`,
`run_pressure_test = tier ≥ T2`, `run_plan_and_checkpoint = tier ≥ T1`.

## Output — write `.noxa/<slug>/inputs/triage.md`
~~~
# Triage — <slug>
Tier: <T0|T1|T2|T3> (<solo|pair|squad|full>)
Score: <n>  (files: <n>, domains: <n>, complexity: <n>)
Risk flags: [<list or none>]  <"→ override applied (min T2)" if it fired>
Run: ux=<yes/no> · pressure-test=<yes/no> · plan+checkpoint=<yes/no>
Builders: <list>
Review lanes: <list>
Rationale: <one line>
~~~

## Banner + override
After writing `triage.md`, the orchestrator prints one line and proceeds (no blocking prompt):
`🧭 Triage: <tier> (<name>) — <n files · domains · risk> → proceeding. Reply 'tier T<n>' to override.`
If the user replies `tier T<n>` before the next gate, overwrite the tier in `triage.md`, recompute
the derived flags, and continue.

## Boundaries
- A tier sizes the run; it is an estimate, not a contract. When between two tiers, pick the higher.
- The risk override never lowers a tier — only raises it.
- This skill scores and routes only; it does not plan or build.
END-FILE

- [ ] **Step 2: Validate** — Run `node scripts/validate.mjs`. Expected: `0 errors`.
- [ ] **Step 3: Commit**
```bash
git add skills/triage-tiers.md
git commit -m "feat(triage): add triage-tiers skill (T0-T3 scoring + risk override)"
```

---

## Task 2: Create the `contract-authoring` skill

**Files:** Create `skills/contract-authoring.md`

- [ ] **Step 1: Write the file** with EXACTLY this content (between the markers, exclude them):

BEGIN-FILE
---
name: contract-authoring
description: Turn Bryl's plan into one contract per builder with EXCLUSIVE file ownership — owned-file globs that must be disjoint across agents — plus types/signatures, a verifiable DONE-WHEN checklist, DO-NOT guardrails, and a REPORT format. Writes a "## Per-agent contracts" section into .noxa/<slug>/plan.md so parallel builders never collide. Used by Bryl in the Plan step for tiers >= T1.
---

# Contract Authoring

Parallel builders are only safe when no two of them can touch the same file. This skill turns the
plan's file-by-file task list into a contract per builder, with disjoint ownership and a clear
definition of done.

## Inputs
- `.noxa/<slug>/plan.md` (the file-by-file task list + component/backend breakdown).
- The tier's builder list (from `.noxa/<slug>/inputs/triage.md`).
- `.noxa/memory/codebase-map.md` "Protected files" (never owned by anyone).

## Procedure
1. Group every planned file under exactly one builder by domain (frontend → Jazelei, backend →
   Omhar, etc.).
2. If a file is needed by two builders (e.g. a shared type), assign it to ONE owner and record the
   interface the other consumes under **Types & signatures**.
3. **Verify disjointness:** the union of `Owns` globs across contracts must not overlap. If they do,
   reassign until disjoint. This is a hard requirement — never finish with overlapping ownership.
4. Write one contract per builder into a `## Per-agent contracts` section of `plan.md`.

## Contract format (one per builder)
~~~
### Contract: <Agent> (<domain>)
- Owns (exclusive): <glob/path list>
- Types & signatures: <interfaces/props/route shapes this agent implements>
- DONE-WHEN: <verifiable checklist from the plan's test scenarios + breakdown>
- DO-NOT: <other domains, protected files, shared tokens, scope creep>
- REPORT: files written · which DONE-WHEN items pass · any deviations
~~~

## Boundaries
- Ownership globs MUST be disjoint; a file owned by two agents is a defect to fix before finishing.
- Never assign a "Protected file" (from the codebase map) to any builder.
- Contracts describe ownership and done-ness; they do not write code.
- For a single-builder run, still emit the one contract — DONE-WHEN/DO-NOT/REPORT still apply and
  disjointness is trivially satisfied.
END-FILE

- [ ] **Step 2: Validate** — Run `node scripts/validate.mjs`. Expected: `0 errors`.
- [ ] **Step 3: Commit**
```bash
git add skills/contract-authoring.md
git commit -m "feat(contracts): add contract-authoring skill (disjoint exclusive ownership)"
```

---

## Task 3: Wire the two skills into Bryl's persona

**Files:** Modify `commands/agents/bryl.md`

- [ ] **Step 1: Add a Triage Mode section.** In `commands/agents/bryl.md`, find the line that begins the Planning Mode section:
`## Planning Mode (invoked by /noxa-build Phase 1)`
Insert this block immediately **before** that heading:

```markdown
## Triage Mode (invoked by /noxa-build STEP 0.25 and /noxa-extend)

When invoked to triage, score the request and pick a tier that right-sizes the run.
Invoke `Skill("triage-tiers")`, follow its rubric and risk override, write
`.noxa/<slug>/inputs/triage.md`, and return the tier + derived flags. Triage sizes the run; it
does not plan or build.

---

```

- [ ] **Step 2: Add the contract-authoring step to Planning Mode.** In the same file, inside the Planning Mode "Output structure" area, find the line:
`## File-by-file task list (ordered)`
…and after the whole plan skeleton, find the closing `~~~` of the plan template, then find the "Discipline rules" heading:
`### Discipline rules`
Insert this block immediately **before** `### Discipline rules`:

```markdown
### Per-agent contracts (tier ≥ T1)

After the file-by-file task list, if the run's tier is T1 or higher, invoke
`Skill("contract-authoring")` to append a `## Per-agent contracts` section to `plan.md`: one
contract per builder with **disjoint** exclusive file ownership, types/signatures, a verifiable
DONE-WHEN checklist, DO-NOT guardrails, and a REPORT format. Never finish a plan with two builders
owning the same file.

```

- [ ] **Step 3: Validate** — Run `node scripts/validate.mjs`. Expected: `0 errors` (the two `Skill("…")` references now resolve to the files created in Tasks 1–2).
- [ ] **Step 4: Commit**
```bash
git add commands/agents/bryl.md
git commit -m "feat(bryl): add Triage Mode + contract-authoring step to Planning"
```

---

## Task 4: Wire triage + contracts into `/noxa-build`

**Files:** Modify `commands/noxa-build.md`

Read the file first to locate the named headings. Make these edits:

- [ ] **Step 1: Add STEP 0.25 to the orchestration vocabulary mapping.** Find the mapping line:
`- STEP 0 Initialize  — pre-phase`
Insert immediately **after** it:
```
- STEP 0.25 Triage (`triage-tiers`) — score → tier T0–T3; right-sizes the run (pre-phase)
```

- [ ] **Step 2: Insert the STEP 0.25 section.** Find the heading `## STEP 0.5 — UX Discovery (Gemini, Opus 4.8) — UI-facing features only` and insert this block immediately **before** it:

```markdown
## STEP 0.25 — Triage (triage-tiers)

Right-size the run before investing in it. Invoke `Skill("triage-tiers")` with the feature
description and `.noxa/memory/codebase-map.md`. It writes `.noxa/<slug>/inputs/triage.md` with the
**tier** (T0/T1/T2/T3) and the derived flags `run_ux`, `run_pressure_test`,
`run_plan_and_checkpoint`, plus the `builders` and `review_lanes` for this run.

Print one banner line and proceed (auto-pick + override):
`🧭 Triage: <tier> (<name>) — <n files · domains · risk> → proceeding. Reply 'tier T<n>' to override.`
If the user replies `tier T<n>` before the next gate, update `triage.md` and recompute the flags.

The tier governs the rest of the pipeline:
- **T0 (solo) → fast-path.** Skip STEP 0.5–4. Dispatch ONE specialist for the dominant domain
  (frontend → Jazelei, backend → Omhar, otherwise Bryl) to implement the change inline against
  `feature.md`. Then run a static check (`tsc --noEmit` / lint / build if the repo has them), show
  `git diff --stat HEAD`, and go to STEP 5. No checkpoint.
- **T1/T2/T3** continue below, with each optional step gated by the triage flags.

---
```

- [ ] **Step 3: Gate UX Discovery.** Under `## STEP 0.5 — UX Discovery …`, find its first sub-step `1. **Gate on UI-facing work.**` and insert this sentence immediately before it:
```markdown
0. **Gate on tier.** Skip this entire step unless `run_ux` is true (tier ≥ T1 and UI-facing). T0 never reaches here.
```

- [ ] **Step 4: Gate the Pressure-test.** Under `## STEP 0.75 — Pressure-test the approach (predict-pressure-test)`, find its first numbered step and insert immediately before it:
```markdown
0. **Gate on tier.** Run this step only if `run_pressure_test` (tier ≥ T2). Skip for T0/T1.
```

- [ ] **Step 5: Add contract-authoring to the Plan step.** Under `## STEP 1 — Plan (Bryl, Opus 4.8)`, find the line `Read `.noxa/<slug>/plan.md` after Bryl returns.` and insert immediately **before** it:
```markdown
For `tier ≥ T1`, Bryl also invokes `Skill("contract-authoring")` so `plan.md` ends with a
`## Per-agent contracts` section (one disjoint-ownership contract per builder). The Execute step
hands each builder its contract.

```

- [ ] **Step 6: Gate the Checkpoint.** Under `## STEP 2 — Checkpoint (the ONLY human gate)`, insert right after the heading:
```markdown
**Gate:** run only if `run_plan_and_checkpoint` (tier ≥ T1). T0 took the fast-path and never reaches here.

```

- [ ] **Step 7: Pass contracts to builders + add the overlap check.** Under `## STEP 3 — Execute (Jazelei + Omhar, Opus 4.8, parallel)`, find the line `After both return:` and insert this block immediately **before** it:
```markdown
Pass each builder its contract from `plan.md` (`## Per-agent contracts`): include its `Owns` set,
DONE-WHEN, DO-NOT, and the REPORT format in the spawn prompt. A builder must stay within its `Owns`
files.

**Ownership overlap check (advisory).** After both builders return, collect each builder's reported
file list (REPORT) and run `git diff --name-only HEAD`. In the execution report, flag:
- any changed file matched by ≥2 contracts' `Owns` globs (overlapping ownership),
- any changed file written by an agent that does not own it (boundary violation),
- any changed file owned by no contract (unassigned change).
This is advisory in Phase 2 (it does not halt). Phase 3 replaces it with hard worktree isolation.

```

- [ ] **Step 8: Gate review lanes by tier.** Under `## STEP 4 — Verify & Fix loop (PHASE 3)`, find the line that begins `Pass it:` and insert immediately **before** it:
```markdown
Select review lanes from triage's `review_lanes`: **T1** = light (Franco functional + static only);
**T2** = Gemini · Franco · Custodio (the default below); **T3** = all reviewers with **security
always** (Custodio), plus Manny (scope), Gab (if infra changed), Android (if mobile).

```

- [ ] **Step 9: Validate** — Run `node scripts/validate.mjs`. Expected: `0 errors`.
- [ ] **Step 10: Commit**
```bash
git add commands/noxa-build.md
git commit -m "feat(noxa-build): triage tiers + contracts + overlap check + T0 fast-path"
```

---

## Task 5: Mirror the wiring into `/noxa-extend`

**Files:** Modify `commands/noxa-extend.md`

Read the file first. `/noxa-extend` maps existing code (Phase 0) then plans, executes, and verifies with a regression sweep. Apply the same triage + contracts wiring.

- [ ] **Step 1: Insert a Triage step after the codebase-map step.** Find the heading for the codebase-mapping step (it follows STEP 0 init; it is the step that produces `codebase-map.md`). Immediately **after** that step's section (before the pressure-test step), insert:
```markdown
## STEP 0.5 — Triage (triage-tiers)

Invoke `Skill("triage-tiers")` with the feature description and `.noxa/<slug>/codebase-map.md`.
It writes `.noxa/<slug>/inputs/triage.md` with the tier and the derived flags `run_pressure_test`,
`run_plan_and_checkpoint`, plus `builders` and `review_lanes`. Print:
`🧭 Triage: <tier> (<name>) — <n files · domains · risk> → proceeding. Reply 'tier T<n>' to override.`
- **T0** → fast-path: dispatch ONE specialist (dominant domain) to implement inline against the
  feature + codebase map, run a static check, show `git diff --stat`, then go to the final report.
- **T1/T2/T3** continue, gating the pressure-test (`tier ≥ T2`) and review depth by tier.

---
```

- [ ] **Step 2: Gate the pressure-test.** Find the `/noxa-extend` pressure-test step and insert, right after its heading:
```markdown
**Gate:** run only if `run_pressure_test` (tier ≥ T2).

```

- [ ] **Step 3: Add contracts to its plan step.** Find the Bryl planning step (the one that produces `plan.md` with strict reuse) and insert, immediately before its "read plan.md after Bryl returns" line (or at the end of the step):
```markdown
For `tier ≥ T1`, Bryl also invokes `Skill("contract-authoring")` to append a `## Per-agent
contracts` section to `plan.md` (disjoint ownership per builder), honoring the codebase map's
Protected files (never owned).

```

- [ ] **Step 4: Pass contracts + overlap check in its Execute step.** Find `## STEP 5 — Phase 2: Execute (Jazelei + Omhar, Opus 4.8, parallel, strict reuse)`. After both builders are spawned (before the verify/regression step), insert:
```markdown
Pass each builder its contract from `plan.md`. After both return, run the **ownership overlap
check** (advisory): cross-check reported files + `git diff --name-only HEAD` against the contracts'
`Owns` globs; flag overlaps, boundary violations, and unassigned changes in the execution report.

```

- [ ] **Step 5: Validate** — Run `node scripts/validate.mjs`. Expected: `0 errors`.
- [ ] **Step 6: Commit**
```bash
git add commands/noxa-extend.md
git commit -m "feat(noxa-extend): mirror triage tiers + contracts + overlap check"
```

---

## Task 6: Register the two skills in `AGENTS.md`

**Files:** Modify `AGENTS.md`

- [ ] **Step 1: Add two Skills-table rows.** Find this row:
`| `predict-pressure-test` | Pre-plan 4-lens panel that votes GO / CAUTION / STOP on an approach |`
Insert immediately **after** it:
```markdown
| `triage-tiers` | Score a request → tier T0–T3 (with risk override) that right-sizes the run |
| `contract-authoring` | Per-builder contracts with disjoint exclusive file ownership, DONE-WHEN, DO-NOT, REPORT |
```

- [ ] **Step 2: Validate** — Run `node scripts/validate.mjs`. Expected: `0 errors`.
- [ ] **Step 3: Commit**
```bash
git add AGENTS.md
git commit -m "docs: register triage-tiers + contract-authoring skills in AGENTS.md"
```

---

## Task 7: Note triage + contracts in `README.md`

**Files:** Modify `README.md`

- [ ] **Step 1: Add a sentence to the pipeline description.** Find this line in the `/noxa-build` pipeline list:
`1. **Pressure-test** *(non-trivial features)* — before investing in a full plan, a 4-lens panel`
Insert this new numbered-context note immediately **before** that line:
```markdown
0.5. **Triage** — every run is scored into a tier (**T0 solo · T1 pair · T2 squad · T3 full**) that right-sizes the pipeline; anything touching auth/payments/infra is forced to at least T2. Higher tiers also get **per-agent contracts** with exclusive file ownership so parallel builders never collide. See `triage-tiers` and `contract-authoring`.
```

- [ ] **Step 2: Validate** — Run `node scripts/validate.mjs`. Expected: `0 errors`.
- [ ] **Step 3: Commit**
```bash
git add README.md
git commit -m "docs: describe triage tiers + contracts in README"
```

---

## Task 8: Bump version to 1.7.0

**Files:** Modify `.claude-plugin/plugin.json`

- [ ] **Step 1: Bump version.** Change `  "version": "1.6.0",` to `  "version": "1.7.0",`.
- [ ] **Step 2: Validate** — Run `node scripts/validate.mjs`. Expected: `OK  noxadevteam v1.7.0 — N files validated, 0 errors`.
- [ ] **Step 3: Commit**
```bash
git add .claude-plugin/plugin.json
git commit -m "chore: bump noxadevteam to v1.7.0 (triage tiers + contracts)"
```

---

## Task 9: Dress-rehearsal acceptance test (MAIN session)

Behavioral verification by following the two skills' rubrics. No repo files are written — this only
exercises the scoring/contract logic against sample inputs and confirms the expected outputs.

- [ ] **Step 1: Triage scoring — four samples.** For each request, apply `skills/triage-tiers.md` and confirm the tier:
  1. `"fix a typo in the footer copy"` → **T0** (≤1 file, no risk) → fast-path.
  2. `"add a settings page with profile + notifications tabs"` → **T2** (UI, multi-state, fe+be).
  3. `"change the session cookie max-age to 7 days"` → small score but **risk flag: auth** → **T2 (override)**.
  4. `"add multi-tenant org workspaces with billing and role-based access"` → **T3** (many files, 3+ domains, payments+auth).
  Expected: tiers T0, T2, T2(override), T3 respectively, each with a one-line rationale and correct derived gates.

- [ ] **Step 2: Contract disjointness.** Take a sample plan with files `src/components/Settings.tsx`, `src/app/settings/page.tsx` (frontend) and `src/app/api/settings/route.ts`, `src/lib/settings.ts` (backend). Apply `skills/contract-authoring.md` and confirm: two contracts (Jazelei, Omhar), `Owns` globs **disjoint**, every file owned by exactly one agent, each with DONE-WHEN/DO-NOT/REPORT.

- [ ] **Step 3: Overlap check.** Given two REPORTs where Jazelei wrote `src/lib/settings.ts` (owned by Omhar), confirm the overlap-check logic flags it as a **boundary violation**.

- [ ] **Step 4 (optional, real run):** Once the plugin reloads, run `/noxa-build "fix a typo in the footer"` and confirm the triage banner shows **T0** and the fast-path (no checkpoint).

---

## Self-review (completed during planning)
- **Spec coverage:** scoring rubric + risk override (Task 1), tier→pipeline + derived flags (Task 1 + Task 4 gates), contract format + disjoint ownership (Task 2), Bryl integration (Task 3), `/noxa-build` wiring incl. STEP 0.25, gates, contracts, overlap check, T0 fast-path (Task 4), `/noxa-extend` mirror (Task 5), AGENTS/README/version (Tasks 6–8), testing (Task 9). All spec sections map to a task.
- **Naming consistency:** skills `triage-tiers` / `contract-authoring`; flags `run_ux` / `run_pressure_test` / `run_plan_and_checkpoint`; section `## Per-agent contracts`; tiers `T0`–`T3` — consistent across all tasks.
- **No placeholders:** both skills' full content is inline; every insert block is given verbatim; the `<…>` tokens are intentional template fields inside skill/contract templates.

## Out of scope (Phase 2)
Wave 0/1/2 restructure, PRD/diagram agents, the independent-review wave, hard worktree isolation, the 9-gate chain, and the Completion Mandate — all Phase 3/4.
