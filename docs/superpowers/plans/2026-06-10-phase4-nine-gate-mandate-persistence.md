# Phase 4 — 9-Gate + Completion Mandate + Persistence Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a blocking Wave-1 **9-Gate** (`nine-gate-quality`) and a blocking **Completion Mandate** (`completion-mandate`), restructure the verify-loop so Wave 2 is pure judgment review, and wire **Persistence** (ADR + session.md + Diwa learning) into all three pipelines — completing the roadmap.

**Architecture:** Documentation/spec change to a Claude Code plugin (markdown skills/commands + one JSON manifest). No runtime code, no test framework. The gate after every task is `node scripts/validate.mjs` → `0 errors`. **Build order is load-bearing:** the validator fails any `Skill("X")` whose `skills/X.md` is absent, so the two new skills are created FIRST, then the loop/memory edits, then the commands that reference them, then docs, then the version bump.

**Tech Stack:** Markdown skills/commands, `.claude-plugin/plugin.json`, `scripts/validate.mjs` (Node) as the gate. Branch: `feat/phase4` (already checked out; spec committed at `8bd1aeb`).

**Spec:** `docs/superpowers/specs/2026-06-10-phase4-nine-gate-mandate-persistence-design.md` (APPROVED).

**Validator rules that constrain this plan:**
- `Skill("<name>")` must resolve to `skills/<name>.md`. New skills (`nine-gate-quality`, `completion-mandate`) must exist before commands reference them.
- `/simplify` and `/code-review` are **global** skills with no `skills/*.md` in this repo — reference them as `/simplify` / `/code-review` (slash) or prose, **never** `Skill("simplify")`/`Skill("code-review")`.
- `Skill("code-reuse-auditor")`, `Skill("dead-code-detector")`, `Skill("knowledge-vault")`, `Skill("playwright-e2e")`, `Skill("nine-gate-quality")` all resolve (last one after Task 1).
- Forbidden stale strings anywhere: `sonnet`, `Opus 4.7`, `claude-opus-4-7`.

**Convention reminders:**
- Gate after every change: `node scripts/validate.mjs` → `0 errors`.
- Clean commit subjects, **no `Co-Authored-By` trailers**.
- Stage explicit paths; never `git add -A` (`Handoff.md` is untracked).
- If `Edit` reports "File modified since read" (CRLF normalization), `Read` the file again, then re-`Edit`.

---

## Task 1: Create `skills/nine-gate-quality.md`

The Wave-1 deterministic gate. Must be created before any command references `Skill("nine-gate-quality")`.

**Files:**
- Create: `skills/nine-gate-quality.md`

- [ ] **Step 1.1: Write the skill file**

Create `skills/nine-gate-quality.md` with EXACTLY this content:

```markdown
---
name: nine-gate-quality
description: Wave 1 quality gate for Noxa's Dev Team. After Build, runs the deterministic gates — fmt · lint · tsc · unit · intg · build · e2e — in order; each present gate is hard-blocking, absent tooling degrades gracefully to n/a. On FAIL, dispatches the owning specialist to fix and re-runs, up to 3 rounds. Gates 8 (security) and 9 (review) are delegated to Wave 2. Returns PASS or BLOCKED. Invoked by /noxa-build, /noxa-extend, /noxa-verify before the Wave 2 verify-and-fix loop.
---

# Nine-Gate Quality Check (Wave 1)

The deterministic quality gate between **Wave 1 (Build)** and **Wave 2 (Independent Review)**. It
proves the mechanical build quality is green BEFORE the team spends effort on judgment review.
Cheap, ordered, fail-fast — like CI.

## When to invoke

- `/noxa-build` STEP 3.5, `/noxa-extend` STEP 5.5 — after Build, before the verify-and-fix loop.
- `/noxa-verify` — first, before the loop (the back-half pipeline).
- Tier **T1+** only. T0 (solo copy-tweak) skips the gate.

## Inputs the caller must provide

- `slug` — feature slug; artifacts under `.noxa/<slug>/`.
- `target` — changed files (`git diff --stat HEAD`).
- `cap` — max fix rounds (default 3).

## The nine gates

The roadmap names nine gates. This Wave-1 checkpoint enforces the **seven deterministic** ones;
gates 8 and 9 are judgment review and belong to Wave 2.

| # | Gate | What runs | Owner on FAIL |
|---|------|-----------|---------------|
| 1 | fmt   | formatter check (`prettier --check` / `format` script) | file-path owner |
| 2 | lint  | linter (`lint` script / eslint) | file-path owner |
| 3 | tsc   | `tsc --noEmit` (if TypeScript) | file-path owner |
| 4 | unit  | unit tests (`test` / `test:unit`) | Franco (or code owner if the code is wrong) |
| 5 | intg  | integration tests (`test:integration` / `test:int`) | Franco |
| 6 | build | the build command (`build` script) | file-path owner |
| 7 | e2e   | Playwright E2E specs (`test:e2e` / `e2e`, via `Skill("playwright-e2e")`) | Franco |
| 8 | security | **→ delegated to Wave 2** (Custodio's security lane) | — |
| 9 | review   | **→ delegated to Wave 2** (the review lanes) | — |

`/simplify` runs in the **Completion Mandate**, not here (no double-run).

## Detection (graceful skip)

Read `package.json` scripts + config presence. A gate whose tool/script is absent →
`n/a (not configured)`; it does NOT block. A gate that IS configured is **hard-blocking**.

| Gate | Present when | Command |
|------|--------------|---------|
| fmt   | a `format`/`format:check` script or a prettier config exists | the script, else `npx prettier --check .` |
| lint  | a `lint` script or eslint config exists | the `lint` script |
| tsc   | `tsconfig.json` exists | `npx tsc --noEmit` |
| unit  | a `test` or `test:unit` script exists | that script |
| intg  | a `test:integration` or `test:int` script exists | that script |
| build | a `build` script exists | the `build` script |
| e2e   | a Playwright config + an `e2e`/`test:e2e` script exists | that script |

Record each gate as `PASS | FAIL | n/a (<reason>)`.

## The loop

```
ROUND N (1..cap):
  ① RUN   — run every configured gate in order 1→7; collect ALL failures this round
  ② GATE  — zero failures? → PASS, write gate-report.md, exit
  ③ FIX   — dispatch owners (parallel) to fix the failing gates; re-run
