# Design Spec: `/noxa-build` Pipeline

**Date:** 2026-05-17
**Status:** Approved (brainstorming sign-off)
**Topic:** End-to-end feature build pipeline for Noxa's Dev Team plugin

---

## Problem

The existing `/noxadevteam` command reviews code that already exists. There is no Noxa workflow for the upstream half of the job: turning a feature description into a planned, executed, reviewed, and tested implementation in one coherent pass.

Three failure modes the team currently hits without that pipeline:

1. **Duplicate code** — agents write a new `Button` when one already exists; create a new CSS rule when a design token covers it. No "scan before write" discipline.
2. **Dead code accumulation** — unused exports, commented-out blocks, and orphan TODOs pile up because no audit pass runs after execution.
3. **Unmaintainable file sizes** — components grow past 1000 lines without being split, making future edits hard.

A coordinated pipeline that bakes Plan → Execute → Review → Test discipline into one command, with skill-enforced guardrails at each phase, eliminates these.

---

## Goals

- A single command, `/noxa-build "<feature description>"`, that runs the full Plan → Execute → Review → Test pipeline with one human checkpoint after Planning.
- Reuse the existing 9 personas (no new agents added).
- New capabilities live as standalone, on-demand-loaded skill files so they can be reused across the plugin (and by `/noxadevteam` too).
- "Opus plans, Sonnet executes" model allocation — put the expensive model where errors cascade.
- Backwards-compatible — every existing command keeps working unchanged.

## Non-goals

- Auto-applying review fixes (`/noxa-fix`) — deferred. Manual triage is cheaper for v1.
- Phase-resume capability (`--resume-from <phase>`) — deferred.
- CI integration — separate concern, can layer on top later.
- Greenfield project scaffolding — the pipeline targets feature work in existing codebases.

---

## Architecture

### Pipeline shape

```
/noxa-build "add Stripe checkout"
       │
       ▼
┌──────────────────────────────────────────────────────────────┐
│ Phase 1: PLAN     (spawn: Bryl, OPUS 4.7, 1 agent)           │
│   Skills loaded: react-best-practices, typescript-best-      │
│                  practices                                    │
│   Output: .noxa/<slug>/plan.md                               │
│           (scope, ERD, flow, component spec, file-by-file    │
│            task list, test scenarios)                         │
└──────────────────────────────────────────────────────────────┘
       │  ⏸️  CHECKPOINT — user approves plan.md
       ▼
┌──────────────────────────────────────────────────────────────┐
│ Phase 2: EXECUTE  (spawn: Jazelei + Omhar, SONNET, parallel) │
│   Skills: code-reuse-auditor (pre)                           │
│           frontend-design (Jazelei, pre-JSX)                 │
│           dead-code-detector (post)                          │
│           file-size-guard (post)                             │
│   Mode: Build (Mode B) — implements Bryl's spec              │
│   Output: code commits + .noxa/<slug>/execution-report.md    │
└──────────────────────────────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────────────────────┐
│ Phase 3: REVIEW   (spawn: relevant reviewers, SONNET +       │
│                          Gemini Opus if frontend touched)    │
│   Default: Custodio + Franco. Gemini added when frontend.    │
│   Skills (audit pass): dead-code-detector, file-size-guard   │
│   Output: .noxa/<slug>/review.md (P0–P3 + ship verdict)      │
│                                                              │
│   Halt-on-P0: pipeline stops before Phase 4 if any P0 found. │
└──────────────────────────────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────────────────────┐
│ Phase 4: TEST     (spawn: Franco, SONNET, 1 agent)           │
│   Skill: playwright-e2e                                       │
│   Generates: tests/e2e/<slug>.spec.ts                        │
│   Runs:      npx playwright test --reporter=line             │
│   Output:   .noxa/<slug>/test-report.md                      │
└──────────────────────────────────────────────────────────────┘
       │
       ▼
   Final unified report (main session)
```

### Phase artifact layout (per feature)

