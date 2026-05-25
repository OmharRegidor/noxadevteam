# Design: Verify-and-Fix Loop — a closed QA gate for Noxa's Dev Team

**Date:** 2026-05-25
**Status:** Approved (brainstorming) → implementing
**Author:** Noxa's Dev Team session

## Problem

When a user builds a feature with `/noxa-build`, the feature is implemented but bugs
reach the user anyway — both functional bugs and UI/UX bugs. The team's specialists
feel "not connected": each produces a report that goes nowhere, and the user ends up
doing QA themselves.

Two concrete root causes in the current pipeline:

1. **No fix loop.** `/noxa-build` explicitly states: *"The pipeline never auto-fixes
   failures. It produces clear artifacts and lets the user decide."* When Custodio /
   Franco / Gemini find P0/P1 issues, or tests fail, the pipeline **halts and dumps
   reports** on the user. Findings never flow back into a correction cycle.
2. **Review is static, not runtime.** In Phase 3, reviewers read the `git diff` and
   reports — nobody renders the UI or clicks anything. Gemini judges design from source,
   not screenshots. The only runtime check (Phase 4 Playwright) is skipped if Phase 3
   found a P0, runs only golden-path scenarios, and happens *after* review instead of
   feeding it. UI/UX bugs therefore sail straight through to the user.

## Decisions (locked during brainstorming)

| # | Decision | Choice |
|---|----------|--------|
| 1 | What happens when bugs are found | **Auto-fix & re-verify loop** — team owns the feature until it's green |
| 2 | Runtime verification depth | **Full: run app + click flows + screenshot review** |
| 3 | Loop safety valve | **Cap 3 rounds, then escalate** with a precise "couldn't fix" report |
| 4 | Scope | **`/noxa-build` (loop baked in) + new standalone `/noxa-verify`**; `/noxadevteam` stays read-only |
| 5 | Architecture | **Reusable `verify-and-fix-loop` skill** both commands invoke; existing specialists do the fixing |

## The command surface (3 commands)

| Command | When | Builds? | Edits code? |
|---------|------|---------|-------------|
| `/noxa-build "<feature>"` | Build something new | Yes | Yes — writes + fixes (loop baked in) |
| `/noxa-verify [target]` | QA code that already exists | No | Yes — fixes only |
| `/noxadevteam [target]` | Want a second opinion, no edits | No | No — read-only (unchanged) |

`/noxa-build` and `/noxa-verify` share one engine (the skill). `/noxadevteam` is kept
deliberately read-only — a safe "advisor that never touches my files."

## Section 1 — Core: closed loop + shared `findings.json`

The connective tissue that makes the team "connected" is a single artifact every lane
reads and writes: `findings.json`. Detection lanes append findings; the triage step
assigns severity + owner; fix passes update status; re-verify reopens regressions.

### The loop (max 3 rounds)

```
ROUND N (N = 1..3)
  ① VERIFY (detect)  → writes findings.json
       static · runtime · visual · QA · security lanes
  ② TRIAGE (Bryl)    → dedupe · severity P0–P3 (SLC escalation) · assign OWNER
  ③ GATE: zero P0/P1 remaining AND runtime passes AND visual review clean?
       YES → GREEN ✓  (deliver to user)
       NO  → ④
  ④ FIX  Jazelei (frontend) ∥ Omhar (backend)   → update findings.json status
  → loop back to ①
After round 3 still not GREEN → ESCALATE (precise remaining list + per-round history)
```

### `findings.json` schema

```json
{
  "slug": "add-stripe-checkout",
  "round": 2,
  "cap": 3,
  "verdict": "in_progress",
  "runtime_available": true,
  "findings": [{
    "id": "F-001",
    "source": "gemini-visual",
    "severity": "P1",
    "category": "ui-visual",
    "location": "src/components/Cart.tsx:42",
    "evidence": ".noxa/<slug>/artifacts/screens/cart-empty-375.png",
    "description": "Empty-cart message overflows container at 375px",
    "suggested_fix": "max-width + truncate; wrap in flex-col",
    "owner": "jazelei",
    "status": "fixed",
    "history": [
      {"round": 1, "status": "open"},
      {"round": 2, "status": "fixed"}
    ]
  }]
}
```