After cap rounds still failing → BLOCKED
```

### ① RUN

Run gates 1–7 in order. Each failing **present** gate → a finding:
`{ gate, severity: "P0", location (file:line from the tool output), evidence (command + output), owner }`.
Owner inference: frontend file → `jazelei`; backend/server/data file → `omhar`; infra/CI/Docker → `gab`;
a failing unit/intg/e2e test where the **test** is wrong → `franco`, where the **code** is wrong → the
code owner. Collect ALL failures before fixing (don't stop at the first) so one fix-pass handles them.

### ③ FIX — reuse the verify-and-fix-loop fix machinery

Group failures by owner and dispatch **one fix-pass per owner, in a single message** (parallel; they
touch different files). Read the owner's persona **Fix Mode** (`commands/agents/{jazelei,omhar,gab,franco}.md`).
Model: **opus**. Each fix-pass applies minimal targeted fixes only, then returns a per-finding outcome.
Increment round; re-run from ①. A fix that breaks another gate surfaces next round.

## Termination

- **PASS** — all configured gates green (skipped gates flagged n/a). Write `gate-report.md`, return `PASS`.
- **BLOCKED** — `cap` rounds done and a gate still fails (or the build fundamentally won't run). Write
  `gate-report.md` with each failing gate, its output, and the per-round history. Return `BLOCKED`.

## `gate-report.md` template

```markdown
# 9-Gate Report — <slug>
**Verdict:** PASS ✓ | BLOCKED ✗   ·   **Rounds used:** <n>/<cap>

| # | Gate | Result | Notes |
|---|------|--------|-------|
| 1 | fmt   | PASS / FAIL / n/a | <reason if n/a> |
| 2 | lint  | PASS / FAIL / n/a | |
| 3 | tsc   | PASS / FAIL / n/a | |
| 4 | unit  | PASS / FAIL / n/a | |
| 5 | intg  | PASS / FAIL / n/a | |
| 6 | build | PASS / FAIL / n/a | |
| 7 | e2e   | PASS / FAIL / n/a | |
| 8 | security | → Wave 2 | Custodio (verify-and-fix-loop) |
| 9 | review   | → Wave 2 | review lanes (verify-and-fix-loop) |

## Fixed this run
- [gate] <location> — <what failed> → <fix applied> (round <r>)

## Still failing (BLOCKED only)
- [gate] <location> — <output> — attempts: round 1 <…>, round 2 <…>, round 3 <…>
```

## Reminders

- Edits the working tree; never commits — the calling command owns commits.
- Hard cap at `cap` rounds (default 3). Never loop unbounded.
- Gates 8–9 are Wave 2's job — do not run a security or review pass here.
- A skipped gate is flagged, never silently dropped.
- Only Jazelei / Omhar / Gab / Franco fix; the gate itself detects + routes.
```

- [ ] **Step 1.2: Validate**

Run: `node scripts/validate.mjs`
Expected: `0 errors`, file count `43` (was 42).

- [ ] **Step 1.3: Commit**

```bash
git add skills/nine-gate-quality.md
git commit -m "feat(nine-gate): add Wave 1 deterministic quality gate skill"
```

---

## Task 2: Create `skills/completion-mandate.md`

The blocking finish. References `Skill("nine-gate-quality")` (exists after Task 1), `Skill("code-reuse-auditor")`, `Skill("dead-code-detector")`, `Skill("knowledge-vault")` (all exist), and `/simplify` + `/code-review` in slash form (safe).

**Files:**
- Create: `skills/completion-mandate.md`

- [ ] **Step 2.1: Write the skill file**

Create `skills/completion-mandate.md` with EXACTLY this content:

```markdown
---
name: completion-mandate
description: The blocking finish for Noxa's Dev Team. After Wave 2 returns GREEN, runs five steps — /simplify, /code-review, code-reuse-auditor, dead-code-detector, then re-runs the 9-Gate to prove nothing broke, and finally Diwa logs the run's key learning. Auto-applies mechanical cleanups; surfaces ambiguous review items. The team is not done until this completes. Invoked by /noxa-build, /noxa-extend, /noxa-verify after a GREEN Wave 2.
---

# Completion Mandate (blocking finish)

The team is **not done until the mandate finishes.** After Wave 2 is GREEN, this step cleans the
work, proves the cleanup didn't break anything, and records what was learned — then the run may ship.

## When to invoke

- `/noxa-build` STEP 4.5, `/noxa-extend` STEP 6.5, `/noxa-verify` — **only when the Wave 2 verdict is
  GREEN.** Skip entirely on VETOED / KILLED / ESCALATE / BLOCKED (there's nothing to finish cleanly).
- Tier **T1+** only. T0 skips the mandate.

## Inputs the caller must provide

- `slug`, `target` (the run's changed files), `cap` (gate re-run cap, default 3).

## The five steps (in order)

Apply mechanical cleanups, prove they're safe, then record the learning.

1. **`/simplify`** — run the `/simplify` skill over the run's changed files. It applies
   reuse / simplification / efficiency / altitude cleanups (quality only; it does not hunt bugs).
2. **`/code-review`** — run the `/code-review` skill over the changed files for correctness.
   **Apply** clear, unambiguous fixes. **Surface** (do not silently apply) anything ambiguous or
   behavior-changing — list it in `mandate-report.md` under "Needs your call."
3. **`Skill("code-reuse-auditor")`** — flag any new code that duplicates an existing artifact;
   consolidate the obvious duplications, list the rest.
4. **`Skill("dead-code-detector")`** — remove unused exports / imports / params / dead blocks the
   run introduced.
5. **Re-run the gate** — invoke `Skill("nine-gate-quality")` (`slug`, `target`, `cap`) to prove the
   cleanups (steps 1–4) didn't break anything. If a cleanup broke a gate: prefer to **fix** it (the
   gate's own fix loop handles owner dispatch); if a specific cleanup can't be made safe within the
   gate's cap, **revert that one cleanup** and note it — never ship a broken simplify. Exit clean.
6. **Diwa vault-learning** — invoke `Skill("knowledge-vault")` with `mode=log` to record the run's
   **key learning** (one durable note in `Learnings/Dev/`). **Graceful no-op** if no Obsidian vault is
   configured — the mandate still completes.

## Termination

- **COMPLETE** — cleanups applied (or safely reverted), the re-run gate is PASS, learning logged (or
  no-op). Write `mandate-report.md`, return `COMPLETE`. The run may proceed to Persistence + ship.
- **BLOCKED** — a cleanup could not be made safe and could not be reverted without losing required
  work (rare). Write `mandate-report.md` with the blocker, return `BLOCKED`.

## `mandate-report.md` template

```markdown
# Completion Mandate — <slug>
**Verdict:** COMPLETE ✓ | BLOCKED ✗

## Cleanups applied
- /simplify: <files touched — what was simplified>
- /code-review: <clear fixes applied>
- code-reuse-auditor: <duplications consolidated>
- dead-code-detector: <unused code removed>

## Re-gate result
- 9-Gate after cleanup: PASS  (or: reverted <cleanup> because it broke <gate>)

## Needs your call (surfaced, not applied)
- <ambiguous / behavior-changing code-review finding> — <file:line> — <why it needs a human>
- (or: "None.")

## Learning logged
- Diwa → Learnings/Dev/: "<the run's key learning>"  (or: "No vault configured — skipped.")
```

## Reminders

- Runs **only on a GREEN Wave 2**. It is the last quality step before ship.
- Edits the working tree; never commits — the calling command owns commits.
- Never ship a cleanup that breaks a gate — fix or revert.
- Auto-apply mechanical cleanups; surface judgment calls. Don't silently rewrite behavior.
```

