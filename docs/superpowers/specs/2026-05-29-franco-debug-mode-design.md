# Franco Mode D — Debug & Fix Loop — Design Spec

**Date:** 2026-05-29
**Author:** OmharRegidor
**Status:** Draft — awaiting user review
**Related:** `commands/agents/franco.md` (persona, primary change), `commands/franco.md` (solo command), `skills/verify-and-fix-loop.md` (shares the fixer-dispatch philosophy)

---

## 1. Problem

The plugin has no symptom-driven debugger. `/noxa-verify` runs a broad QA sweep across changed code and auto-fixes findings, but it does not take a *specific* bug ("the Save button does nothing") and systematically root-cause it. Users want to describe a single symptom and have the team diagnose it, fix it, and confirm it's resolved — all from one command.

Decision: do NOT build a separate `/noxa-debug` command. Instead, add a **Debug & Fix Loop** capability to Franco (Senior QA Engineer), invoked via the existing `/noxadevteam:franco` (a.k.a. `/franco`). Franco is QA — diagnosis and verification are his domain — so this is a natural fit.

---

## 2. Design choices (locked during brainstorming)

| Decision | Choice | Rationale |
|---|---|---|
| Where it lives | A new **Mode D** in Franco's persona, triggered by symptom input to `/franco` | User chose to put it in Franco, not a new command |
| Fix authority | Franco **diagnoses and orchestrates**; Jazelei/Omhar apply the actual code fix | Keeps Franco in his QA lane (he never edits app code); reuses existing Fix Modes |
| Flow shape | **Loop**: diagnose → fix → Franco QA re-verify → re-diagnose → … | User wants it to keep trying until QA confirms it works |
| Success exit | Franco's QA confirms the symptom is gone | User's stated stop condition |
| Failure exit (safety cap) | **3 rounds**, then escalate with per-round history | Prevents infinite loops on unfixable bugs; matches verify-and-fix-loop's cap |
| Owner routing | UI/visual/interaction → Jazelei; data/API/server/logic → Omhar; mixed → both | Matches existing specialist boundaries |
| Version bump | `1.2.0` → `1.3.0` | Backward-compatible feature addition |

---

## 3. Trigger — how Franco picks Debug mode vs. Review mode

The `/franco` solo command currently routes to a QA Review. Mode D is selected from the user's input:

- **Symptom language → Mode D (Debug & Fix).** Examples: "the Save button does nothing", "the modal renders behind the overlay", "login works locally but 500s in prod", "the list flickers on scroll", "X is broken", "Y throws an error".
- **File path or explicit review intent → existing QA Review mode.** Examples: "/franco src/Cart.tsx", "/franco review the auth tests".
- **Ambiguous → Franco asks ONE disambiguating question:** "Do you want me to review this code, or debug a specific bug? If debugging, what's the symptom and how do I reproduce it?"

---

## 4. The Debug & Fix Loop

The loop runs rounds `1..3`. Each round = DIAGNOSE → CLASSIFY → DISPATCH → APPLY → RE-VERIFY.

```
ROUND N (N = 1..3):

① DIAGNOSE (Franco)
   - Reproduce the symptom. For UI bugs, drive the app with Playwright MCP
     (mcp__plugin_playwright_playwright__*) and capture the broken state:
     screenshot + browser_console_messages + browser_network_requests.
   - If the symptom cannot be reproduced, STOP and ask the user for exact repro steps.
   - Gather evidence: console errors, failed/4xx/5xx requests, the actual rendered
     DOM/state, what differs between working and broken.
   - List candidate root causes ranked by likelihood; rule each in/out with evidence.
   - Output a CONFIRMED root cause with file:line — not a guess. On round 2+, incorporate
     the evidence from the previous failed fix.

② CLASSIFY OWNER (Franco)
   - UI / visual / interaction / render root cause  → Jazelei
   - data / API / server / business-logic root cause → Omhar
   - mixed → both (dispatched in parallel)

③ DISPATCH FIXER (Franco, via the Agent tool)
   - Spawn the owning specialist in their Fix Mode, passing:
     root cause + file:line + fix recommendation + evidence screenshot/logs.
   - Jazelei: model opus, read commands/agents/jazelei.md "Mode C — Fix".
   - Omhar:   model sonnet, read commands/agents/omhar.md Fix Mode.
   - If both: spawn in a single message (parallel; they touch different files).

④ APPLY FIX (Jazelei / Omhar)
   - Specialist applies a minimal, targeted fix (no scope creep), returns what changed.

⑤ RE-VERIFY (Franco's QA)
   - Re-reproduce the original symptom via Playwright (same steps as ①).
   - Symptom GONE  → exit RESOLVED. Write the report.
   - Still broken  → feed the new observed state back into ① for the next round.

After round 3 still broken → exit ESCALATE with full per-round history.
```

### Exit conditions

- **RESOLVED** — Franco's QA re-verification confirms the symptom is gone. The defining success signal.
- **ESCALATE** — 3 rounds exhausted, symptom persists. Franco reports each round's diagnosis, the fix attempted, and why it didn't resolve — so the user has a precise trail.
- **CANNOT REPRODUCE** — Franco can't trigger the symptom in round 1; he asks the user for repro steps rather than guessing.

### Why re-diagnose each round (not blind re-fix)

If round 1's fix doesn't resolve the symptom (or introduces a new problem), round 2 begins with fresh evidence from the failed attempt. This converges on the true root cause instead of repeatedly applying variations of a wrong fix.

---

## 5. Persona changes — `commands/agents/franco.md`