- `category` ∈ `ui-visual | ui-interaction | functional | backend | security | static`
- `status` ∈ `open | fixing | fixed | wontfix | reopened`
- `owner` ∈ `jazelei | omhar` (the only two specialists who edit code in the loop)

## Section 2 — Verification lanes (detection)

Each round runs these lanes; all append to `findings.json`. Lanes are selected by what
changed (reuse `/noxadevteam`'s agent-selection logic) to save tokens.

1. **Static lane** (always, cheap, orchestrator-run): `tsc --noEmit`, lint, build, plus
   `dead-code-detector` + `file-size-guard`. Each failure → a finding with `file:line`.
2. **Runtime lane** (the new core — see protocol below): start the app, drive the
   feature's flows with Playwright MCP, capture per-state screenshots + console errors +
   failed network requests + a11y snapshot. Broken interaction / console error / network
   failure → a finding.
3. **Visual review lane — Gemini (opus):** receives the screenshots, reviews the *rendered*
   UI for visual/layout/UX bugs (overflow, misalignment, contrast, broken responsive,
   inconsistent rhythm) at 320/768/1440/2560. Each issue → a finding citing the screenshot.
4. **Functional/QA lane — Franco (sonnet):** reviews runtime evidence + diff: did flows
   behave correctly? edge cases (input/state/network)? Each issue → a finding.
5. **Security lane — Custodio (sonnet):** only when changed files warrant it. Findings →
   `findings.json`.

### Runtime verification protocol (the riskiest, most novel piece)

The **orchestrator owns the dev-server lifecycle** (one start, one teardown) so parallel
subagents don't fight over the port; the **in-browser driving happens inside the Gemini and
Franco subagents**, whose personas already declare Playwright MCP access. They connect to the
already-running URL — they never start their own server.

1. **Detect how to start the app** (orchestrator): read `package.json` scripts (`dev`, then
   `start`), detect framework. Determine the base URL (default localhost; read script/port).
2. **Start the dev server in the background** (orchestrator), poll the URL until ready
   (bounded wait, e.g. ~60s). If it never comes up, see fallback.
3. **Determine routes/flows** (orchestrator): from `plan.md` "User Flow" / "Test scenarios"
   when present; otherwise derive from the changed components/routes.
4. **Drive + capture** (inside Gemini + Franco subagents) with Playwright MCP for each user
   flow and each state (initial / loading / empty / error / success) at 320, 768, 1440,
   2560 px: `browser_navigate`, `browser_resize`, `browser_snapshot`,
   `browser_click`/`browser_fill_form`, `browser_take_screenshot`,
   `browser_console_messages`, `browser_network_requests`. Screenshots →
   `.noxa/<slug>/artifacts/screens/` (gitignored).
5. **Tear down** the dev server (orchestrator) after both subagents return.

**Graceful fallback (robustness):** if the app cannot be started (no dev server,
backend-only feature, missing env/secrets), the runtime + visual lanes are **skipped**,
`runtime_available` is set `false` with a recorded reason, and the loop proceeds with the
static + QA + security lanes (degraded — same as today's static review). The final report
states clearly that runtime was not verified. The loop never hard-fails because the app
couldn't run.

## Section 3 — Fix dispatch + specialist Fix Mode

After triage, the GATE decides. If not green, dispatch fixes:

- **One Jazelei fix-pass** handles ALL open frontend findings (`ui-visual`,
  `ui-interaction`, and frontend `static`/`functional`). Single invocation avoids
  conflicting edits across multiple findings in the same files.
- **One Omhar fix-pass** handles ALL open backend findings (`backend`, backend `static`,
  server-side `security`/`functional`).
- The two passes run **in parallel** (independent files).
- Security findings: the owning engineer applies the fix (Custodio's recommendation is
  attached as guidance). Custodio reviews, does not edit.
- Gemini stays review-only — visual findings carry concrete CSS/layout guidance that
  Jazelei applies. (Designer specifies; frontend engineer implements.)

Each fix-pass updates `findings.json`: `open → fixing → fixed` (or `wontfix` with a
reason). Then the loop re-verifies; a fix that breaks something else surfaces as a new or
`reopened` finding next round.

**New persona section — "Fix Mode" (Jazelei + Omhar):** given a list of findings
(severity, `file:line`, evidence/screenshot, suggested fix), apply *minimal, targeted*
fixes only — no unrelated refactoring, no scope expansion. Re-run the relevant audit
skills (`dead-code-detector`, `file-size-guard`) after. Report what changed per finding ID.

## Section 4 — Integration + error handling

### `/noxa-build` changes

- **STEP 4 (Review) and STEP 5 (Test) are replaced** by a single **STEP 4 — Verify & Fix
  loop** that invokes `Skill("verify-and-fix-loop")` against the just-built feature
  (`slug`, `plan.md`, changed files). The loop subsumes the old static review (lanes 3–5),
  the old Playwright test (lane 2), and adds triage + the fix loop.
- **STEP 5 → Final report** consumes the loop's `verify-report.md` (and SLC verdict).
- The single human gate (STEP 2 plan approval) is unchanged. There is no new mid-loop
  human gate — the user chose full autonomy with a 3-round cap.

### `/noxa-verify` (new command)

- `argument-hint: [target: files | branch | feature description]`.
- STEP 0: derive slug, set up `.noxa/<slug>/`, detect app-run context. Default target =
  `git diff` (uncommitted) / recent changes if no argument.
- STEP 1: if no `plan.md` exists, write a short "expected behavior" brief from the target +
  user description so the lanes know what "correct" means.
- STEP 2: invoke `Skill("verify-and-fix-loop")`.
- STEP 3: final report.
- `allowed-tools` includes Agent, Playwright MCP, Bash (git / npm / dev server), Edit, Write.

### `/noxadevteam`

- **Unchanged.** Stays read-only by design.

### Error handling

| Situation | Behavior |
|-----------|----------|
| App won't start | Skip runtime + visual lanes; `runtime_available=false`; continue degraded; report says runtime unverified |
| A fix introduces a regression | Caught next round as new/`reopened` finding; tracked in history |
| Cap (3 rounds) hit, P0/P1 remain | `ESCALATE`: report remaining findings + per-round attempt history + `file:line` + suggested fix |
| Build can't be made to pass after attempts | `BLOCKED`: report the blocker |
| A finding has no clear owner | Bryl assigns in triage, or flags it in the report |
| Token runaway | Hard cap = 3 rounds; runtime lane bounded to the feature's routes/flows (no whole-app crawl) |

### Artifacts (follow existing convention)

- Committed: `.noxa/<slug>/verify-report.md` (final, human-readable).
- Gitignored (`.noxa/*/artifacts/`): `findings.json`, `screens/*.png`, dev-server logs.

## Acceptance smoke test

On a small sample web feature, confirm:

1. `findings.json` is produced and grows across lanes.
2. The runtime lane catches a real injected bug (e.g. a button that throws, or an
   overflowing element at 375px) that static review would miss.
3. A fix-pass edits the code and flips the finding to `fixed`.
4. Re-verify confirms the fix and reaches `GREEN`.
5. With a deliberately unfixable bug, after 3 rounds the verdict is `ESCALATE` with a
   precise remaining-issues report.
6. On a backend-only / non-runnable target, `runtime_available=false` and the loop still
   completes via the static + QA lanes.

## Out of scope (YAGNI)

- No 10th agent / no new persona file (architecture B keeps role boundaries clean).
- No auto-commit of fixes by the loop itself — `/noxa-build` and `/noxa-verify` own
  commit decisions; the loop only edits the working tree.
- No `/noxadevteam --fix` flag (kept read-only on purpose).
- No cross-command chaining (`/noxadevteam` never silently launches `/noxa-build`).