- [ ] **Step 2.2: Validate**

Run: `node scripts/validate.mjs`
Expected: `0 errors`, file count `44`.

- [ ] **Step 2.3: Commit**

```bash
git add skills/completion-mandate.md
git commit -m "feat(completion-mandate): add blocking finish skill (clean + re-gate + learn)"
```

---

## Task 3: Restructure `verify-and-fix-loop.md` (Wave 2 = pure judgment)

Remove the deterministic static lane (the 9-Gate owns it now); add the precondition; fix the GREEN gate and the lanes-run template.

**Files:**
- Modify: `skills/verify-and-fix-loop.md`

- [ ] **Step 3.1: Read the file first** (it was edited in Phase 3C; avoid the CRLF "modified since read" error)

Run the Read tool on `skills/verify-and-fix-loop.md` before editing.

- [ ] **Step 3.2: Drop "static" from the frontmatter description**

Replace:
```
description: Closed-loop QA gate for Noxa's Dev Team. Detects bugs (static + runtime + visual + functional + security), triages them into a shared findings.json, dispatches the owning specialist to FIX them, then re-verifies — looping up to 3 rounds until the feature is GREEN or escalating with a precise report. Invoked by /noxa-build (Verify & Fix step) and /noxa-verify. This is the engine that makes the team "filter out bugs before the user sees them."
```
With:
```
description: Closed-loop QA gate for Noxa's Dev Team (Wave 2 — judgment review). Detects bugs (runtime + visual + functional + security), triages them into a shared findings.json, dispatches the owning specialist to FIX them, then re-verifies — looping up to 3 rounds until the feature is GREEN or escalating with a precise report. Runs after the 9-Gate (nine-gate-quality) has passed the deterministic gates. Invoked by /noxa-build, /noxa-extend, /noxa-verify. This is the engine that makes the team "filter out bugs before the user sees them."
```

- [ ] **Step 3.3: Add the Wave-2 precondition to "When to invoke"**

Replace:
```
## When to invoke

- `/noxa-build` — Verify & Fix step (after Execute), against the just-built feature.
- `/noxa-verify` — against any existing feature, branch, or file set.
- Any time you need the team to *guarantee* a feature works before handing it to the user.
```
With:
```
## When to invoke

- `/noxa-build` STEP 4 / `/noxa-extend` STEP 6 — **Wave 2**, after the 9-Gate returned `PASS`.
- `/noxa-verify` — after the 9-Gate, against any existing feature, branch, or file set.
- Any time you need the team to *guarantee* a feature works before handing it to the user.

**Precondition:** this loop is **Wave 2 — judgment review.** It runs only after
`Skill("nine-gate-quality")` returned `PASS`, so deterministic build quality
(fmt/lint/tsc/unit/intg/build/e2e) is already green. The loop does not re-run those checks.
```

- [ ] **Step 3.4: Replace the Static lane with the upstream-gate note**

Replace:
```
**Static lane** (always; cheap; run in the orchestrator, no subagent):
- `tsc --noEmit` (if TS), lint, and the build command.
- `Skill("dead-code-detector")` and `Skill("file-size-guard")`.
- Each error → a finding (`category: static`, owner inferred from the file path).
```
With:
```
**Static/build quality is the 9-Gate's job (upstream).** The deterministic checks — fmt · lint ·
tsc · unit · intg · build · e2e — run in `Skill("nine-gate-quality")` BEFORE this loop, which is
entered only after the gate returns `PASS`. This loop runs the **judgment** lanes below.
(`dead-code-detector` + `file-size-guard` run at build post-write and again in the Completion Mandate.)
```

- [ ] **Step 3.5: Turn the GREEN "static lane passes" condition into a precondition note**

Replace:
```
- Zero `P0` and zero `P1` findings remain `open`/`reopened`.
- Static lane passes (typecheck + lint + build).
- Runtime lane passes (no console errors, no failed requests, flows complete) — OR
```
With:
```
- Zero `P0` and zero `P1` findings remain `open`/`reopened`.
- **Static/build quality already green** — guaranteed upstream by the 9-Gate (`nine-gate-quality`
  returned `PASS` before this loop ran); the loop does not re-run fmt/lint/tsc/build.
- Runtime lane passes (no console errors, no failed requests, flows complete) — OR
```

- [ ] **Step 3.6: Fix the "Lanes run this round" template line**

Replace:
```
static · runtime · gemini-visual · franco-qa · custodio-security  (mark which ran)
```
With:
```
runtime · gemini-visual · franco-qa · custodio-security  (mark which ran; static/build = 9-Gate, upstream)
```

- [ ] **Step 3.7: Validate**

Run: `node scripts/validate.mjs`
Expected: `0 errors`.

- [ ] **Step 3.8: Commit**

```bash
git add skills/verify-and-fix-loop.md
git commit -m "refactor(verify-loop): drop static lane (now the 9-Gate); Wave 2 is pure judgment review"
```

---

## Task 4: ADR-format the decisions log in `noxa-memory.md`

**Files:**
- Modify: `skills/noxa-memory.md`

- [ ] **Step 4.1: Replace the decisions.md append format with ADR format**

Replace:
```
5. Append one entry to `.noxa/memory/decisions.md`:
   ```
   ## <YYYY-MM-DD> — <slug>
   - Decision: <the key architectural/scope decision made this run>
   - Why: <one line>
   - Affected: <files/areas>
   ```
   Keep entries short. This log is how the team remembers *why* the code looks the way it does.
```
With:
```
5. Append one **ADR-formatted** entry to `.noxa/memory/decisions.md`:
   ```
   ## ADR-<NNN> — <title>   (<YYYY-MM-DD>, <slug>)
   - **Context:** <what forced a decision this run>
   - **Decision:** <the architectural/scope decision made>
   - **Consequences:** <trade-off / what it affects>
   ```
   `<NNN>` is the next sequential number (zero-padded, e.g. `001`). Keep entries short. This is the
   in-repo **source of truth** for architectural decisions (Phase 4 persistence); Diwa logs the run's
   *learning* to the Obsidian vault separately (the vault is the learnings home; the repo is the
   decisions home).
```

- [ ] **Step 4.2: Validate**

Run: `node scripts/validate.mjs`
Expected: `0 errors`.

- [ ] **Step 4.3: Commit**

```bash
git add skills/noxa-memory.md
git commit -m "feat(noxa-memory): write decisions.md entries in ADR format (Context/Decision/Consequences)"
```

---

## Task 5: Wire `/noxa-build` — STEP 3.5 gate, STEP 4.5 mandate, persistence

**Files:**
- Modify: `commands/noxa-build.md`

- [ ] **Step 5.1: Add STEP 3.5 + STEP 4.5 to the Orchestration vocabulary map**

