---
description: Run Noxa's Dev Team verify-and-fix loop on existing code — detect bugs (static + runtime + visual), auto-fix them, and re-verify until green
allowed-tools: Agent, Read, Edit, Write, Grep, Glob, AskUserQuestion, Bash(git:*), Bash(ls:*), Bash(mkdir:*), Bash(npx:*), Bash(npm:*), Bash(tsc:*), Bash(python3:*), mcp__playwright__*, mcp__plugin_playwright_playwright__*, WebFetch, Bash(graphify:*), mcp__graphify__*, Bash(strix:*), Bash(docker:*), mcp__context7__*
argument-hint: <files | branch | feature description to verify>  (optional — defaults to current changes)
---

# /noxa-verify — Verify & fix existing code

Find bugs in code that **already exists**, fix them, and check again, for up to 3 rounds.

The target is in `$ARGUMENTS`.

---

## STEP 0 — Initialize

1. **Resolve the target:**
   - If `$ARGUMENTS` names files/paths → that's the target.
   - If `$ARGUMENTS` names a branch → `git diff main...<branch> --stat` is the target.
   - If `$ARGUMENTS` is a feature description → resolve to the relevant files via Grep/Glob.
   - If `$ARGUMENTS` is empty → target = uncommitted changes (`git diff --stat`) and recent
     work (`git log -5 --oneline`). If the tree is clean, ask via `AskUserQuestion` what to
     verify.
2. **Derive `slug`** — lowercase kebab-case of the target description, ~40 chars.
3. **Create dirs:** `mkdir -p .noxa/<slug>/inputs` and `mkdir -p .noxa/<slug>/artifacts`. If the project's
   `.gitignore` has no `.noxa/*/artifacts/` and `.noxa/*/goal-lock.json` lines, append them; recordings and screenshots must never be committed.
4. **Capture context:** `git status`, `git diff --stat`, `git log -5 --oneline`.
5. **Load project memory.** Invoke `Skill("noxa-memory")` with `mode=read`. If
   `.noxa/memory/codebase-map.md` exists, use it to ground the expected-behavior brief
   (conventions, design tokens, states the app uses) and to source candidate
   `regression_flows` from its "Critical flows" section. If it is missing, do NOT block on
   `init` here — verify can proceed without it; just note the map is absent. The visual lane reads
   `.noxa/memory/design-system.md` when it exists.

---

## STEP 1 — Expected-behavior brief

The verify lanes need to know what "correct" means.

- If `.noxa/<slug>/plan.md` already exists (e.g. this feature went through `/noxa-build`
  earlier) → use it as the source of expected behavior.
- Otherwise, write a short `.noxa/<slug>/inputs/expected.md`:
  - What the feature is supposed to do (from `$ARGUMENTS` + reading the target code, grounded
    in `.noxa/memory/codebase-map.md` if present).
  - The user flow(s) and the states that should exist (initial/loading/empty/error/success).
  - Any acceptance criteria you can infer.
  - Keep it tight — this is a brief, not a plan. Do not redesign the feature.

Then start the **goal lock** (`goal-and-loop`, "Goal lock"): write `.noxa/<slug>/goal-lock.json`
with the Write tool, one entry per goal in `.noxa/<slug>/goals.md` if it exists, else one goal G1
from the brief ("<the feature> works in every state, with no P0 or P1 left"), each `not done`.
From here on, nobody asks the user anything until the final report.

---

## STEP 1.5 — 9-Gate quality check

Invoke `Skill("nine-gate-quality")` with `slug`, `target` (from STEP 0), `cap` = 3. It writes `.noxa/<slug>/gate-report.md`.

- **PASS**: continue to STEP 2.
- **BLOCKED**: halt and show `gate-report.md`.

---

## STEP 2 — Wave 2: Verify & Fix loop

Invoke `Skill("verify-and-fix-loop")` with:
- `slug` = `<slug>`
- `target` = the resolved files/diff from STEP 0
- `plan` = `.noxa/<slug>/plan.md` if it exists, else `.noxa/<slug>/inputs/expected.md`
- `cap` = 3
- `regression_flows` *(optional)* = the "Critical flows" from `.noxa/memory/codebase-map.md`
  whose entry routes the target touches. Pass them so Franco also re-drives the existing flows
  this change could break. Omit if the memory map is absent or no flow is adjacent to the target.
