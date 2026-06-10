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