Replace:
```
- STEP 3 → **PHASE 2 / Wave 1** Build — exclusive owners, enforced (Jazelei + Omhar)
- STEP 4 → **PHASE 3** Verify & Fix loop (`verify-and-fix-loop` skill: detect → fix → re-verify, max 3 rounds)
- STEP 5 Final Report — post-phase
```
With:
```
- STEP 3 → **PHASE 2 / Wave 1** Build — exclusive owners, enforced (Jazelei + Omhar)
- STEP 3.5 → **Wave 1: 9-Gate** (`nine-gate-quality`: fmt·lint·tsc·unit·intg·build·e2e; T1+; PASS/BLOCKED)
- STEP 4 → **PHASE 3 / Wave 2** Verify & Fix loop (`verify-and-fix-loop` skill: detect → fix → re-verify, max 3 rounds)
- STEP 4.5 → **Completion Mandate** (`completion-mandate`: simplify·code-review·reuse·dead-code·re-gate·Diwa-learning; BLOCKING; T1+; GREEN only)
- STEP 5 Final Report (+ Persistence: memory/ADR + session.md) — post-phase
```

- [ ] **Step 5.2: Insert STEP 3.5 between STEP 3 and STEP 4**

Replace:
```
**Halt condition:** if any agent returned a `file-size-guard` BLOCK that wasn't resolved -> display the report and halt before Phase 3.

---

## STEP 4 — Wave 2: Verify & Fix loop (PHASE 3)
```
With:
```
**Halt condition:** if any agent returned a `file-size-guard` BLOCK that wasn't resolved -> display the report and halt before Phase 3.

---

## STEP 3.5 — Wave 1: 9-Gate quality check (T1+)

Before independent review, prove the deterministic build quality is green. **Skip on T0.**

~~~
Skill("nine-gate-quality")
~~~

Pass it:
- `slug`   = `<slug>`
- `target` = files from `git diff --stat HEAD` (this run's Execute output)
- `cap`    = 3

It runs gates **1–7** in order — fmt · lint · tsc · unit · intg · build · e2e — each present gate
hard-blocking, absent tooling flagged `n/a`. On FAIL it dispatches the owning specialist
(Jazelei/Omhar/Gab/Franco) to fix and re-runs, up to 3 rounds. Gates **8 (security) + 9 (review)**
are delegated to Wave 2 (next step). It writes `.noxa/<slug>/gate-report.md` and returns
`PASS` | `BLOCKED`.

- **PASS** → continue to STEP 4 (Wave 2).
- **BLOCKED** → halt before Wave 2; surface `gate-report.md` (the failing gate + what was tried).

---

## STEP 4 — Wave 2: Verify & Fix loop (PHASE 3)
```

- [ ] **Step 5.3: Insert STEP 4.5 between STEP 4 and STEP 5**

Replace:
```
**No mid-loop halt.** Unlike the old pipeline, P0 findings do not halt — they get fixed.
Exit points are GREEN (deliver), ESCALATE (3 rounds exhausted), or BLOCKED (app fundamentally
won't build) — plus two **Wave 2 governance** exits: **VETOED** (Custodio flagged a serious
ship-blocking security issue → the loop paused for your explicit sign-off) and **KILLED**
(the approach is unsafe by design → the loop halted for a re-plan, no fix attempted).

---

## STEP 5 — Final report
```
With:
```
**No mid-loop halt.** Unlike the old pipeline, P0 findings do not halt — they get fixed.
Exit points are GREEN (deliver), ESCALATE (3 rounds exhausted), or BLOCKED (app fundamentally
won't build) — plus two **Wave 2 governance** exits: **VETOED** (Custodio flagged a serious
ship-blocking security issue → the loop paused for your explicit sign-off) and **KILLED**
(the approach is unsafe by design → the loop halted for a re-plan, no fix attempted).

---

## STEP 4.5 — Completion Mandate (BLOCKING, T1+)

The team is **not done until the mandate finishes.** Run it **only if the Wave 2 verdict was GREEN**
(skip on VETOED / KILLED / ESCALATE / BLOCKED — there's nothing to finish cleanly). **Skip on T0.**

~~~
Skill("completion-mandate")
~~~

Pass it `slug`, `target` (this run's changed files), `cap` = 3. It runs five steps — `/simplify` →
`/code-review` → `code-reuse-auditor` → `dead-code-detector` → **re-run the 9-Gate** to prove the
cleanups didn't break anything → **Diwa logs the run's key learning**. Mechanical cleanups are applied;
ambiguous/behavior-changing review items are surfaced. It writes `.noxa/<slug>/mandate-report.md` and
returns `COMPLETE` | `BLOCKED`.

- **COMPLETE** → continue to Persistence + Final Report.
- **BLOCKED** → a cleanup couldn't be made safe; surface `mandate-report.md` and halt.

---

## STEP 5 — Final report
```

- [ ] **Step 5.4: Replace the "On GREEN, refresh project memory" block with full Persistence**

Replace:
```
**On GREEN, refresh project memory.** Invoke `Skill("noxa-memory")` with `mode=refresh`
so the new components, flows, env vars, and the key decision from this run are folded into
`.noxa/memory/codebase-map.md` and appended to `.noxa/memory/decisions.md`. The next build
starts from this updated map instead of re-learning the repo. (Skip on BLOCKED — nothing
durable was produced.)
```
With:
```
**On GREEN + COMPLETE, persist the run** (Bryl + Diwa):
1. **Memory + ADR.** Invoke `Skill("noxa-memory")` with `mode=refresh` — folds new components,
   flows, and env vars into `.noxa/memory/codebase-map.md` and appends an **ADR-formatted** entry to
   `.noxa/memory/decisions.md` (the in-repo source of truth for architectural decisions).
2. **Session log.** Write `.noxa/<slug>/session.md`: tier, 9-Gate result, Wave 2 verdict, mandate
   result, what was built, key decisions, and the fix history (a per-run record).
3. **Learning.** Diwa already logged the run's key learning to the Obsidian vault as Completion
   Mandate step 6 — the vault is the learnings home; the repo is the decisions home.

(Skip persistence on BLOCKED / VETOED / KILLED — nothing durable shipped. The next build starts from
the updated map instead of re-learning the repo.)
```

- [ ] **Step 5.5: Add gate + mandate rows to the Failure-handling table**

Replace:
```
| file-size-guard BLOCK unresolved | Halt at Phase 2 | execution-report + blocked file path |
| Verify loop finds P0/P1 bugs | **Auto-fixed and re-verified** (up to 3 rounds) | GREEN report; no manual action needed |
```
With:
```
| file-size-guard BLOCK unresolved | Halt at Phase 2 | execution-report + blocked file path |
| 9-Gate fails after 3 rounds (Wave 1) | **BLOCKED** before Wave 2 | gate-report.md: failing gate + what was tried |
| Verify loop finds P0/P1 bugs | **Auto-fixed and re-verified** (up to 3 rounds) | GREEN report; no manual action needed |
```