```
.noxa/
  <slug>/                      # one folder per feature; slug = kebab-cased feature
    inputs/
      feature.md               # the original $ARGUMENTS request
    plan.md                    # Bryl's plan (committed)
    execution-report.md        # what was built + reuse/dead-code/size results
    review.md                  # P0-P3 review findings
    test-report.md             # Playwright results
    artifacts/                 # screenshots, raw logs — gitignored
```

`.noxa/*/artifacts/` is gitignored. The four `.md` reports are committed so the planning trail lives with the code.

`.noxa/` is chosen over `.planning/` to avoid colliding with the `gsd` plugin's `.planning/` directory.

### Model allocation rule: "Opus plans, Sonnet executes"

| Context | Agent | Model | Why |
|---|---|---|---|
| `/noxa-build` Phase 1 | Bryl | **Opus 4.7** | Planning errors cascade through all downstream phases — highest leverage point for Opus. |
| `/noxa-build` Phase 2 | Jazelei | **Sonnet** | Implementing Bryl's detailed plan; Sonnet handles spec-faithful execution well. |
| `/noxa-build` Phase 2 | Omhar | **Sonnet** | Same as Jazelei. |
| `/noxa-build` Phase 3 | Custodio, Franco | **Sonnet** | Structured domain review; Sonnet sufficient. |
| `/noxa-build` Phase 3 | Gemini | **Opus 4.7** | Visual design judgment needs Opus. |
| `/noxa-build` Phase 4 | Franco | **Sonnet** | Test generation from a specified plan; Sonnet sufficient. |
| Solo `/jazelei` review | Jazelei | **Opus 4.7** | No upstream plan; Jazelei makes design judgments alone. |
| Solo `/gemini` review | Gemini | **Opus 4.7** | Visual judgment. |
| `/noxadevteam` Gemini, Jazelei | both | **Opus 4.7** | Same reason — review-context judgment. |
| `/noxadevteam` other 7 | each | **Sonnet** | Structured review. |

The context-dependent model for Jazelei/Omhar is implemented by the `/noxa-build` orchestrator passing `model: "sonnet"` to the spawn — overriding the agent file's default. Solo invocations use the agent file's default.

---

## The six new skills

Each lives as `skills/<name>.md`. Skills are loaded on demand via the Skill tool — zero cost when not invoked.

### 1. `react-best-practices` (knowledge skill)
Invoked by Bryl in Phase 1 (stack-aware planning) and Jazelei in Phase 2 (pre-JSX).

Enforces:
- No `useEffect` for derived state; no `useState` for server data.
- Stable keys, proper cleanup, dependency-array correctness, no stale closures.
- Composition over configuration. No god components (>10 props or >3 `useState`).
- `memo` / `useCallback` / `useMemo` only with measured cause.
- Error boundaries and Suspense boundaries where state can fail or load.
- Server vs client component placement (Next.js / RSC aware).

### 2. `typescript-best-practices` (knowledge skill)
Invoked by Bryl in Phase 1; Jazelei and Omhar in Phase 2.

Enforces:
- No `any`, no `as any`, no non-null `!` — use `unknown` plus narrowing.
- Discriminated unions over optional-field soup.
- `satisfies` instead of annotation when inference is fine.
- Branded types for IDs (`UserId` is not `string`).
- No `enum` — use literal unions or `as const` objects.
- Strict mode required. Proper React types (`ReactNode` vs `ReactElement`).

### 3. `code-reuse-auditor` (procedural skill — PRE-WRITE)
Invoked by Jazelei and Omhar BEFORE writing any new component, util, hook, or style. This is the skill that directly addresses the "agent creates duplicate code / new CSS" pain point.

Procedure:
1. Restate what's about to be built.
2. Grep and Glob the codebase for matches: `components/`, `lib/`, `utils/`, `hooks/`, theme/token files.
3. Return one of three verdicts:
   - **REUSE** — existing match at `<path>`. Agent uses it; does not create a duplicate.
   - **EXTEND** — close fit at `<path>`. Agent adds a prop or variant instead of duplicating.
   - **BUILD NEW** — no match; agent builds and must state why nothing existing fits.