- `goals` *(optional)* = `.noxa/<slug>/goals.md` if it exists, so Franco re-checks the user's
  goals on video.

The skill writes `.noxa/<slug>/verify-report.md` and returns one verdict. It never stops halfway to ask.
- `GREEN`: deliver.
- `ESCALATE`: P0 or P1 findings are still open after 3 rounds.
- `VETOED`: a ship-blocking security issue could not be fixed the safe way in 3 rounds; the final report asks the user to choose.
- `KILLED`: the approach is unsafe by design; no fix was tried, the run needs a new plan.
- `BLOCKED`: the app cannot be built.

If the app cannot be started, the runtime and visual lanes are skipped and the report says runtime was not verified.

**Goal lock after the loop.** Copy Franco's goal table into `.noxa/<slug>/goal-lock.json` (`done`, `not done` or `waiting on you`). While a goal is `not done`, do not write the final report: run `Skill("verify-and-fix-loop")` again on the open goals (cap 1) and update the lock. Stop when every goal is `done` or `waiting on you`, or when the lock's attempts run out (then "Still needs you" lists each open goal, what blocks it, and the `/goal` line).

---

## STEP 2.5 — Completion Mandate (on GREEN)

Only when the verdict is GREEN. Invoke `Skill("completion-mandate")` with `slug`, `target`, `cap` = 3. It writes `.noxa/<slug>/mandate-report.md`. On `BLOCKED`, show the report and halt.

---

## STEP 3 — Final report

Read `.noxa/<slug>/verify-report.md` and display:

~~~
# /noxa-verify: <slug> — <GREEN ✓ | VETOED ⛔ | KILLED ☠ | ESCALATE ⚠ | BLOCKED ✗>

## Outcome
**Verdict:** GREEN | VETOED | KILLED | ESCALATE | BLOCKED   ·   **Rounds:** <n>/3
**9-Gate:** PASS | BLOCKED   ·   **Mandate:** COMPLETE | n/a   ·   **Runtime verified:** yes | no (<reason>)

## What the team fixed
[bullet list from verify-report.md — each F-id, location, what was wrong, fix applied]

## Still needs you (ESCALATE, or the goal lock ran out)
[remaining P0/P1 with file:line + suggested fix + what was tried each round]
[To let Claude keep fixing until it is done: the ready `/goal` line from the `goal-and-loop`
 skill, in a fenced block, for the user to paste. Never start it yourself.]

## SLC verdict
| Pillar | Status | Notes |
|--------|--------|-------|
| Simple | OK/WARN/FAIL | |
| Lovable | OK/WARN/FAIL | |
| Complete | OK/WARN/FAIL | |

## Suggested next step
- GREEN:    review the diff, then type `/ship` to send it (the ready line from `goal-and-loop`, "`/ship` and `/steward`")
- VETOED:   resolve the security veto (fix / override with rationale / cancel), then re-run /noxa-verify
- KILLED:   approach rejected as unsafe — revise the approach (see verify-report.md), then re-run
- ESCALATE: address the remaining items (or re-run /noxa-verify after manual changes)
- BLOCKED:  see gate-report.md / verify-report.md — a gate failed or the app couldn't be built/run
~~~

### STEP 3.1 — Final security scan (Claude Security)

Invoke `Skill("final-security-scan")` and follow it on every verdict except `BLOCKED` and `KILLED` over the directories this run fixed, at `medium` effort. The plugin asks the user one fixed question about time and tokens first. It skips that question when the user's request already accepted the cost. CRITICAL and HIGH findings are fixed the safe way without asking, re-gated, confirmed by Custodio, and added to the report under "Final security scan". Plugin or Workflow tool missing: say `claude-security: not run (<why>)` with the setup line, and finish.

**On GREEN + COMPLETE, persist the run** (optional for verify): append an ADR-formatted entry via
`Skill("noxa-memory")` `mode=refresh` and write `.noxa/<slug>/session.md`. Diwa logged the key
learning in the mandate. Skip on any non-GREEN verdict.

---

## Notes

- This command **edits your working tree** (it applies fixes) but does **not commit** —
  review the diff and commit yourself.
- For a read-only second opinion with **no edits**, use `/noxadevteam` instead.