Then replace:
```
| App can't be built/run | BLOCKED (or runtime lane skipped) | verify-report.md: blocker / "runtime not verified" |
```
With:
```
| App can't be built/run | BLOCKED (or runtime lane skipped) | verify-report.md: blocker / "runtime not verified" |
| Completion Mandate can't finish cleanly | **BLOCKED** at the mandate | mandate-report.md: the cleanup that couldn't be made safe |
```

- [ ] **Step 5.6: Validate**

Run: `node scripts/validate.mjs`
Expected: `0 errors`.

- [ ] **Step 5.7: Verify the new steps are present**

Run (Grep tool, file `commands/noxa-build.md`): pattern `STEP 3.5|STEP 4.5|nine-gate-quality|completion-mandate|session.md`
Expected: matches for all five.

- [ ] **Step 5.8: Commit**

```bash
git add commands/noxa-build.md
git commit -m "feat(noxa-build): wire 9-Gate (STEP 3.5), Completion Mandate (STEP 4.5), persistence"
```

---

## Task 6: Wire `/noxa-extend` — STEP 5.5 gate, STEP 6.5 mandate, persistence

**Files:**
- Modify: `commands/noxa-extend.md`

- [ ] **Step 6.1: Add STEP 5.5 + STEP 6.5 to the Orchestration vocabulary map**

Replace:
```
- STEP 5 → **PHASE 2** Execute (Jazelei + Omhar, strict reuse)
- STEP 6 → **PHASE 3** Verify & Fix loop (with regression sweep)
- STEP 7 Final Report — post-phase
```
With:
```
- STEP 5 → **PHASE 2 / Wave 1** Execute (Jazelei + Omhar, strict reuse)
- STEP 5.5 → **Wave 1: 9-Gate** (`nine-gate-quality`: fmt·lint·tsc·unit·intg·build·e2e; T1+; PASS/BLOCKED)
- STEP 6 → **PHASE 3 / Wave 2** Verify & Fix loop (with regression sweep)
- STEP 6.5 → **Completion Mandate** (`completion-mandate`: simplify·code-review·reuse·dead-code·re-gate·Diwa-learning; BLOCKING; T1+; GREEN only)
- STEP 7 Final Report (+ Persistence: memory/ADR + session.md) — post-phase
```

Note: confirm the exact current text of these three lines first (Grep `STEP 5 →` in `commands/noxa-extend.md`); if the arrows/wording differ, adjust the `old_string` to match before editing.

- [ ] **Step 6.2: Insert STEP 5.5 before STEP 6**

Replace:
```
**Halt conditions:**
- Any agent returned a Protected-file-modified error → halt; display the protected file path.
- `BYPASSED > 0` in the reuse audit summary → halt; display the bypass evidence (which file, which existing thing should have been reused).
- Any `file-size-guard` BLOCK unresolved → halt; display the offending file.

---

## STEP 6 — Wave 2: Verify & Fix loop (Phase 3, with regression sweep)
```
With:
```
**Halt conditions:**
- Any agent returned a Protected-file-modified error → halt; display the protected file path.
- `BYPASSED > 0` in the reuse audit summary → halt; display the bypass evidence (which file, which existing thing should have been reused).
- Any `file-size-guard` BLOCK unresolved → halt; display the offending file.

---

## STEP 5.5 — Wave 1: 9-Gate quality check (T1+)

Before independent review, prove the deterministic build quality is green. **Skip on T0.**

~~~
Skill("nine-gate-quality")
~~~

Pass it:
- `slug`   = `<slug>`
- `target` = files from `git diff --stat HEAD` (this run's Execute output)
- `cap`    = 3

It runs gates **1–7** in order — fmt · lint · tsc · unit · intg · build · e2e — each present gate
hard-blocking, absent tooling flagged `n/a`. On FAIL it dispatches the owning specialist
(Jazelei/Omhar/Gab/Franco) to fix and re-runs, up to 3 rounds. Gates **8 (security) + 9 (review)**
are delegated to Wave 2 (next step). It writes `.noxa/<slug>/gate-report.md` and returns
`PASS` | `BLOCKED`.

- **PASS** → continue to STEP 6 (Wave 2).
- **BLOCKED** → halt before Wave 2; surface `gate-report.md` (the failing gate + what was tried).

---

## STEP 6 — Wave 2: Verify & Fix loop (Phase 3, with regression sweep)
```

- [ ] **Step 6.3: Insert STEP 6.5 before STEP 7**

Replace:
```
**No mid-loop halt:** P0/P1 findings (including regressions) are auto-fixed across rounds.
Exit points are GREEN (deliver), ESCALATE (3 rounds exhausted), or BLOCKED (app won't build) —
plus two **Wave 2 governance** exits: **VETOED** (Custodio flagged a serious ship-blocking
security issue → the loop paused for your sign-off) and **KILLED** (the approach is unsafe by
design → the loop halted for a re-plan, no fix attempted).

---

## STEP 7 — Final Report
```
With:
```
**No mid-loop halt:** P0/P1 findings (including regressions) are auto-fixed across rounds.
Exit points are GREEN (deliver), ESCALATE (3 rounds exhausted), or BLOCKED (app won't build) —
plus two **Wave 2 governance** exits: **VETOED** (Custodio flagged a serious ship-blocking
security issue → the loop paused for your sign-off) and **KILLED** (the approach is unsafe by
design → the loop halted for a re-plan, no fix attempted).

---

## STEP 6.5 — Completion Mandate (BLOCKING, T1+)

The team is **not done until the mandate finishes.** Run it **only if the Wave 2 verdict was GREEN**
(skip on VETOED / KILLED / ESCALATE / BLOCKED). **Skip on T0.**

~~~
Skill("completion-mandate")
~~~

Pass it `slug`, `target` (this run's changed files), `cap` = 3. It runs five steps — `/simplify` →
`/code-review` → `code-reuse-auditor` → `dead-code-detector` → **re-run the 9-Gate** to prove the
cleanups didn't break anything → **Diwa logs the run's key learning**. Mechanical cleanups are applied;
ambiguous/behavior-changing review items are surfaced. It writes `.noxa/<slug>/mandate-report.md` and
returns `COMPLETE` | `BLOCKED`.

- **COMPLETE** → continue to Persistence + Final Report.
- **BLOCKED** → a cleanup couldn't be made safe; surface `mandate-report.md` and halt.

---

## STEP 7 — Final Report
```

- [ ] **Step 6.4: Replace the "On GREEN, refresh project memory" block with full Persistence**

