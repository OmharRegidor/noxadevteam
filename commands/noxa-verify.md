---
description: Run Noxa's Dev Team verify-and-fix loop on existing code — detect bugs (static + runtime + visual), auto-fix them, and re-verify until green
allowed-tools: Agent, Read, Edit, Write, Grep, Glob, AskUserQuestion, Bash(git:*), Bash(ls:*), Bash(mkdir:*), Bash(npx:*), Bash(npm:*), Bash(tsc:*)
argument-hint: <files | branch | feature description to verify>  (optional — defaults to current changes)
---

# /noxa-verify — Verify & fix existing code

You run Noxa's Dev Team's closed-loop QA gate against code that **already exists** (written
by hand, an older feature, or a branch) — code that did NOT necessarily come from
`/noxa-build`. The team detects bugs, **fixes them**, and re-verifies up to 3 rounds until
the feature is green or it escalates with a precise report.

This is the same engine `/noxa-build` uses for its Verify & Fix step. The only difference:
here there is no plan/build — you start from existing code.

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
3. **Create dirs:** `mkdir -p .noxa/<slug>/inputs` and `mkdir -p .noxa/<slug>/artifacts`.
4. **Capture context:** `git status`, `git diff --stat`, `git log -5 --oneline`.
5. **Load project memory.** Invoke `Skill("noxa-memory")` with `mode=read`. If
   `.noxa/memory/codebase-map.md` exists, use it to ground the expected-behavior brief
   (conventions, design tokens, states the app uses) and to source candidate
   `regression_flows` from its "Critical flows" section. If it is missing, do NOT block on
   `init` here — verify can proceed without it; just note the map is absent.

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

---

## STEP 2 — Verify & Fix loop

Invoke `Skill("verify-and-fix-loop")` with:
- `slug` = `<slug>`
- `target` = the resolved files/diff from STEP 0
- `plan` = `.noxa/<slug>/plan.md` if it exists, else `.noxa/<slug>/inputs/expected.md`
- `cap` = 3
- `regression_flows` *(optional)* = the "Critical flows" from `.noxa/memory/codebase-map.md`
  whose entry routes the target touches. Pass them so Franco also re-drives the existing flows
  this change could break. Omit if the memory map is absent or no flow is adjacent to the target.

Let the skill run its full loop (detect → triage → fix → re-verify). It writes
`.noxa/<slug>/artifacts/findings.json`, screenshots under `.noxa/<slug>/artifacts/screens/`,
and `.noxa/<slug>/verify-report.md`, and returns a verdict (`GREEN | ESCALATE | BLOCKED`).

---

## STEP 3 — Final report

Read `.noxa/<slug>/verify-report.md` and display:

~~~
# /noxa-verify: <slug> — <GREEN ✓ | ESCALATE ⚠ | BLOCKED ✗>

## Outcome
**Verdict:** GREEN | ESCALATE | BLOCKED   ·   **Rounds:** <n>/3
**Runtime verified:** yes | no (<reason>)

## What the team fixed
[bullet list from verify-report.md — each F-id, location, what was wrong, fix applied]

## Still needs you (ESCALATE only)
[remaining P0/P1 with file:line + suggested fix + what was tried each round]

## SLC verdict
| Pillar | Status | Notes |
|--------|--------|-------|
| Simple | OK/WARN/FAIL | |
| Lovable | OK/WARN/FAIL | |
| Complete | OK/WARN/FAIL | |

## Suggested next step
- GREEN:    review the diff, then commit
- ESCALATE: address the remaining items (or re-run /noxa-verify after manual changes)
- BLOCKED:  see verify-report.md — the app couldn't be built/run
~~~

---

## Notes

- This command **edits your working tree** (it applies fixes) but does **not commit** —
  review the diff and commit yourself.
- For a read-only second opinion with **no edits**, use `/noxadevteam` instead.
- If the app can't be started (backend-only, missing env), the loop still runs static +
  QA + security lanes and clearly flags that runtime was not verified.