4. Agent's Build mode output MUST cite the verdict in its rationale.

### 4. `dead-code-detector` (procedural skill — POST-WRITE)
Invoked by Jazelei and Omhar after writing, before marking Phase 2 done. Also invoked as an audit pass during Phase 3 review.

Procedure:
1. For each export in changed files, grep usages across the codebase.
2. Run `npx ts-prune` if available; else `tsc --noEmit --strict` to surface unused.
3. Flag unused exports, unused params, unused imports, commented-out blocks >3 lines, orphan `TODO:` markers without ticket refs.
4. Auto-remove safe items (unused imports/params); flag the rest for human decision.
5. Emit a short report into `.noxa/<slug>/execution-report.md`.

### 5. `file-size-guard` (procedural skill — POST-WRITE)
Invoked by Jazelei and Omhar after any file write. Also invoked as an audit pass during Phase 3 review.

Thresholds: **500 warn / 1000 block**.

Procedure:
1. Count non-blank, non-comment lines per changed file.
2. **500–999 lines** → WARN: suggest a split (sub-components, hooks, types, constants).
3. **≥1000 lines** → BLOCK: agent must split before continuing.
4. Suggested split patterns:
   - Sub-components → `<File>/<Sub>.tsx`
   - Hooks → `hooks/use<Name>.ts`
   - Types → co-located `types.ts`
   - Constants → co-located `constants.ts`

### 6. `playwright-e2e` (procedural skill — TEST phase)
Invoked by Franco in Phase 4.

Procedure:
1. Read `plan.md` flow diagram and "Test scenarios" section.
2. Check existing `tests/e2e/` for established patterns; follow them.
3. Generate `tests/e2e/<slug>.spec.ts` covering: golden path, validation errors, loading/empty/error states, auth/permission cases.
4. Run `npx playwright test tests/e2e/<slug>.spec.ts --reporter=line`.
5. On failure, capture screenshot and diagnose (assertion bug vs real bug).
6. Write `test-report.md` with pass/fail summary plus flakiness flags.

---

## Agent role assignments and persona changes

Reusing all 9 existing personas. No new agents.

### Per-agent role in `/noxa-build`

| Agent | Phase | Model in pipeline | Skills invoked | Persona edits |
|---|---|---|---|---|
| Bryl | 1 Plan | Opus 4.7 | `react-best-practices`, `typescript-best-practices` | **Add Planning Mode section** |
| Jazelei | 2 Execute | Sonnet | `code-reuse-auditor`, `frontend-design`, `dead-code-detector`, `file-size-guard` | Add 3 skill pointers to existing Mode B |
| Omhar | 2 Execute | Sonnet | `code-reuse-auditor`, `dead-code-detector`, `file-size-guard` | **Add Mode B (Build)** parallel to Jazelei's |
| Custodio | 3 Review (default) | Sonnet | (none new) | None |
| Gemini | 3 Review (if frontend touched) | Opus 4.7 | (existing) | None |
| Franco | 3 Review + 4 Test owner | Sonnet | `playwright-e2e` (Phase 4) | **Add Mode B (Test Authoring)** + Playwright tools in solo command |
| Manny, Gab, Android | Not in default flow | — | — | None |

### Bryl Planning Mode (the largest single persona edit)

New section in `commands/agents/bryl.md`:

