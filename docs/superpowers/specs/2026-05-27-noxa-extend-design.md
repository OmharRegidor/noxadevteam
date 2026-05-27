# /noxa-extend — Design Spec

**Date:** 2026-05-27
**Author:** OmharRegidor
**Status:** Draft — awaiting user review
**Companion to:** `/noxa-build` (greenfield) and `/noxa-verify` (QA on existing code)

---

## 1. Problem

`/noxa-build` is designed for **greenfield** feature work: empty folder, fresh schema, no existing patterns to respect. Most real development is **brownfield** — adding to a working codebase with users, data, established patterns, and protected files.

Running `/noxa-build` against an existing codebase today produces predictable failure modes:
- Agents recreate things that already exist (duplicate auth helpers, duplicate UI primitives)
- Agents invent new patterns that conflict with the codebase's conventions
- Agents touch files they shouldn't (e.g., shared infrastructure)
- New features ship while breaking existing features (no regression check)

`/noxa-extend` is the brownfield-aware pipeline that closes those gaps.

---

## 2. Design choices (locked during brainstorming)

| Decision | Choice | Rationale |
|---|---|---|
| Command shape | **Separate command** (`/noxa-extend`) | Clearer mental model; sibling to `/noxa-build` and `/noxa-verify`; no flag complexity |
| Codebase mapping | **Bryl produces `codebase-map.md`** in a dedicated Phase 0 | Single source of truth for all downstream agents; mirrors how Bryl produces `plan.md` |
| Reuse enforcement | **Mandatory `code-reuse-auditor`** before every file write | Reuses existing skill; no new code; strictest possible invocation |
| Regression check | **Franco runs regression sweep in the existing Verify lane** | Reuses the verify-and-fix-loop engine; one new input parameter; no new orchestration |
| Human checkpoints | **Two gates**: after codebase-map, after plan | Bad codebase reading taints everything downstream — worth catching at Gate #1 |

---

## 3. High-level architecture

`/noxa-extend "<feature description>"` is a sibling of `/noxa-build`. Same artifact layout (`.noxa/<slug>/`), same agent personas, same verify-and-fix-loop engine — with two brownfield-specific additions:
1. A new **Phase 0: Codebase Map** that runs *before* planning
2. The verify lane runs a **regression sweep** on existing critical flows

### Pipeline (STEP / PHASE mapping)

| STEP | Phase | Who | Output |
|------|-------|-----|--------|
| 0 | — | Orchestrator | Init dirs, capture git context, write `feature.md` |
| 1 | **Phase 0** Map | Bryl (Codebase Mapping Mode) | `codebase-map.md` |
| 2 | — | **Human gate #1** | Approve / Revise / Cancel |
| 3 | **Phase 1** Plan | Bryl (extend-aware Planning Mode) | `plan.md` |
| 4 | — | **Human gate #2** | Approve / Revise / Cancel |
| 5 | **Phase 2** Execute | Jazelei + Omhar (parallel) | files written + `execution-report.md` |
| 6 | **Phase 3** Verify & Fix | `verify-and-fix-loop` skill + regression sweep | `verify-report.md` + verdict |
| 7 | — | Orchestrator | Final report |

### Reuses (no new infrastructure)

- `verify-and-fix-loop` skill (one new parameter: `regression_flows`)
- `code-reuse-auditor` skill (now MANDATORY, not advisory)
- All 9 agent personas as-is (Bryl gets a new "Codebase Mapping Mode" section)

### New artifacts

- `commands/noxa-extend.md` — orchestrator command (~300 lines)
- One new section in `commands/agents/bryl.md` (`## Codebase Mapping Mode (invoked by /noxa-extend Phase 0)`, ~60 lines)
- README.md addition documenting `/noxa-extend` and the "which command to use" decision chart
- Small additive diff to `skills/verify-and-fix-loop.md` (~30 lines)

---

## 4. Phase 0 — Codebase Map (Bryl, Codebase Mapping Mode)

**Goal:** Give every downstream agent a single, authoritative picture of *what already exists* so they extend instead of recreate.