Replace:
```
**On GREEN, refresh project memory.** Invoke `Skill("noxa-memory")` with `mode=refresh`,
passing this run's `.noxa/<slug>/codebase-map.md` as the source of any corrections. New
reusable components, new critical flows, and the run's key decision are folded into
`.noxa/memory/codebase-map.md` (and `decisions.md`). Because `/noxa-extend` already verified
and extended the durable map in Phase 0, this keeps it accurate for the next run. (Skip on
BLOCKED.)
```
With:
```
**On GREEN + COMPLETE, persist the run** (Bryl + Diwa):
1. **Memory + ADR.** Invoke `Skill("noxa-memory")` with `mode=refresh`, passing this run's
   `.noxa/<slug>/codebase-map.md` as the source of any corrections. New reusable components, new
   critical flows, and the run's decision fold into `.noxa/memory/codebase-map.md` and append an
   **ADR-formatted** entry to `.noxa/memory/decisions.md` (the in-repo source of truth).
2. **Session log.** Write `.noxa/<slug>/session.md`: tier, 9-Gate result, Wave 2 verdict, mandate
   result, what was reused vs built, key decisions, and the fix history.
3. **Learning.** Diwa already logged the run's key learning to the Obsidian vault as Completion
   Mandate step 6 — the vault is the learnings home; the repo is the decisions home.

(Skip persistence on BLOCKED / VETOED / KILLED. Because `/noxa-extend` already verified and extended
the durable map in Phase 0, this keeps it accurate for the next run.)
```

- [ ] **Step 6.5: Add gate + mandate rows to the Failure-handling table**

Replace:
```
| Verify loop finds P0/P1 bugs (incl. regressions) | Auto-fixed and re-verified (up to 3 rounds) | GREEN report; no manual action needed |
```
With:
```
| 9-Gate fails after 3 rounds (Wave 1) | **BLOCKED** before Wave 2 | gate-report.md: failing gate + what was tried |
| Verify loop finds P0/P1 bugs (incl. regressions) | Auto-fixed and re-verified (up to 3 rounds) | GREEN report; no manual action needed |
```

Then replace:
```
| App can't be built/run | BLOCKED (or runtime/regression lanes skipped) | verify-report.md: blocker / "runtime not verified" |
```
With:
```
| App can't be built/run | BLOCKED (or runtime/regression lanes skipped) | verify-report.md: blocker / "runtime not verified" |
| Completion Mandate can't finish cleanly | **BLOCKED** at the mandate | mandate-report.md: the cleanup that couldn't be made safe |
```

- [ ] **Step 6.6: Validate**

Run: `node scripts/validate.mjs`
Expected: `0 errors`.

- [ ] **Step 6.7: Verify**

Run (Grep tool, file `commands/noxa-extend.md`): pattern `STEP 5.5|STEP 6.5|nine-gate-quality|completion-mandate|session.md`
Expected: matches for all five.

- [ ] **Step 6.8: Commit**

```bash
git add commands/noxa-extend.md
git commit -m "feat(noxa-extend): wire 9-Gate (STEP 5.5), Completion Mandate (STEP 6.5), persistence"
```

---

## Task 7: Wire `/noxa-verify` — gate + mandate + persistence (and close the 3C verdict gap)

`/noxa-verify` is the roadmap's "back half." It also still advertises `GREEN | ESCALATE | BLOCKED` (missing VETOED/KILLED from Phase 3C) — fix that here since the loop it calls can return them.

**Files:**
- Modify: `commands/noxa-verify.md`

- [ ] **Step 7.1: Update the loaded-engine description + add a STEP 1.5 gate before STEP 2**

Replace:
```
## STEP 2 — Verify & Fix loop

Invoke `Skill("verify-and-fix-loop")` with:
```
With:
```
## STEP 1.5 — 9-Gate quality check

Before the judgment loop, prove the deterministic build quality is green.

~~~
Skill("nine-gate-quality")
~~~

Pass it `slug`, `target` (the resolved files/diff from STEP 0), `cap` = 3. It runs gates 1–7
(fmt · lint · tsc · unit · intg · build · e2e) — present gates hard-block, absent tooling is flagged
`n/a`; gates 8–9 (security, review) are Wave 2's job. On FAIL it dispatches the owner to fix and
re-runs (cap 3). It writes `.noxa/<slug>/gate-report.md` and returns `PASS` | `BLOCKED`.

- **PASS** → continue to STEP 2 (Wave 2 loop).
- **BLOCKED** → halt; surface `gate-report.md`.

---

## STEP 2 — Wave 2: Verify & Fix loop

Invoke `Skill("verify-and-fix-loop")` with:
```

- [ ] **Step 7.2: Update the loop's returned-verdict line (close the 3C gap) + add the mandate as STEP 2.5**

Replace:
```
Let the skill run its full loop (detect → triage → fix → re-verify). It writes
`.noxa/<slug>/artifacts/findings.json`, screenshots under `.noxa/<slug>/artifacts/screens/`,
and `.noxa/<slug>/verify-report.md`, and returns a verdict (`GREEN | ESCALATE | BLOCKED`).

---

## STEP 3 — Final report
```
With:
```
Let the skill run its full loop (detect → triage → fix → re-verify). It writes
`.noxa/<slug>/artifacts/findings.json`, screenshots under `.noxa/<slug>/artifacts/screens/`,
and `.noxa/<slug>/verify-report.md`, and returns a verdict
(`GREEN | VETOED | KILLED | ESCALATE | BLOCKED`). On **VETOED** the loop paused for your sign-off;
on **KILLED** the approach was rejected as unsafe by design.

---

## STEP 2.5 — Completion Mandate (on GREEN)

Run **only if the Wave 2 verdict was GREEN** (skip on VETOED / KILLED / ESCALATE / BLOCKED).

~~~
Skill("completion-mandate")
~~~

Pass it `slug`, `target`, `cap` = 3. It runs `/simplify` → `/code-review` → `code-reuse-auditor` →
`dead-code-detector` → re-run the 9-Gate → Diwa logs the run's key learning, and writes
`.noxa/<slug>/mandate-report.md` (`COMPLETE` | `BLOCKED`). On `BLOCKED`, surface the report and halt.

---

## STEP 3 — Final report
```

- [ ] **Step 7.3: Update the report verdict + suggested-next-step to include VETOED/KILLED + persistence**

Replace:
```
# /noxa-verify: <slug> — <GREEN ✓ | ESCALATE ⚠ | BLOCKED ✗>

## Outcome
**Verdict:** GREEN | ESCALATE | BLOCKED   ·   **Rounds:** <n>/3
**Runtime verified:** yes | no (<reason>)
```
With:
```
# /noxa-verify: <slug> — <GREEN ✓ | VETOED ⛔ | KILLED ☠ | ESCALATE ⚠ | BLOCKED ✗>

## Outcome
**Verdict:** GREEN | VETOED | KILLED | ESCALATE | BLOCKED   ·   **Rounds:** <n>/3
**9-Gate:** PASS | BLOCKED   ·   **Mandate:** COMPLETE | n/a   ·   **Runtime verified:** yes | no (<reason>)
```