Add a new section **"Mode D — Debug & Fix Loop"**, parallel to the existing Mode B and Mode C. It contains:

1. **When this mode runs** — the trigger heuristic from Section 3.
2. **The loop** — the 5-step round structure from Section 4, with the 3-round cap.
3. **Playwright reproduction protocol** — reuse the Mode C navigation/observe pattern (navigate, drive, capture console + network).
4. **Owner classification rules** — Jazelei vs. Omhar vs. both.
5. **Dispatch protocol** — exact `Agent({...})` shape for spawning Jazelei (opus) / Omhar (sonnet) in Fix Mode with the finding.
6. **Output template** — the Debug & Fix Report (Section 7).

Add ONE line to the **Boundaries → "Will do"** list:
> - Debug a reported symptom: reproduce it, confirm root cause, dispatch the owning specialist (Jazelei/Omhar) to fix it, and re-verify — looping up to 3 rounds until QA passes.

The existing "Will NOT do" boundary stays intact — Franco does not write component or backend code; he orchestrates the fix.

---

## 6. Command change — `commands/franco.md`

The solo command already has `Agent`, `Edit`, `Write`, `Read`, `Grep`, `Glob`, Bash, and Playwright MCP in its `allowed-tools` — so Franco can spawn subagents and drive the browser. The only change needed is a short instruction so the command enters Mode D on symptom input:

Add after the existing "Read @agents/franco.md" line:
> If `$ARGUMENTS` describes a **symptom or bug** (not a file path or a review request), run **Mode D — Debug & Fix Loop** from your persona: diagnose the root cause, dispatch Jazelei (UI) or Omhar (backend) to fix it via the Agent tool, then re-verify — looping up to 3 rounds until your QA confirms it's resolved or escalating with the per-round history.

No change to `allowed-tools` is required (Agent + Playwright + Edit already present).

---

## 7. Output template (Debug & Fix Report)

```markdown
## Franco's Debug & Fix Report

**Symptom:** <what the user reported>
**Verdict:** RESOLVED ✓ | ESCALATE ⚠ | CANNOT REPRODUCE ✗
**Rounds used:** <n>/3

### Root cause (confirmed)
<the one confirmed cause, file:line, with the evidence that confirmed it>

### Fixes applied
- Round <n> by <Jazelei|Omhar>: <what changed at file:line and why it addresses the cause>

### Verification
**Symptom gone:** yes (re-reproduced — now works) | no
<screenshot / console / network evidence of the fixed state>

### If ESCALATE
<per-round history: each round's diagnosis + the fix attempted + why it didn't resolve>

### If CANNOT REPRODUCE
<what Franco tried + the exact repro info he needs from the user>
```

---

## 8. README change

Update the solo-review section (where `/franco` is listed) to note that Franco also debugs-and-fixes:

> `/franco <symptom>` — describe a bug and Franco diagnoses the root cause, dispatches Jazelei/Omhar to fix it, and re-verifies via QA (loops up to 3 rounds until it works). `/franco <file>` still runs a QA review.

One-paragraph addition; no restructuring.

---

## 9. Files changed

| File | Status | Lines |
|---|---|---|
| `commands/agents/franco.md` | Modify | +~70 (Mode D section) + 1 (Boundaries) |
| `commands/franco.md` | Modify | +~2 (debug-branch instruction) |
| `README.md` | Modify | +~2 |
| `.claude-plugin/plugin.json` | Modify | +1/-1 (version bump) |
| `docs/superpowers/specs/2026-05-29-franco-debug-mode-design.md` | Create | this file |

No new agents, no new commands, no new skills.

---

## 10. Out of scope

- A standalone `/noxa-debug` command (user chose to put it in Franco)
- Franco editing app code himself (he orchestrates; Jazelei/Omhar fix)
- More than 3 rounds (the cap; for broader issues use `/noxa-verify`)
- Persistent debug-session state across context resets (single-invocation loop only)
- Deep backend profiling like DB query plans (Franco reproduces + points to it; Omhar owns deep backend diagnosis within his fix)
- Reusing the `verify-and-fix-loop` skill's machinery directly — Mode D is a lighter, symptom-scoped loop embedded in Franco's persona, not a call into that skill (avoids the broad-sweep detection lanes that don't fit single-symptom debugging)

---

## 11. Success criteria

When this is live:
1. `/franco "the X button does nothing"` triggers Mode D, not a QA review.
2. Franco reproduces the bug (or asks for repro steps if he can't).
3. Franco produces a confirmed root cause with file:line and evidence — not a guess.
4. The owning specialist (Jazelei or Omhar) is auto-dispatched and applies a fix.
5. Franco re-verifies; the loop continues until QA passes or 3 rounds are exhausted.
6. The user gets a report with verdict (RESOLVED/ESCALATE/CANNOT REPRODUCE), root cause, fixes applied, and verification evidence.
7. `/franco src/SomeFile.tsx` still runs the existing QA Review (no regression to review mode).

---

## 12. Risks

- **Loop cost:** up to 3 rounds, each spawning a fixer subagent + Franco re-verification. Mitigation: the 3-round cap; most reproducible bugs resolve in 1-2 rounds.
- **Mode-detection ambiguity:** Franco might misread a review request as a debug request or vice versa. Mitigation: the disambiguating question when input is unclear; clear examples in the persona.
- **Reproduction dependency:** if the app can't be started (no dev server, missing env), Franco can't reproduce UI bugs. Mitigation: Mode D falls back to static diagnosis (read the code, reason about the cause) and clearly flags that runtime reproduction was unavailable — same graceful-degradation philosophy as the verify-and-fix-loop runtime lane.