**Spawned as:** Bryl subagent, **Codebase Mapping Mode** (a new section appended to `commands/agents/bryl.md` alongside the existing `## Planning Mode`). Model: **opus** (the map quality determines everything downstream).

### Inputs Bryl reads

- `.noxa/<slug>/inputs/feature.md` — the feature request
- `package.json` (or equivalents for non-Node stacks)
- Top-level dir structure via `git ls-files | head -200`
- Sample files from `src/`, `app/`, `lib/`, `components/`, `pages/api/` (whatever exists)
- Schema files (`*.prisma`, `supabase/migrations/`, `*.sql`)
- Auth/config touchpoints (`middleware.ts`, `lib/auth*`, `.env.example`)
- Design tokens (`tailwind.config.*`, `tokens.css`, `theme.ts`)

### Output: `.noxa/<slug>/codebase-map.md`

```markdown
# Codebase Map — <slug>

## Stack
- Framework: <e.g., Next.js 14 App Router>
- Database: <e.g., Supabase Postgres>
- Auth: <e.g., Supabase Auth (cookie-based)>
- Styling: <e.g., Tailwind + shadcn/ui>
- Tests: <e.g., Vitest + Playwright>

## Existing schemas (DO NOT recreate)
- `<table_name>` (columns) — source: <file>
- ...

## Existing patterns (FOLLOW these)
- API routes: <convention>
- Auth check: <convention>
- Forms: <convention>
- Server actions: <convention>

## Reusable components (USE these, don't rebuild)
- `<ComponentName>` — `<path>`
- ...

## Design tokens (USE these — no hardcoded values)
- Color tokens: <list>
- Spacing scale: <list>
- Radius scale: <list>

## Critical existing flows (regression-test these)
1. <flow name>
2. <flow name>
3. <flow name>

## Protected files (DO NOT modify without permission)
- <path>
- ...

## Open questions for the human
- <if anything is ambiguous, list here for resolution at Gate #1>
```

### Why each section matters

- **Existing schemas** — stops Omhar inventing a duplicate `users` table
- **Existing patterns** — stops Jazelei building a custom form when react-hook-form is the standard
- **Reusable components** — fed to `code-reuse-auditor` so duplicates fail audit
- **Design tokens** — stops hardcoded colors / spacing drift
- **Critical existing flows** — handed to Franco in Phase 3 for the regression sweep
- **Protected files** — hard "do not touch" list, enforced in Plan and Execute

### Human Gate #1 (after Phase 0)

User sees the map and answers via `AskUserQuestion`:
- **Approve** → continue to Phase 1
- **Revise** → "What did Bryl miss?" → re-spawn with notes → re-display
- **Cancel** → halt; artifacts preserved

After 3 revise cycles, ask "Continue or cancel?"

---

## 5. Phase 1 — Plan (Bryl, extend-aware)

Same Bryl Planning Mode persona as `/noxa-build`, but the orchestrator passes Bryl two artifacts:

1. `.noxa/<slug>/inputs/feature.md` (the request)
2. `.noxa/<slug>/codebase-map.md` (what already exists) ← **new in /noxa-extend**

### Two new mandatory sections in `plan.md`

```markdown
## Reuse plan (REQUIRED — what we will NOT build)
| New thing we'd naively build | Existing thing to reuse instead | Source |
|------------------------------|--------------------------------|--------|
| User session helper          | `requireUser()` from lib/auth.ts | codebase-map.md |
| Date picker UI               | `<DateRangePicker>` from components/ | codebase-map.md |

## Extension contract (REQUIRED — what we WILL add)
- New files to create: <list with paths>
- Files to MODIFY (with reason): <list, must be brief — refactors flagged>
- Files explicitly NOT TOUCHED: matches "Protected files" from codebase-map.md
- Schema migrations needed: <list> — none if reusing existing tables
- New dependencies: <list> — must justify why an existing dep can't be used
```

### Protected-files hard rail

