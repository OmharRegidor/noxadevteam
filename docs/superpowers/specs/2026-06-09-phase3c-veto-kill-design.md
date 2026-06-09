# Phase 3C — Wave 2 Review + Veto/Kill

**Status:** Design approved — ready for implementation plan.
**Date:** 2026-06-09
**Part of:** roadmap Phase 3, sub-phase C. Depends on `verify-and-fix-loop` (the review wave it relabels) + Custodio (the veto holder). Phase 4 follows.

Phase 3C adds a **governance path** to the existing review wave: Custodio can VETO (a serious
security issue that must not be silently auto-patched → your sign-off) or KILL (the approach is
unsafe by design → halt + re-plan). It relabels the loop's review "Wave 2" — it does **not** add a
second review pass.

## 1. Goal & non-goals
**Goal:** veto/kill in `verify-and-fix-loop` + Custodio, with two new verdicts (VETOED, KILLED), and
the "Wave 2 — Independent Review" label.
**Non-goals:** a separate review step (the loop's VERIFY *is* Wave 2); broadening veto beyond
Custodio/Bryl; Phase 4 (9-gate + Completion Mandate).

## 2. Locked decisions
1. **Relabel the loop's review** as Wave 2 (no separate step — avoids reviewing twice).
2. **Custodio raises VETO/KILL; Bryl decides** uphold vs. override.
3. **VETO = pause + your sign-off; KILL = halt + re-plan.** New verdicts `VETOED` / `KILLED`.

## 3. `verify-and-fix-loop` changes
- **① VERIFY → relabel "Wave 2 — Independent Review."** Lanes unchanged (already independent + parallel).
- **Finding flag:** a finding may carry `veto: true` and `veto_kind: "veto" | "kill"`, set by the
  security lane (Custodio) on a ship-blocking issue (his four Hard Ship-Blockers are the canonical triggers).
- **② TRIAGE (Bryl):** when a finding carries veto/kill, before normal severity handling:
  - **`veto_kind: kill`** → set `verdict: killed`, write `verify-report.md` (the killing finding +
    Custodio's rationale + the suggested re-plan direction), and **exit the loop** (do not fix).
  - **`veto_kind: veto`, Bryl upholds** → set `verdict: vetoed`, surface to the user via
    `AskUserQuestion`: *(a) fix-and-continue · (b) accept risk + override · (c) cancel* with Bryl's
    recommendation. On (a) demote to normal P0 and continue; on (b) record an explicit override +
    continue; on (c) exit with `verdict: vetoed`.
  - **`veto_kind: veto`, Bryl overrides** (rare, with written rationale) → demote to normal P0, continue.
- **③ GATE / Termination:** verdicts are now `GREEN | VETOED | KILLED | ESCALATE | BLOCKED`.
  - `VETOED` — a security issue needs explicit human sign-off before ship (loop paused at the user's choice).
  - `KILLED` — approach rejected; the caller should re-plan (back to planning) or abandon.

## 4. `commands/agents/custodio.md`
Add a **"Veto / Kill authority (Wave 2)"** section:
- **VETO** a finding when it is a serious, ship-blocking security issue that must not be *silently*
  auto-patched and shipped without a human seeing it — his four Hard Ship-Blockers (RLS off, service
  key in client, no rate limiting, admin route with no auth) are the canonical triggers. Set
  `veto: true, veto_kind: "veto"` on the finding.
- **KILL** when the feature's *approach* is unsafe by design and no in-scope patch fixes it (e.g.,
  the design exposes all tenants' data; auth is structurally bypassable). Set `veto_kind: "kill"`.
- Custodio raises; **Bryl decides**. A normal, cleanly-fixable security P0 (e.g. add the missing
  rate limit) is **not** a veto — it flows through the loop as today.

## 5. Orchestrators
`/noxa-build` STEP 4 and `/noxa-extend` STEP 6: relabel the verify step **"Wave 2 — Verify & Fix"**,
and handle the two new verdicts in the final report:
- **VETOED** → show the vetoed issue + Bryl's recommendation; ship is blocked pending the user's decision.
- **KILLED** → show the killing finding + rationale; suggest re-running the build with a revised approach.

## 6. Tiering
Veto/kill exists wherever the security lane runs — **T2+** (always on T3). T0/T1 have no Custodio lane,
so no veto. Consistent with Phase 2's `review_lanes`.

## 7. Files
**Modified:** `skills/verify-and-fix-loop.md`, `commands/agents/custodio.md`, `commands/noxa-build.md`,
`commands/noxa-extend.md`, `AGENTS.md`, `README.md`, `.claude-plugin/plugin.json` (→ **v1.10.0**).
No new skills/commands → no `WRITE_ALLOWED` change.

## 8. Testing
- Validator green (v1.10.0).
- Dress-rehearsal:
  1. **VETO:** an RLS-off finding → Custodio sets `veto_kind: veto` → Bryl upholds → loop returns
     `VETOED` with a sign-off prompt (fix / override / cancel).
  2. **KILL:** "the feature reads every tenant's rows by design" → `veto_kind: kill` → loop returns
     `KILLED` + re-plan suggestion, no fix attempt.
  3. **Normal P0:** a missing rate limit (cleanly fixable) → no veto → auto-fixed in the loop as today.

## 9. Forward / out of scope
- **Phase 4:** 9-gate chain + blocking Completion Mandate (the last phase).
- Out of scope here: any new review lane; broadening veto beyond Custodio; gate/mandate changes.