```
## Planning Mode (invoked by /noxa-build Phase 1)

Before producing plan.md you MUST:
1. Read .noxa/<slug>/inputs/ for prior context.
2. Run `git ls-files | head -50` plus read package.json plus skim 2-3
   representative existing files to understand framework, design system,
   and existing patterns.
3. Invoke Skill('react-best-practices') and Skill('typescript-best-practices')
   so planning is stack-aware.

Then produce `.noxa/<slug>/plan.md` with this exact structure:

  # Plan: <feature>
  ## Scope & Non-goals
  ## ERD (Mermaid `erDiagram`)
  ## User Flow (Mermaid `flowchart`)
  ## Component breakdown (Jazelei's deliverables)
       - per component: name, file path, props sketch, design reference
         anchor (Linear/Stripe/etc), preliminary REUSE|EXTEND|NEW verdict
         (the code-reuse-auditor confirms during execution)
  ## Backend breakdown (Omhar's deliverables)
       - per route/handler/migration: file path, request/response shape,
         data model touch points
  ## File-by-file task list (ordered)
  ## Test scenarios (Franco's input for Phase 4)
       - golden path, validation errors, loading/empty/error states,
         auth/permission cases
  ## Risks & scope-creep watch
```

### Jazelei Mode B addition (small)

Three skill-result lines added to Jazelei's existing Mode B output:

```
  **Code-reuse-auditor verdict:** [REUSE / EXTEND / NEW] — cite path
  ...
  **Dead-code report:** [from dead-code-detector]
  **File-size report:** [from file-size-guard]
```

### Omhar Mode B (new — mirrors Jazelei's pattern)

```
## Outputs

### Mode A — Review (audit existing backend)
[existing P0–P3 critique table]

### Mode B — Build / Improve
When invoked from /noxa-build Phase 2 (or asked to implement), default
to Mode B:

  **Code-reuse-auditor verdict:** [REUSE / EXTEND / NEW] — cite path
  **Skills invoked:** code-reuse-auditor (pre), dead-code-detector (post),
                       file-size-guard (post)
  **Implementation:** [complete files — handlers, migrations, types, tests]
  **API contract:** [request/response shapes for Jazelei to bind to]
  **Dead-code report:** [from dead-code-detector]
  **File-size report:** [from file-size-guard]
```

### Franco Mode B (new)

```
## Mode B — Test Authoring (invoked by /noxa-build Phase 4)

Before generating tests you MUST:
1. Read `.noxa/<slug>/plan.md` (test scenarios + flow diagram).
2. Read `tests/e2e/` if it exists, for project patterns.
3. Invoke Skill('playwright-e2e').

Output: tests/e2e/<slug>.spec.ts  +  .noxa/<slug>/test-report.md
```

### Franco solo command tools

`commands/franco.md` allowed-tools updated to include Playwright + npx:

```yaml
allowed-tools: Agent, Read, Grep, Glob, Bash(git:*), Bash(npm:*),
               Bash(npx:*), Bash(ls:*), Edit, Write, LSP,
               mcp__plugin_playwright_playwright__*
```

---

## `/noxa-build` orchestrator command

### Command frontmatter

```yaml
---
description: Plan → Execute → Review → Test a feature end-to-end with Noxa's Dev Team
allowed-tools: Agent, Read, Edit, Write, Grep, Glob, AskUserQuestion,
               Bash(git:*), Bash(ls:*), Bash(mkdir:*), Bash(npx:*), Bash(npm:*)
argument-hint: <feature description in quotes>
---
```

### Orchestration logic

**STEP 0 — Initialize (main session)**
- `$ARGUMENTS` is the feature description. If missing, ask via `AskUserQuestion`.
- `slug = slugify($ARGUMENTS)` (kebab-case).
- Create `.noxa/<slug>/inputs/` and `.noxa/<slug>/artifacts/`.
- Capture `git status`, `git log -5`, list of currently modified files.
- Write `.noxa/<slug>/inputs/feature.md` with the original request.

**STEP 1 — Plan (Bryl, Opus 4.7)**
Spawn Bryl with `model: "opus"`, loading `@agents/bryl.md` Planning Mode, with the feature description and inputs path. Bryl invokes the two best-practices skills, then writes `.noxa/<slug>/plan.md`. Read it into memory.

**STEP 2 — Checkpoint (the single human gate)**
Display plan.md summary (scope, ERD, flow, task count). `AskUserQuestion` with three options:
- **Approve** → proceed to Step 3.
- **Revise** → ask "what would you like to change?" (free text), re-spawn Bryl with revision notes, re-display, re-ask. After 3 revise cycles, ask whether to cancel.
- **Cancel** → halt. `.noxa/<slug>/` preserved for inspection.