If Bryl's plan proposes modifying any file from `codebase-map.md` → "Protected files", the orchestrator **automatically rejects** the plan and re-spawns Bryl with the violation. The user does **not** see plans that violate this rail.

### Human Gate #2 (after Phase 1)

User reviews:
- Component breakdown + Backend breakdown (same as `/noxa-build`)
- **Reuse plan** (catches "you're rebuilding X")
- **Extension contract** (catches "you're touching files I didn't expect")

Approve / Revise / Cancel — same options as Gate #1.

---

## 6. Phase 2 — Execute (Jazelei + Omhar, parallel, strict reuse)

Same parallel spawn as `/noxa-build` Phase 2, but agent prompts are tightened.

Both Jazelei and Omhar receive:
```
Plan:          .noxa/<slug>/plan.md
Codebase map:  .noxa/<slug>/codebase-map.md   ← NEW
```

### Mandatory skill order, per file

```
1. Skill('code-reuse-auditor')  — MUST run, with codebase-map.md as context.
                                  If auditor returns REUSE → use the existing thing.
                                  If it returns NEW-OK → proceed.
                                  No bypass allowed.
2. Skill('frontend-design') or domain skill
3. Write the file
4. (After all files) Skill('dead-code-detector') + Skill('file-size-guard')
```

### Two halt conditions specific to `/noxa-extend`

1. `code-reuse-auditor` returns REUSE for a file and the agent writes it anyway → **halt** with audit log
2. The agent modifies a file in `codebase-map.md` → "Protected files" → **halt** immediately

### Output

`.noxa/<slug>/execution-report.md` — same as `/noxa-build`, plus:

```markdown
## Reuse audit summary
- code-reuse-auditor invocations: <n>
- REUSE verdicts (used existing thing): <n>
- NEW-OK verdicts (built new): <n>
- BYPASSED: 0   ← must always be 0 to proceed to Phase 3
```

---

## 7. Phase 3 — Verify & Fix (with regression sweep)

Reuses the existing `verify-and-fix-loop` skill — with one new input parameter:

```
Skill("verify-and-fix-loop")

Inputs:
  slug              = <slug>
  target            = files from git diff --stat (this run's Execute output)
  plan              = .noxa/<slug>/plan.md
  cap               = 3
  regression_flows  = [list from codebase-map.md "Critical existing flows"]   ← NEW
```

### What changes inside the loop — only one thing

In the **runtime lane**, Franco's Playwright pass drives **two test groups**:

- **Group A — New feature flows** (from `plan.md` "User Flow" + "Test scenarios" — unchanged)
- **Group B — Regression flows** (from `codebase-map.md` "Critical existing flows" — new)

Each regression flow is driven through its happy path. Any:
- console error
- failed network request (4xx/5xx)
- broken interaction (click does nothing, form rejects valid input)

…becomes a finding with **automatic P1 minimum severity** and `category: regression`.

**Why P1 minimum:** a regression is by definition "we broke something that worked." Even a cosmetic regression outweighs cosmetic issues on a new feature, because users already trust the existing behavior.

### Routing

Regression findings go to Bryl in triage, who assigns them to Jazelei or Omhar based on file location (same logic as today). Fix Mode runs unchanged.

### Gate addition

GREEN requires `regression_findings_open == 0`. A new feature that ships at the cost of breaking the dashboard is **not green**.

---

## 8. STEP 7 — Final Report

