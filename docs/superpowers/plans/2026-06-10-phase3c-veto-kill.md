# Phase 3C — Wave 2 Review + Veto/Kill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a governance path to the existing review wave — Custodio can VETO (serious security issue → human sign-off) or KILL (approach unsafe by design → halt + re-plan) — relabel the loop's review "Wave 2 — Independent Review," and add two new verdicts (`VETOED`, `KILLED`).

**Architecture:** This is a **documentation/spec change** to a Claude Code plugin (markdown + one JSON manifest). No runtime code, no test framework. The "test" after every task is the repo validator: `node scripts/validate.mjs` must print `0 errors`. Each task edits one file, validates, greps to confirm the change landed, and commits with explicit file paths (never `git add -A` — `Handoff.md` is untracked and must not be swept into a commit). The semantic core lands first (the `verify-and-fix-loop` engine + Custodio's authority), then the orchestrators that reference them, then the docs, then the version bump.

**Tech Stack:** Markdown skills/commands, `.claude-plugin/plugin.json` manifest, `scripts/validate.mjs` (Node) as the gate. Branch: `feat/phase3c-veto-kill` (already checked out, 1 commit ahead of `main` with the approved spec).

**Spec:** `docs/superpowers/specs/2026-06-09-phase3c-veto-kill-design.md` (design APPROVED).

**Locked decisions (from the spec):**
1. Relabel the loop's review as **Wave 2** — no separate review step (avoids reviewing twice).
2. **Custodio raises** VETO/KILL; **Bryl decides** uphold vs. override.
3. **VETO** = pause + user sign-off; **KILL** = halt + re-plan. New verdicts `VETOED` / `KILLED`.
4. Veto/kill exists only where the security lane runs — **T2+** (always T3). T0/T1 have no Custodio lane → no veto. No new skills/commands → no `WRITE_ALLOWED` change.

**Files modified (7):** `skills/verify-and-fix-loop.md`, `commands/agents/custodio.md`, `commands/noxa-build.md`, `commands/noxa-extend.md`, `AGENTS.md`, `README.md`, `.claude-plugin/plugin.json` (→ v1.10.0).

**Convention reminders:**
- Gate after every change: `node scripts/validate.mjs` → `0 errors`.
- Commit style: clean subject, **no `Co-Authored-By` trailers**.
- Stage explicit paths in every commit. Do **not** `git add -A` (avoids `Handoff.md`).
- If `Edit` reports "File modified since read" (CRLF normalization), `Read` the file again, then re-`Edit`.

---

## Task 1: `verify-and-fix-loop.md` — Wave 2 label + veto/kill engine

This is the heart of the change: relabel VERIFY as Wave 2, add the `veto`/`veto_kind` finding flag, add Bryl's veto/kill triage handling, expand the verdict set, and update the report template.

**Files:**
- Modify: `skills/verify-and-fix-loop.md`

- [ ] **Step 1.1: Expand the Outputs verdict line**

Replace:
```
- A **verdict**: `GREEN` | `ESCALATE` | `BLOCKED`.
```
With:
```
- A **verdict**: `GREEN` | `VETOED` | `KILLED` | `ESCALATE` | `BLOCKED`.
```

- [ ] **Step 1.2: Document the `veto` / `veto_kind` / `verdict` fields in "Field rules"**

Replace:
```
- `status` — `open | fixing | fixed | wontfix | reopened`.
- `history` — append `{round, status}` every round so escalation can show what was tried.
```
With:
```
- `status` — `open | fixing | fixed | wontfix | reopened`.
- `history` — append `{round, status}` every round so escalation can show what was tried.
- `veto` *(optional)* — `true` when the security lane (Custodio) marks this finding as **ship-blocking governance**, not a normal auto-fix. Absent / `false` on ordinary findings.
- `veto_kind` *(optional)* — `"veto"` (pause + human sign-off) or `"kill"` (halt + re-plan). Only meaningful when `veto: true`. Set **only** by Custodio on a Hard Ship-Blocker — see `commands/agents/custodio.md`.
- `verdict` (ledger-level) — `in_progress` during rounds; on exit one of `green | vetoed | killed | escalate | blocked` (the returned verdict is the upper-cased form).
```

- [ ] **Step 1.3: Relabel the ① VERIFY section as Wave 2**

Replace:
```
### ① VERIFY — detection lanes

Select lanes by what changed (reuse `/noxadevteam`'s relevance logic — don't run every
lane for every change). All lanes append to `findings.json`.
```
With:
```
### ① VERIFY — Wave 2: Independent Review (detection lanes)

**This detection pass is "Wave 2 — Independent Review."** The lanes already run independently
and in parallel; Wave 2 is a *label*, not a second review pass. The security lane (Custodio) may
additionally flag a finding for **veto/kill governance** — handled in ② TRIAGE.

Select lanes by what changed (reuse `/noxadevteam`'s relevance logic — don't run every
lane for every change). All lanes append to `findings.json`.
```

- [ ] **Step 1.4: Give Custodio's security lane the veto/kill trigger**

Replace:
```
**Security lane — Custodio (model: opus):** only if changed files warrant it (auth,
data, payments, server input). Read `commands/agents/custodio.md`. Findings →
`source: custodio-security`.
```
With:
```
**Security lane — Custodio (model: opus):** only if changed files warrant it (auth,
data, payments, server input). Read `commands/agents/custodio.md`. Findings →
`source: custodio-security`. On a **Hard Ship-Blocker** (RLS off · service key in client ·
no rate limiting · admin route with no auth), Custodio sets `veto: true` and either
`veto_kind: "veto"` (serious issue → human sign-off) or `veto_kind: "kill"` (approach unsafe
by design → halt + re-plan). A cleanly-fixable security P0 is **not** a veto — it flows
through the loop normally.
```

- [ ] **Step 1.5: Add Bryl's veto/kill governance to ② TRIAGE (handled before severity)**

Replace:
```
### ② TRIAGE — Bryl

Acting as Bryl (`commands/agents/bryl.md`), normalize the ledger:
```
With:
```
### ② TRIAGE — Bryl

**Veto / kill governance (Wave 2) — handle first, before severity.** If any finding carries
`veto: true`, Bryl (the decider) resolves it before normal triage:
- **`veto_kind: "kill"`** → set `verdict: killed`, write `verify-report.md` (the killing finding +
  Custodio's rationale + a suggested re-plan direction), and **exit the loop immediately — do not fix.**
- **`veto_kind: "veto"`, Bryl upholds** → set `verdict: vetoed` and surface to the user via
  `AskUserQuestion` with Bryl's recommendation and three choices:
  *(a) fix-and-continue* → demote the finding to a normal **P0** and continue the loop;
  *(b) accept risk + override* → record an explicit written override in `verify-report.md` and continue;
  *(c) cancel* → exit the loop with `verdict: vetoed`.
- **`veto_kind: "veto"`, Bryl overrides** (rare; requires written rationale) → demote to a normal
  **P0** and continue — no user prompt.

If no finding carries `veto`, triage proceeds straight to the normal pass below.

Acting as Bryl (`commands/agents/bryl.md`), normalize the ledger:
```

- [ ] **Step 1.6: Note the governance short-circuit in ③ GATE**

Replace:
```
If GREEN → set `verdict: green`, write `verify-report.md`, exit.
Else → proceed to FIX.
```
With:
```
**Governance verdicts short-circuit the gate.** If ② TRIAGE set `verdict: killed`, or exited with
`verdict: vetoed` (user chose cancel), the loop has already terminated — the GREEN checklist above
does not run. The full verdict set the loop can return is `GREEN | VETOED | KILLED | ESCALATE | BLOCKED`.

If GREEN → set `verdict: green`, write `verify-report.md`, exit.
Else → proceed to FIX.
```

- [ ] **Step 1.7: Add VETOED + KILLED to the Termination section**

Replace:
```
- **GREEN** — gate passed. Write `verify-report.md`, return verdict `GREEN`.
- **ESCALATE** — `cap` rounds done, P0/P1 still open. Write `verify-report.md` listing each
```
With:
```
- **GREEN** — gate passed. Write `verify-report.md`, return verdict `GREEN`.
- **VETOED** — a serious security issue needs explicit human sign-off before ship. The loop paused at
  the user's choice (fix / override / cancel); on cancel it returns `VETOED`. Write `verify-report.md`
  with the vetoed finding, Custodio's rationale, and Bryl's recommendation. Return verdict `VETOED`.
- **KILLED** — the feature's approach is unsafe by design; no in-scope patch fixes it. The loop halts
  without fixing. Write `verify-report.md` with the killing finding, Custodio's rationale, and a
  suggested re-plan direction. Return verdict `KILLED`. The caller should re-plan or abandon.
- **ESCALATE** — `cap` rounds done, P0/P1 still open. Write `verify-report.md` listing each
```

- [ ] **Step 1.8: Update the `verify-report.md` template verdict line**

Replace:
```
**Verdict:** GREEN ✓ | ESCALATE ⚠ | BLOCKED ✗
```
With:
```
**Verdict:** GREEN ✓ | VETOED ⛔ | KILLED ☠ | ESCALATE ⚠ | BLOCKED ✗
```

- [ ] **Step 1.9: Add a Veto/Kill section to the `verify-report.md` template**

Replace:
```
## Remaining (ESCALATE only)
- F-00y [Pn] <location> — <what's wrong> → <suggested fix>
  - Attempts: round 1 <…>, round 2 <…>, round 3 <…>
```
With:
```
## Remaining (ESCALATE only)
- F-00y [Pn] <location> — <what's wrong> → <suggested fix>
  - Attempts: round 1 <…>, round 2 <…>, round 3 <…>

## Veto / Kill (VETOED or KILLED only)
- **Verdict:** VETOED | KILLED
- **Finding:** F-00x [P0] <location> — <the ship-blocking security issue>
- **Custodio's rationale:** <why this is a Hard Ship-Blocker / why the approach is unsafe by design>
- **Bryl's decision:** upheld | overridden (<rationale>)
- **VETOED →** user's choice: fix-and-continue | accept-risk override (<rationale>) | cancel
- **KILLED →** suggested re-plan direction: <what a safe approach looks like>
```

- [ ] **Step 1.10: Validate**

Run: `node scripts/validate.mjs`
Expected: ends with `OK  noxadevteam v1.9.0 — 42 files validated, 0 errors` (version still 1.9.0 — bumped in Task 6).

- [ ] **Step 1.11: Verify the edits landed**

Run (Grep tool, file `skills/verify-and-fix-loop.md`): pattern `VETOED|KILLED|veto_kind|Wave 2: Independent Review`
Expected: matches in Outputs line, field rules, VERIFY header, security lane, TRIAGE block, GATE, Termination, and report template (8+ hits).

- [ ] **Step 1.12: Commit**

```bash
git add skills/verify-and-fix-loop.md
git commit -m "feat(verify-loop): Wave 2 label + veto/kill governance (VETOED/KILLED verdicts)"
```

---

## Task 2: `custodio.md` — Veto / Kill authority section

Give Custodio the documented authority to raise VETO/KILL, anchored to his four Hard Ship-Blockers, placed right after that section.

**Files:**
- Modify: `commands/agents/custodio.md`

- [ ] **Step 2.1: Insert the "Veto / Kill authority (Wave 2)" section after Hard Ship-Blockers**

Replace:
```
Treat every review as if these four gates run first. If any fail, the review stops there — do not continue to lower-severity findings until these are fixed.

---

## Traits
```
With:
```
Treat every review as if these four gates run first. If any fail, the review stops there — do not continue to lower-severity findings until these are fixed.

---

## Veto / Kill authority (Wave 2)

In the **Wave 2 — Independent Review** of the `verify-and-fix-loop`, you hold a governance lever
beyond normal findings. Most security issues are *normal* findings: a cleanly-fixable P0 (e.g. "add
the missing rate limit") flows through the loop and gets auto-fixed like anything else — **that is not
a veto.** Reserve veto/kill for the two cases below, and set the flag directly on the finding.

- **VETO** — a serious, ship-blocking security issue that must not be *silently* auto-patched and
  shipped without a human seeing it. Your four **Hard Ship-Blockers** are the canonical triggers:
  RLS off on a table · service role key in client code · an endpoint with no rate limiting · an
  admin/internal route with no server-side auth check. Set `veto: true, veto_kind: "veto"` on the
  finding. The loop pauses for the user's explicit sign-off (fix / accept-risk override / cancel).

- **KILL** — the feature's **approach is unsafe by design** and no in-scope patch fixes it: e.g. the
  design exposes every tenant's rows by default, or auth is structurally bypassable (no patch short of
  re-architecting closes it). Set `veto: true, veto_kind: "kill"`. The loop halts without fixing and
  the caller re-plans.

You **raise**; **Bryl decides** (uphold vs. override). You do not edit code or merge — you flag the
finding and supply the rationale and, for a KILL, the re-plan direction. Veto/kill exists only where
your security lane runs — **T2 and above** (always on T3); T0/T1 have no security lane, so no veto.

---

## Traits
```

- [ ] **Step 2.2: Validate**

Run: `node scripts/validate.mjs`
Expected: `0 errors`.

- [ ] **Step 2.3: Verify**

Run (Grep tool, file `commands/agents/custodio.md`): pattern `Veto / Kill authority \(Wave 2\)|veto_kind`
Expected: section header + at least two `veto_kind` mentions.

- [ ] **Step 2.4: Commit**

```bash
git add commands/agents/custodio.md
git commit -m "feat(custodio): add Veto/Kill authority (Wave 2 governance)"
```

---

## Task 3: `noxa-build.md` — Wave 2 label + VETOED/KILLED in STEP 4 and final report

**Files:**
- Modify: `commands/noxa-build.md`

- [ ] **Step 3.1: Relabel the STEP 4 header**

Replace:
```
## STEP 4 — Verify & Fix loop (PHASE 3)
```
With:
```
## STEP 4 — Wave 2: Verify & Fix loop (PHASE 3)
```

- [ ] **Step 3.2: Expand the returned-verdict line**

Replace:
```
The skill writes `.noxa/<slug>/verify-report.md` and returns a verdict:
`GREEN` | `ESCALATE` | `BLOCKED`.
```
With:
```
The skill writes `.noxa/<slug>/verify-report.md` and returns a verdict:
`GREEN` | `VETOED` | `KILLED` | `ESCALATE` | `BLOCKED`.
```

- [ ] **Step 3.3: Add the governance exits to "No mid-loop halt"**

Replace:
```
**No mid-loop halt.** Unlike the old pipeline, P0 findings do not halt — they get fixed.
The only exit points are GREEN (deliver), ESCALATE (3 rounds exhausted), or BLOCKED (app
fundamentally won't build).
```
With:
```
**No mid-loop halt.** Unlike the old pipeline, P0 findings do not halt — they get fixed.
Exit points are GREEN (deliver), ESCALATE (3 rounds exhausted), or BLOCKED (app fundamentally
won't build) — plus two **Wave 2 governance** exits: **VETOED** (Custodio flagged a serious
ship-blocking security issue → the loop paused for your explicit sign-off) and **KILLED**
(the approach is unsafe by design → the loop halted for a re-plan, no fix attempted).
```

- [ ] **Step 3.4: Expand the final-report verdict line**

Replace:
```
**Verdict:** GREEN ✓ | ESCALATE ⚠ | BLOCKED ✗   ·   **Verify rounds:** <n>/3
```
With:
```
**Verdict:** GREEN ✓ | VETOED ⛔ | KILLED ☠ | ESCALATE ⚠ | BLOCKED ✗   ·   **Verify rounds:** <n>/3
```

- [ ] **Step 3.5: Add a "Security governance" block after "Still needs you"**

Replace:
```
## Still needs you (ESCALATE only)
[remaining P0/P1 with file:line + suggested fix + what was tried each round]

## Phase artifacts (committed to .noxa/<slug>/)
```
With:
```
## Still needs you (ESCALATE only)
[remaining P0/P1 with file:line + suggested fix + what was tried each round]

## Security governance (VETOED / KILLED only)
[VETOED] Custodio vetoed a ship-blocking security issue — <finding + file:line>. Bryl's
recommendation: <…>. Ship is blocked pending your decision (fix / accept-risk override / cancel).
[KILLED] The approach is unsafe by design — <killing finding + rationale>. Re-run /noxa-build
with a revised approach (suggested direction in verify-report.md).

## Phase artifacts (committed to .noxa/<slug>/)
```

- [ ] **Step 3.6: Extend "Suggested next step" with VETOED / KILLED**

Replace:
```
## Suggested next step
- GREEN:    review the diff, then commit + ship
- ESCALATE: address the remaining P0/P1 items, then re-run /noxa-verify <slug>
- BLOCKED:  see verify-report.md — the app couldn't be built/run
~~~
```
With:
```
## Suggested next step
- GREEN:    review the diff, then commit + ship
- VETOED:   resolve the security veto (fix it, override with rationale, or cancel), then re-run /noxa-verify <slug>
- KILLED:   the approach was rejected as unsafe — re-run /noxa-build with the revised approach in verify-report.md
- ESCALATE: address the remaining P0/P1 items, then re-run /noxa-verify <slug>
- BLOCKED:  see verify-report.md — the app couldn't be built/run
~~~
```

- [ ] **Step 3.7: Add two rows to the Failure handling table**

Replace:
```
| Verify loop finds P0/P1 bugs | **Auto-fixed and re-verified** (up to 3 rounds) | GREEN report; no manual action needed |
| Bugs unfixable after 3 rounds | ESCALATE at Phase 3 | verify-report.md: remaining items + what was tried |
| App can't be built/run | BLOCKED (or runtime lane skipped) | verify-report.md: blocker / "runtime not verified" |
```
With:
```
| Verify loop finds P0/P1 bugs | **Auto-fixed and re-verified** (up to 3 rounds) | GREEN report; no manual action needed |
| Custodio vetoes a security issue (Wave 2) | **VETOED** — loop pauses for your sign-off | verify-report.md: vetoed finding + Bryl's recommendation; choose fix / override / cancel |
| Approach unsafe by design (Wave 2) | **KILLED** — loop halts, no fix attempted | verify-report.md: killing finding + rationale + suggested re-plan direction |
| Bugs unfixable after 3 rounds | ESCALATE at Phase 3 | verify-report.md: remaining items + what was tried |
| App can't be built/run | BLOCKED (or runtime lane skipped) | verify-report.md: blocker / "runtime not verified" |
```

- [ ] **Step 3.8: Update the closing paragraph to name veto/kill**

Replace:
```
Phase 3 (Verify & Fix) **auto-fixes** what it finds and only hands the user a feature that
is GREEN — or an ESCALATE report with a precise, attempted-fix history when a bug resists 3
rounds. Phases 1–2 still halt on hard blockers and produce clear artifacts.
```
With:
```
Phase 3 (Verify & Fix) **auto-fixes** what it finds and only hands the user a feature that
is GREEN — or an ESCALATE report with a precise, attempted-fix history when a bug resists 3
rounds. The one thing it will **not** silently auto-patch is a Custodio **veto/kill**: a serious
ship-blocking security issue pauses for your sign-off (VETOED) and an unsafe-by-design approach
halts for a re-plan (KILLED). Phases 1–2 still halt on hard blockers and produce clear artifacts.
```

- [ ] **Step 3.9: Validate**

Run: `node scripts/validate.mjs`
Expected: `0 errors`.

- [ ] **Step 3.10: Verify**

Run (Grep tool, file `commands/noxa-build.md`): pattern `Wave 2|VETOED|KILLED`
Expected: header relabel + verdict lines + governance block + table rows (8+ hits).

- [ ] **Step 3.11: Commit**

```bash
git add commands/noxa-build.md
git commit -m "feat(noxa-build): Wave 2 label + VETOED/KILLED handling in STEP 4 + final report"
```

---

## Task 4: `noxa-extend.md` — Wave 2 label + VETOED/KILLED in STEP 6 and final report

Mirrors Task 3 for the brownfield pipeline.

**Files:**
- Modify: `commands/noxa-extend.md`

- [ ] **Step 4.1: Relabel the STEP 6 header**

Replace:
```
## STEP 6 — Phase 3: Verify & Fix loop (with regression sweep)
```
With:
```
## STEP 6 — Wave 2: Verify & Fix loop (Phase 3, with regression sweep)
```

- [ ] **Step 4.2: Expand the returned-verdict line**

Replace:
```
The skill writes `.noxa/<slug>/verify-report.md` and returns:
`GREEN` | `ESCALATE` | `BLOCKED`.
```
With:
```
The skill writes `.noxa/<slug>/verify-report.md` and returns:
`GREEN` | `VETOED` | `KILLED` | `ESCALATE` | `BLOCKED`.
```

- [ ] **Step 4.3: Add the governance exits to "No mid-loop halt"**

Replace:
```
**No mid-loop halt:** P0/P1 findings (including regressions) are auto-fixed across rounds.
Exit points are GREEN (deliver), ESCALATE (3 rounds exhausted), or BLOCKED (app won't build).
```
With:
```
**No mid-loop halt:** P0/P1 findings (including regressions) are auto-fixed across rounds.
Exit points are GREEN (deliver), ESCALATE (3 rounds exhausted), or BLOCKED (app won't build) —
plus two **Wave 2 governance** exits: **VETOED** (Custodio flagged a serious ship-blocking
security issue → the loop paused for your sign-off) and **KILLED** (the approach is unsafe by
design → the loop halted for a re-plan, no fix attempted).
```

- [ ] **Step 4.4: Expand the final-report verdict line**

Replace:
```
**Verdict:** GREEN ✓ | ESCALATE ⚠ | BLOCKED ✗   ·   **Verify rounds:** <n>/3
```
With:
```
**Verdict:** GREEN ✓ | VETOED ⛔ | KILLED ☠ | ESCALATE ⚠ | BLOCKED ✗   ·   **Verify rounds:** <n>/3
```

- [ ] **Step 4.5: Add a "Security governance" block after "Still needs you"**

Replace:
```
## Still needs you (ESCALATE only)
[remaining P0/P1 with file:line + suggested fix + what was tried each round]

## Phase artifacts (in .noxa/<slug>/)
```
With:
```
## Still needs you (ESCALATE only)
[remaining P0/P1 with file:line + suggested fix + what was tried each round]

## Security governance (VETOED / KILLED only)
[VETOED] Custodio vetoed a ship-blocking security issue — <finding + file:line>. Bryl's
recommendation: <…>. Ship is blocked pending your decision (fix / accept-risk override / cancel).
[KILLED] The approach is unsafe by design — <killing finding + rationale>. Re-run /noxa-extend
with a revised approach (suggested direction in verify-report.md).

## Phase artifacts (in .noxa/<slug>/)
```

- [ ] **Step 4.6: Extend "Suggested next step" with VETOED / KILLED**

Replace:
```
## Suggested next step
- GREEN:    review the diff, then commit + ship
- ESCALATE: address the remaining P0/P1 items, then re-run /noxa-verify <slug>
- BLOCKED:  see verify-report.md — the app couldn't be built/run
~~~
```
With:
```
## Suggested next step
- GREEN:    review the diff, then commit + ship
- VETOED:   resolve the security veto (fix it, override with rationale, or cancel), then re-run /noxa-verify <slug>
- KILLED:   the approach was rejected as unsafe — re-run /noxa-extend with the revised approach in verify-report.md
- ESCALATE: address the remaining P0/P1 items, then re-run /noxa-verify <slug>
- BLOCKED:  see verify-report.md — the app couldn't be built/run
~~~
```

- [ ] **Step 4.7: Add two rows to the Failure handling table**

Replace:
```
| Verify loop finds P0/P1 bugs (incl. regressions) | Auto-fixed and re-verified (up to 3 rounds) | GREEN report; no manual action needed |
| Bugs unfixable after 3 rounds | ESCALATE at Phase 3 | verify-report.md: remaining items + what was tried |
```
With:
```
| Verify loop finds P0/P1 bugs (incl. regressions) | Auto-fixed and re-verified (up to 3 rounds) | GREEN report; no manual action needed |
| Custodio vetoes a security issue (Wave 2) | **VETOED** — loop pauses for your sign-off | verify-report.md: vetoed finding + Bryl's recommendation; choose fix / override / cancel |
| Approach unsafe by design (Wave 2) | **KILLED** — loop halts, no fix attempted | verify-report.md: killing finding + rationale + suggested re-plan direction |
| Bugs unfixable after 3 rounds | ESCALATE at Phase 3 | verify-report.md: remaining items + what was tried |
```

- [ ] **Step 4.8: Validate**

Run: `node scripts/validate.mjs`
Expected: `0 errors`.

- [ ] **Step 4.9: Verify**

Run (Grep tool, file `commands/noxa-extend.md`): pattern `Wave 2|VETOED|KILLED`
Expected: header relabel + verdict lines + governance block + table rows (8+ hits).

- [ ] **Step 4.10: Commit**

```bash
git add commands/noxa-extend.md
git commit -m "feat(noxa-extend): Wave 2 label + VETOED/KILLED handling in STEP 6 + final report"
```

---

## Task 5: `AGENTS.md` + `README.md` — note Wave 2 + veto/kill

**Files:**
- Modify: `AGENTS.md`
- Modify: `README.md`

- [ ] **Step 5.1: Update the `verify-and-fix-loop` row in AGENTS.md**

Note: pipes inside a markdown table cell are escaped as `\|`.

Replace:
```
| `verify-and-fix-loop` | The core engine: detect → triage → fix → re-verify until GREEN (max 3 rounds) |
```
With:
```
| `verify-and-fix-loop` | The core engine (**Wave 2 — Independent Review**): detect → triage → fix → re-verify until GREEN (max 3 rounds). Custodio can **VETO** (pause for human sign-off) or **KILL** (halt + re-plan) a ship-blocking security issue; verdicts `GREEN \| VETOED \| KILLED \| ESCALATE \| BLOCKED`. |
```

- [ ] **Step 5.2: Add a "Governs security (Wave 2)" bullet in README.md**

Replace:
```
- **Delivers GREEN** — or, if a bug resists 3 rounds, **escalates** with a precise report of what's left and what was tried each round.
```
With:
```
- **Delivers GREEN** — or, if a bug resists 3 rounds, **escalates** with a precise report of what's left and what was tried each round.
- **Governs security (Wave 2)** — the review pass is **Wave 2 — Independent Review**. Most security findings are auto-fixed like any bug, but Custodio can **VETO** a serious ship-blocking issue (RLS off, service key in client, no rate limiting, unauthenticated admin route) so it pauses for your explicit sign-off instead of being silently patched, or **KILL** an approach that's unsafe by design so the loop halts for a re-plan. Bryl decides uphold vs. override; the loop's verdicts are `GREEN | VETOED | KILLED | ESCALATE | BLOCKED`.
```

- [ ] **Step 5.3: Validate**

Run: `node scripts/validate.mjs`
Expected: `0 errors`.

- [ ] **Step 5.4: Verify**

Run (Grep tool, pattern `VETOED|KILLED|Wave 2`, over `AGENTS.md` and `README.md`):
Expected: matches in both files.

- [ ] **Step 5.5: Commit**

```bash
git add AGENTS.md README.md
git commit -m "docs: note Wave 2 + veto/kill governance in AGENTS.md and README"
```

---

## Task 6: Version bump → v1.10.0

**Files:**
- Modify: `.claude-plugin/plugin.json`

- [ ] **Step 6.1: Bump the version**

Replace:
```
  "version": "1.9.0",
```
With:
```
  "version": "1.10.0",
```

- [ ] **Step 6.2: Validate (now reports v1.10.0)**

Run: `node scripts/validate.mjs`
Expected: ends with `OK  noxadevteam v1.10.0 — <N> files validated, 0 errors`.

- [ ] **Step 6.3: Commit**

```bash
git add .claude-plugin/plugin.json
git commit -m "chore: bump noxadevteam to v1.10.0 (Wave 2 review + veto/kill governance)"
```

---

## Task 7: Final validation + dress-rehearsal trace

No file changes — a coherence check against the spec's §8 test scenarios before finishing the branch. This is a read-and-confirm task, not a code test (the project has no runtime test suite).

- [ ] **Step 7.1: Full validator pass**

Run: `node scripts/validate.mjs`
Expected: `OK  noxadevteam v1.10.0 — <N> files validated, 0 errors`.

- [ ] **Step 7.2: Confirm the branch is clean except intended files**

Run: `git status --short`
Expected: only `?? Handoff.md` untracked (no staged/modified files left; `Handoff.md` was never committed).

Run: `git log --oneline main..HEAD`
Expected: the spec commit `eb56cf4` plus the 6 new commits from Tasks 1–6.

- [ ] **Step 7.3: Dress-rehearsal trace (spec §8 — read the edited text, confirm each path is coherent)**

Walk these three scenarios through the edited `skills/verify-and-fix-loop.md` + `commands/agents/custodio.md` and confirm the text routes each correctly:
1. **VETO:** an RLS-off finding → Custodio sets `veto: true, veto_kind: "veto"` (security lane) → Bryl upholds in TRIAGE → `AskUserQuestion` (fix / override / cancel) → on cancel, loop returns **VETOED**. Confirm: the security-lane text sets the flag, the TRIAGE block handles `veto_kind: "veto"` upheld, and Termination defines `VETOED`.
2. **KILL:** "the feature reads every tenant's rows by design" → `veto: true, veto_kind: "kill"` → TRIAGE sets `verdict: killed`, writes report, **exits without fixing** → loop returns **KILLED** + re-plan suggestion. Confirm: the TRIAGE `kill` branch exits before the FIX step, and Termination defines `KILLED`.
3. **Normal P0:** a missing rate limit (cleanly fixable) → Custodio does **not** set `veto` → flows through normal triage → auto-fixed in the loop as today. Confirm: the security-lane and Custodio text both state a cleanly-fixable P0 is **not** a veto.

Expected: all three paths are unambiguous in the edited text. If any is ambiguous, fix the wording inline (re-validate + amend the relevant task's commit) before finishing.

- [ ] **Step 7.4: Finish the branch**

REQUIRED SUB-SKILL: invoke `superpowers:finishing-a-development-branch` — fast-forward merge `feat/phase3c-veto-kill` into `main`, push to `origin/main`. The version is already at v1.10.0. After 3C ships, Phase 4 (9-gate chain + blocking Completion Mandate) begins in a fresh session.

---

## Self-Review (completed by plan author)

**1. Spec coverage** — every spec section maps to a task:
- §3 `verify-and-fix-loop` changes (VERIFY relabel, `veto`/`veto_kind` flag, TRIAGE veto/kill, GATE/Termination verdicts, report template) → **Task 1** (steps 1.1–1.9).
- §4 `custodio.md` Veto/Kill authority → **Task 2**.
- §5 orchestrators (`/noxa-build` STEP 4, `/noxa-extend` STEP 6 relabel + verdict handling in final report) → **Tasks 3 & 4**.
- §6 tiering (T2+) → stated in Task 2 (Custodio section) and Task 1 (security lane runs only when warranted).
- §7 files (incl. AGENTS.md, README.md, plugin.json → v1.10.0) → **Tasks 5 & 6**.
- §8 testing (validator green + 3 dress-rehearsal scenarios) → **Task 7**.

**2. Placeholder scan** — every step contains the exact Replace/With text. The `<…>`/`[…]` tokens inside the `verify-report.md` and final-report templates are intentional template fill-ins that already exist in those documents (matching the surrounding style), not plan placeholders.

**3. Type/term consistency** — checked across tasks: ledger verdicts are lowercase (`green | vetoed | killed | escalate | blocked`); returned/displayed verdicts are uppercase (`GREEN | VETOED | KILLED | ESCALATE | BLOCKED`); flag fields are exactly `veto` (boolean) and `veto_kind` (`"veto" | "kill"`) everywhere; the label is consistently "Wave 2 — Independent Review." Custodio's four Hard Ship-Blockers are cited identically as the canonical VETO triggers in both Task 1 (security lane) and Task 2 (Custodio section).