**STEP 3 — Execute (parallel)**
Read plan.md to determine work split:
- `has_frontend_work` if "Component breakdown" has tasks.
- `has_backend_work` if "Backend breakdown" has tasks.

Spawn (in a single message, parallel):
- If frontend: Jazelei with `model: "sonnet"`, Mode B, with plan.md + frontend tasks. MANDATORY skill order: `code-reuse-auditor` (pre, per item), `frontend-design` (pre-JSX), `dead-code-detector` (post), `file-size-guard` (post).
- If backend: Omhar with `model: "sonnet"`, Mode B, symmetric.

Receive both Build reports. Write `.noxa/<slug>/execution-report.md`. Capture `git diff --stat` for downstream phases.

If `file-size-guard` returned a BLOCK the agent couldn't split → halt, surface to user, do not continue.

**STEP 4 — Review (parallel)**
From `git diff --stat`, select reviewers:
- Custodio (always — security pass).
- Franco (always — test plan review, not test execution yet).
- Gemini (only if frontend files changed; `model: "opus"`).

Each reviewer's prompt includes: read plan.md plus execution-report.md plus diff; produce review per persona; also run `dead-code-detector` and `file-size-guard` as audit verification.

Synthesize into `.noxa/<slug>/review.md` (P0–P3, ship/no-ship verdict).

If P0 findings exist → halt at end of Phase 3. Surface `review.md`. Do not run Phase 4. (Auto-fix is out of scope for v1.)

**STEP 5 — Test (Franco, Sonnet)**
Spawn Franco with `model: "sonnet"`, Mode B. MANDATORY: invoke `playwright-e2e`. Generates `tests/e2e/<slug>.spec.ts`, runs `npx playwright test`, writes `.noxa/<slug>/test-report.md`.

**STEP 6 — Final report (main session)**
Read all four artifacts. Display unified summary.

### Final report format

```
# /noxa-build: <slug> — Complete

## Outcome
**Ship verdict:** ✅ READY / ⚠️ FIX REQUIRED / ❌ BLOCKED
**Tests:** PASS (n/n) / FAIL (m/n)

## What was built
- Files changed: <count>  ·  Lines: +<add> / -<del>
- Frontend: <component count>  ·  Backend: <route/handler count>

## Phase artifacts (committed to .noxa/<slug>/)
- plan.md             — Bryl's plan you approved
- execution-report.md — what got built, reuse/dead-code/size results
- review.md           — P0-P3 findings from Custodio + Franco + Gemini
- test-report.md      — Playwright results

## SLC verdict
| Pillar    | Status | Notes                              |
|-----------|--------|------------------------------------|
| Simple    | ✅/⚠️/❌ | Scope match vs plan.md             |
| Lovable   | ✅/⚠️/❌ | Polish per Gemini + frontend-design|
| Complete  | ✅/⚠️/❌ | All states covered + tests passing |

## Action items (if any)
[P0/P1 from review.md + any test failures, with file:line and fix]
```

### Failure modes and halt points

| Failure | Halts where | What user sees |
|---|---|---|
| Bryl can't produce plan.md | End of Phase 1 | Bryl's error + raw context |
| User chooses REVISE 3 times | Step 2 | Asks whether to cancel |
| `file-size-guard` BLOCKs and agent can't split | End of Phase 2 | execution-report.md + blocked file |
| Review finds P0 | End of Phase 3 | review.md, no Phase 4 run |
| Playwright fails | End of Phase 4 | test-report.md with diagnosis |

The pipeline never auto-fixes failures. It produces clear artifacts and lets the user decide. Auto-fix would burn tokens on the wrong thing; manual triage is cheaper.

---

## Coexistence with existing `/noxadevteam`