```markdown
# /noxa-extend: <slug> — Complete

## Outcome
**Verdict:** GREEN / ESCALATE / BLOCKED   ·   **Verify rounds:** <n>/3
**Runtime verified:** yes / no (<reason>)
**Regression sweep:** passed / N flows broken / not run (reason)

## What was reused (not built)
- <reused thing> — <source>

## What was built (new)
- New files: <count>  ·  Lines: +<add>/-<del>
- Frontend: <component count>  ·  Backend: <route/handler count>

## What the team auto-fixed
- F-00x [Pn] <location> — <what was wrong> → <fix applied> (round <r>)

## Regressions caught and fixed
- F-00x [P1] <location> — <what broke> → <fix applied>

## Still needs you (ESCALATE only)
- F-00y [Pn] <location> — <what's wrong> → <suggested fix>

## Phase artifacts (in .noxa/<slug>/)
- codebase-map.md      — Bryl's read of the existing codebase
- plan.md              — Approved extension plan
- execution-report.md  — Build report (+ reuse audit summary)
- verify-report.md     — Verify & Fix loop result (incl. regression sweep)

## SLC verdict
| Pillar | Status | Notes |
|--------|--------|-------|
| Simple | OK/WARN/FAIL | Reuse ratio — high reuse = simple extension |
| Lovable | OK/WARN/FAIL | Visual review on new feature |
| Complete | OK/WARN/FAIL | New feature states + regression sweep both pass |

## Suggested next step
- GREEN:    review the diff, then commit + ship
- ESCALATE: address remaining items, then re-run /noxa-verify <slug>
- BLOCKED:  see verify-report.md
```

---

## 9. Failure handling

| Failure | Behavior | User sees |
|---|---|---|
| Bryl can't produce codebase-map.md | Halt at Phase 0 | Bryl's error + raw context |
| User REVISEs the map 3 times | Pause at Gate #1 | "Continue or cancel?" |
| Plan proposes touching a Protected file | **Auto-reject**, re-spawn Bryl | User sees only revised plans at Gate #2 |
| code-reuse-auditor BYPASSED in Execute | Halt at Phase 2 | execution-report + bypass evidence |
| Regression flow broken and unfixable after 3 rounds | ESCALATE with regression listed first | verify-report.md flags regression, not new bug |
| App can't be built/run | BLOCKED (runtime lane skipped) | verify-report.md: "runtime not verified" |

---

## 10. Comparison: /noxa-build vs /noxa-extend

| Aspect | /noxa-build | /noxa-extend |
|--------|-------------|--------------|
| Phase 0 (Map) | none | Bryl writes codebase-map.md |
| Human gates | 1 (after plan) | 2 (after map, after plan) |
| Plan sections | Component + Backend breakdown | + Reuse plan + Extension contract |
| Auditor enforcement | Should run | **Must run**, bypass = halt |
| Protected files check | none | Hard rail in Plan + Execute |
| Phase 3 verify lane | Feature-only | Feature + regression sweep |
| Final report | Standard | + "What was reused" + "Regressions caught" |

---

## 11. Implementation surface

When this spec is approved, the implementation plan will produce:

1. **`commands/noxa-extend.md`** — new command file (~300 lines), mirrors `noxa-build.md` structure
2. **`commands/agents/bryl.md`** — append `## Codebase Mapping Mode (invoked by /noxa-extend Phase 0)` section (~60 lines)
3. **`skills/verify-and-fix-loop.md`** — additive change: accept `regression_flows` input, document regression category + P1-minimum rule (~30 lines diff)
4. **`README.md`** — add `/noxa-extend` to commands table + decision chart for "which command to use when"
5. **`docs/superpowers/specs/2026-05-27-noxa-extend-design.md`** — this spec

**No new agents. No new skills.** Pure orchestration + persona-mode extension.

---

## 12. Out of scope

- A `/noxa-migrate` command for major refactors (different problem)
- Cross-repo extension (monorepo workspaces handled; multi-repo not)
- Auto-generation of `codebase-map.md` from a pre-baked schema (Bryl writes it fresh each run)
- Persisting the codebase-map between runs (each `/noxa-extend` invocation regenerates — codebase changes between features)

---

## 13. Success criteria

`/noxa-extend` is successful when:
1. A user runs `/noxa-extend "<feature>"` on an existing Next.js + Supabase project and the resulting code respects existing schemas, patterns, components, and design tokens.
2. The new feature works AND no existing critical flow is broken (regression sweep passes).
3. No file in the user-confirmed "Protected files" list is modified.
4. The user sees a clear "What was reused vs. what was built" breakdown in the final report.
5. The pipeline halts cleanly when reuse is bypassed or when the codebase map can't be produced.