Then replace:
```
## Suggested next step
- GREEN:    review the diff, then commit
- ESCALATE: address the remaining items (or re-run /noxa-verify after manual changes)
- BLOCKED:  see verify-report.md — the app couldn't be built/run
~~~
```
With:
```
## Suggested next step
- GREEN:    review the diff, then commit
- VETOED:   resolve the security veto (fix / override with rationale / cancel), then re-run /noxa-verify
- KILLED:   approach rejected as unsafe — revise the approach (see verify-report.md), then re-run
- ESCALATE: address the remaining items (or re-run /noxa-verify after manual changes)
- BLOCKED:  see gate-report.md / verify-report.md — a gate failed or the app couldn't be built/run
~~~

**On GREEN + COMPLETE, persist the run** (optional for verify): append an ADR-formatted entry via
`Skill("noxa-memory")` `mode=refresh` and write `.noxa/<slug>/session.md`. Diwa logged the key
learning in the mandate. Skip on any non-GREEN verdict.
```

- [ ] **Step 7.4: Validate**

Run: `node scripts/validate.mjs`
Expected: `0 errors`.

- [ ] **Step 7.5: Verify**

Run (Grep tool, file `commands/noxa-verify.md`): pattern `STEP 1.5|STEP 2.5|nine-gate-quality|completion-mandate|VETOED|KILLED`
Expected: matches for all.

- [ ] **Step 7.6: Commit**

```bash
git add commands/noxa-verify.md
git commit -m "feat(noxa-verify): add 9-Gate + Completion Mandate + persistence; surface VETOED/KILLED"
```

---

## Task 8: Personas — Bryl gate/mandate/persistence mode; Diwa mandate note

**Files:**
- Modify: `commands/agents/bryl.md`
- Modify: `commands/agents/diwa.md`

- [ ] **Step 8.1: Add a Bryl mode for gate routing + mandate + persistence**

In `commands/agents/bryl.md`, replace the Codebase-Mapping-Mode opening anchor:
```
## Codebase Mapping Mode (invoked by /noxa-extend Phase 0)
```
With (insert a new section BEFORE it):
```
## Quality-gate, Mandate & Persistence Mode (invoked by /noxa-build STEP 3.5/4.5, /noxa-extend STEP 5.5/6.5, /noxa-verify)

After Wave 1 build, you own the back half of the pipeline:
1. **9-Gate routing** — `Skill("nine-gate-quality")` runs the deterministic gates (fmt · lint · tsc ·
   unit · intg · build · e2e). On FAIL you dispatch the owning specialist (Jazelei/Omhar/Gab/Franco)
   to fix, then re-run — bounded at 3 rounds. `BLOCKED` halts before Wave 2.
2. **Completion Mandate** — on a GREEN Wave 2 you run `Skill("completion-mandate")` (simplify →
   code-review → reuse-audit → dead-code → re-gate → Diwa learning). The team is **not done** until
   it returns `COMPLETE`.
3. **Persistence** — on GREEN + COMPLETE: append an **ADR-formatted** decision to
   `.noxa/memory/decisions.md` (via `Skill("noxa-memory")` `mode=refresh`) and write a per-run
   `.noxa/<slug>/session.md` (tier, gate result, Wave 2 verdict, mandate result, what shipped, key
   decisions). The in-repo files are the source of truth for decisions; Diwa owns learnings (vault).

---

## Codebase Mapping Mode (invoked by /noxa-extend Phase 0)
```

- [ ] **Step 8.2: Strengthen Diwa's Completion-Mandate reference**

In `commands/agents/diwa.md`, replace:
```
## How the pipeline uses Diwa (later phases)
- **Wave 0** calls `Skill("knowledge-vault")` mode=recall to pull relevant past learnings into the
  spec.
- **Completion Mandate** calls mode=log to record the run's key learning.
```
With:
```
## How the pipeline uses Diwa
- **Wave 0** calls `Skill("knowledge-vault")` mode=recall to pull relevant past learnings into the spec.
- **Completion Mandate** (`Skill("completion-mandate")`, step 6) calls `Skill("knowledge-vault")`
  mode=log to record the run's key learning in `Learnings/Dev/`. This is the **Persistence learnings
  owner** — the vault is the learnings home; architectural decisions live in the repo
  (`.noxa/memory/decisions.md`). If no vault is configured, this is a graceful no-op.
```

- [ ] **Step 8.3: Validate**

Run: `node scripts/validate.mjs`
Expected: `0 errors` (no new persona-parity warnings; both files still have their `Cognitive standard` line).

- [ ] **Step 8.4: Commit**

```bash
git add commands/agents/bryl.md commands/agents/diwa.md
git commit -m "docs(personas): Bryl owns gate/mandate/persistence; Diwa is persistence learnings owner"
```

---

## Task 9: Docs — AGENTS.md + README.md

**Files:**
- Modify: `AGENTS.md`
- Modify: `README.md`

- [ ] **Step 9.1: Add the two new skills to the AGENTS.md Skills table**

Replace:
```
| `enforce-ownership` | After Wave 1, revert any file a builder changed outside its contract's Owns lane (hard ownership) |
```
With:
```
| `enforce-ownership` | After Wave 1, revert any file a builder changed outside its contract's Owns lane (hard ownership) |
| `nine-gate-quality` | Wave 1 deterministic gate (fmt·lint·tsc·unit·intg·build·e2e); present gates hard-block, absent tooling skips; FAIL → fix → re-run (cap 3); gates 8–9 → Wave 2. PASS/BLOCKED |
| `completion-mandate` | Blocking finish on GREEN: /simplify · /code-review · reuse-audit · dead-code · re-gate · Diwa learning. COMPLETE/BLOCKED |
```

- [ ] **Step 9.2: Add the two new skills to the README file tree**

Replace:
```
  verify-and-fix-loop.md  # The closed-loop QA engine (detect → fix → re-verify)
  noxa-memory.md          # Durable cross-run project memory
```
With:
```
  nine-gate-quality.md    # Wave 1 deterministic gate (fmt·lint·tsc·unit·intg·build·e2e)
  completion-mandate.md   # Blocking finish: simplify · code-review · reuse · dead-code · re-gate · learn
  verify-and-fix-loop.md  # Wave 2 judgment review engine (detect → fix → re-verify)
  noxa-memory.md          # Durable cross-run project memory (+ ADR decisions log)
```

- [ ] **Step 9.3: Add a pipeline note in README after the Verify & Fix bullets**