| | `/noxadevteam` (today) | `/noxa-build` (new) |
|---|---|---|
| Purpose | "I wrote code, review it" | "I want a feature built end-to-end" |
| Phases | Review only | Plan → Execute → Review → Test |
| Writes code? | No | Yes (Phase 2) |
| Writes tests? | No | Yes (Phase 4) |
| Use when | Code already exists or PR review | Starting from a feature description |

**Shared infrastructure:**
- Same 9 agent personas.
- Same SLC philosophy and verdict format.
- Same solo commands (`/jazelei`, `/omhar`, etc.) unchanged.
- New skills (`code-reuse-auditor`, `dead-code-detector`, `file-size-guard`) are available to `/noxadevteam` as optional extra audit passes in its review phase.

**Nothing breaks.** Every existing command keeps its current behavior. Persona files only *gain* sections.

---

## SLC philosophy integration

Each phase enforces an SLC pillar:

| Phase | Pillar | Owner | Mechanism |
|---|---|---|---|
| 1 Plan | **Simple** | Bryl | Scope + non-goals section; revise loop catches creep |
| 2 Execute | **Lovable** | Jazelei | `frontend-design` mandatory; reference anchors required |
| 3 Review | **Complete** | Manny + Franco | All states verified per plan.md scenarios |
| 4 Test | **Complete** | Franco | E2E spec covers plan scenarios — verifies completeness, not just passing |

The final report's Ship verdict line includes the SLC Gate, matching `/noxadevteam`'s format.

---

## Token-cost budget (typical feature)

| Phase | Subagent(s) | Model | Est. tokens per spawn |
|---|---|---|---|
| 1 Plan | Bryl ×1 | Opus 4.7 | ~15k |
| 2 Execute | Jazelei + Omhar | Sonnet ×2 | ~30k each |
| 3 Review | Custodio + Franco + Gemini | Sonnet ×2 + Opus ×1 | ~15k each |
| 4 Test | Franco ×1 | Sonnet | ~15k |
| **Total** | 5–6 spawns | mostly Sonnet | **~140k** |

Opus carries ~30% of the spend (1 spawn). Sonnet carries ~70% (4–5 spawns). This is ~60–65% cheaper than a naive "Opus everywhere" version of the same pipeline.

---

## Files to create or change

### New files (7)

1. `commands/noxa-build.md` — master orchestrator
2. `skills/react-best-practices.md`
3. `skills/typescript-best-practices.md`
4. `skills/code-reuse-auditor.md`
5. `skills/dead-code-detector.md`
6. `skills/file-size-guard.md`
7. `skills/playwright-e2e.md`

### Edited files (7)

1. `commands/agents/bryl.md` — add Planning Mode section
2. `commands/agents/omhar.md` — add Mode B (Build)
3. `commands/agents/jazelei.md` — add 3 skill-result lines to Mode B
4. `commands/agents/franco.md` — add Mode B (Test Authoring)
5. `commands/franco.md` — add `Bash(npx:*)` and Playwright MCP to allowed-tools
6. `README.md` — document `/noxa-build`
7. `.gitignore` — add `.noxa/*/artifacts/` entry (keeps screenshots/logs out of git, .md reports stay tracked)

---

## Risks

1. **Plan quality is the load-bearing piece.** Bryl on Opus with two best-practice skills must produce strong plans, or Sonnet executors will produce weak code. If execution is consistently weak, the fix is upstream (better plan), not downstream (more expensive executor).
2. **`code-reuse-auditor` is heuristic, not perfect.** Grep + judgment will sometimes miss reusable code (false negative → unnecessary new file) or wrongly suggest reuse (false positive → odd extension). The verdict-required-in-Build-output forces a human-readable rationale, so bad calls surface in review.
3. **Skill files will need iteration.** Markdown is easy to tweak; expect 1–2 rounds of refinement after the first 3–4 feature runs.

---

## Out of scope (deferred)

- `/noxa-fix` — auto-apply review fixes.
- `/noxa-build --resume-from <phase>` — phase resume.
- CI hook that runs pipeline-style audits on every PR.
- Mobile (Android) integration — only added if a project uses React Native/Expo.