Replace:
```
- **Governs security (Wave 2)** — the review pass is **Wave 2 — Independent Review**. Most security findings are auto-fixed like any bug, but Custodio can **VETO** a serious ship-blocking issue (RLS off, service key in client, no rate limiting, unauthenticated admin route) so it pauses for your explicit sign-off instead of being silently patched, or **KILL** an approach that's unsafe by design so the loop halts for a re-plan. Bryl decides uphold vs. override; the loop's verdicts are `GREEN | VETOED | KILLED | ESCALATE | BLOCKED`.
```
With:
```
- **Governs security (Wave 2)** — the review pass is **Wave 2 — Independent Review**. Most security findings are auto-fixed like any bug, but Custodio can **VETO** a serious ship-blocking issue (RLS off, service key in client, no rate limiting, unauthenticated admin route) so it pauses for your explicit sign-off instead of being silently patched, or **KILL** an approach that's unsafe by design so the loop halts for a re-plan. Bryl decides uphold vs. override; the loop's verdicts are `GREEN | VETOED | KILLED | ESCALATE | BLOCKED`.
- **Gates before review, cleans before ship (Waves 1→2→Mandate)** — after Build, a deterministic **9-Gate** (fmt·lint·tsc·unit·intg·build·e2e) must pass before Wave 2 runs (present gates hard-block; absent tooling is skipped). After a GREEN Wave 2, a blocking **Completion Mandate** runs `/simplify`, `/code-review`, reuse-audit, and dead-code removal, then **re-runs the 9-Gate** to prove the cleanups are safe and has Diwa log the run's learning. Finally the run **persists**: an ADR entry in `.noxa/memory/decisions.md` + a per-run `session.md`.
```

- [ ] **Step 9.4: Validate**

Run: `node scripts/validate.mjs`
Expected: `0 errors`.

- [ ] **Step 9.5: Verify**

Run (Grep tool, pattern `nine-gate-quality|completion-mandate` over `AGENTS.md` and `README.md`):
Expected: matches in both files.

- [ ] **Step 9.6: Commit**

```bash
git add AGENTS.md README.md
git commit -m "docs: register nine-gate-quality + completion-mandate; document the gate→review→mandate→persist flow"
```

---

## Task 10: Version bump → v1.11.0

**Files:**
- Modify: `.claude-plugin/plugin.json`

- [ ] **Step 10.1: Bump the version**

Replace:
```
  "version": "1.10.0",
```
With:
```
  "version": "1.11.0",
```

- [ ] **Step 10.2: Validate (now reports v1.11.0)**

Run: `node scripts/validate.mjs`
Expected: `OK  noxadevteam v1.11.0 — 44 files validated, 0 errors`.

- [ ] **Step 10.3: Commit**

```bash
git add .claude-plugin/plugin.json
git commit -m "chore: bump noxadevteam to v1.11.0 (9-Gate + Completion Mandate + Persistence)"
```

---

## Task 11: Final validation + dress-rehearsal trace + finish branch

No file changes — coherence check against spec §10, then ship.

- [ ] **Step 11.1: Full validator pass**

Run: `node scripts/validate.mjs`
Expected: `OK  noxadevteam v1.11.0 — 44 files validated, 0 errors`.

- [ ] **Step 11.2: Confirm a clean branch + expected commits**

Run: `git status --short`
Expected: only `?? Handoff.md` untracked.

Run: `git log --oneline main..HEAD`
Expected: the spec + plan commits plus the 10 implementation commits from Tasks 1–10.

- [ ] **Step 11.3: Dress-rehearsal trace (spec §10 — read the edited text, confirm each path is coherent)**

Walk these through the new skills + wired commands and confirm the text routes each correctly:
1. **Gate PASS:** TS project, lint+tsc+build+unit present, e2e absent → gates 1–6 PASS, 7 `n/a`, 8–9 `→ Wave 2` → `PASS` → Wave 2 runs. (Confirm `nine-gate-quality` detection table + termination.)
2. **Gate FAIL→fix:** a `tsc` error → finding owned by Omhar → fix-pass → re-run → PASS within cap. (Confirm FIX section reuses the loop fix-pass.)
3. **Gate BLOCKED:** build error unfixable in 3 rounds → `BLOCKED`, no Wave 2. (Confirm orchestrator STEP 3.5/5.5 halt.)
4. **Mandate auto-clean:** GREEN run → `/simplify` + dead-code remove an unused helper → re-gate green → Diwa logs learning → `COMPLETE` → session.md + ADR written. (Confirm `completion-mandate` steps + persistence.)
5. **Mandate self-protect:** a simplify edit breaks `tsc` on re-gate → revert that cleanup, flag it → still `COMPLETE`. (Confirm step 5 revert clause.)
6. **No vault:** mandate step 6 finds no Obsidian vault → graceful no-op, mandate still `COMPLETE`. (Confirm step 6 no-op clause + Diwa note.)

Expected: all six are unambiguous. If any is ambiguous, fix the wording inline (re-validate + amend the relevant task's commit) before finishing.

- [ ] **Step 11.4: Finish the branch**

REQUIRED SUB-SKILL: invoke `superpowers:finishing-a-development-branch` — fast-forward merge `feat/phase4` into `main`, push to `origin/main`. Version is already v1.11.0. **This completes the roadmap** — no Phase 5.

---

## Self-Review (completed by plan author)

**1. Spec coverage** — every spec section maps to a task:
- §3 9-Gate (`nine-gate-quality`, gates 1–7, 8–9→Wave 2, graceful skip, FAIL→fix cap 3, gate-report) → **Task 1**.
- §4 verify-loop restructure (remove static lane, GREEN precondition, Wave-2 precondition) → **Task 3**.
- §5 Completion Mandate (`completion-mandate`, 5 steps + re-gate + Diwa, COMPLETE/BLOCKED) → **Task 2**.
- §6 Persistence (ADR in decisions.md, session.md, Diwa learning) → **Task 4** (ADR format) + Tasks 5/6/7 (persistence wiring) + Task 8 (Bryl/Diwa ownership).
- §7 Orchestrator wiring (build 3.5/4.5, extend 5.5/6.5, verify gate+mandate, bryl/diwa/memory) → **Tasks 5, 6, 7, 8, 4**.
- §8 files + v1.11.0 + AGENTS/README → **Tasks 9, 10**; skill-before-command order honored (Tasks 1–2 before 5–7).
- §9 tiering (T1+, T0 skips) → stated in Tasks 1, 2, 5, 6.
- §10 testing (validator + 6 dress-rehearsals) → **Task 11**.

**2. Placeholder scan** — every step has exact Create-content or Replace/With text. `<…>`/`[…]`/`<NNN>` tokens live inside report/ADR templates (intentional fill-ins matching the surrounding doc style), not plan placeholders.

**3. Type/term consistency** — checked across tasks: gate verdicts `PASS | BLOCKED`; mandate verdicts `COMPLETE | BLOCKED`; loop verdicts `GREEN | VETOED | KILLED | ESCALATE | BLOCKED`; skill ids exactly `nine-gate-quality` / `completion-mandate` everywhere; `/simplify` + `/code-review` always slash-form (never `Skill(...)`) per the validator; gates named identically (`fmt · lint · tsc · unit · intg · build · e2e`) in the skill, both orchestrators, and the docs; STEP numbers consistent (build 3.5/4.5, extend 5.5/6.5, verify 1.5/2.5).

**Note for the executor:** several `old_string` anchors live in files edited by Phase 3C (verify-loop, noxa-build, noxa-extend) and `noxa-extend`'s vocabulary lines weren't read verbatim in full — **Grep/Read the anchor before each Edit** and adjust whitespace/arrows to match exactly. CRLF normalization means a fresh Read may be required before Edit.
