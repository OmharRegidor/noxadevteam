---
description: Plan -> Execute -> Verify & Fix a feature end-to-end with Noxa's Dev Team (auto-fixes bugs before handing to you)
allowed-tools: Agent, Read, Edit, Write, Grep, Glob, AskUserQuestion, Bash(git:*), Bash(ls:*), Bash(mkdir:*), Bash(npx:*), Bash(npm:*), Bash(tsc:*), Bash(python3:*), mcp__playwright__*, mcp__plugin_playwright_playwright__*, WebFetch, mcp__21st__*, mcp__plugin_21st_21st__*
argument-hint: <feature description in quotes>
---

# /noxa-build — End-to-end feature pipeline

You are orchestrating Noxa's Dev Team across 3 phases. The user's feature request is in `$ARGUMENTS`.

If `$ARGUMENTS` is empty, ask via `AskUserQuestion`: "What feature would you like to build? (one sentence)".

## Slug derivation
`slug` = lowercase, kebab-case version of the feature description, truncated to ~40 chars.
Example: `"Add Stripe checkout for premium users"` -> `add-stripe-checkout-for-premium-users` -> `add-stripe-checkout` (truncate at word boundary).

## Orchestration vocabulary

This file uses two numbering systems:
- **STEP** (0-5): orchestrator stages including non-pipeline steps (Init, Checkpoint, Final Report).
- **PHASE** (1-3): the 3 pipeline phases referenced in subagent prompts.

Mapping:
- STEP 0 Initialize  — pre-phase
- STEP 0.25 Triage (`triage-tiers`) — score → tier T0–T3; right-sizes the run (pre-phase)
- STEP 0.5 UX Discovery (Gemini) — UI-facing only; writes ux-directive.md (pre-phase)
- STEP 0.6 Wave 0 PRD (`write-prd`, Manny) — T3 only; writes prd.md (pre-phase)
- STEP 0.75 Pressure-test (`predict-pressure-test`) — pre-plan GO/CAUTION/STOP gate (non-trivial features)
- STEP 1 → **PHASE 1** Plan (Bryl)
- STEP 2 Checkpoint  — gate, not a phase
- STEP 3 → **PHASE 2 / Wave 1** Build — exclusive owners, enforced (Jazelei + Omhar)
- STEP 3.5 → **Wave 1: 9-Gate** (`nine-gate-quality`: fmt·lint·tsc·unit·intg·build·e2e; T1+; PASS/BLOCKED)
- STEP 4 → **PHASE 3 / Wave 2** Verify & Fix loop (`verify-and-fix-loop` skill: detect → fix → re-verify, max 3 rounds)
- STEP 4.5 → **Completion Mandate** (`completion-mandate`: simplify·code-review·reuse·dead-code·re-gate·Diwa-learning; BLOCKING; T1+; GREEN only)
- STEP 5 Final Report (+ Persistence: memory/ADR + session.md) — post-phase

The old "Review" (Phase 3) and "Test" (Phase 4) stages are now subsumed by the Verify &
Fix loop: it runs the same review lanes (Custodio/Franco/Gemini) AND drives the app at
runtime AND **fixes** what it finds, instead of halting and dumping reports.

---

## STEP 0 — Initialize

1. Create directories:
   - `mkdir -p .noxa/<slug>/inputs`
   - `mkdir -p .noxa/<slug>/artifacts`
   - Make sure the project's `.gitignore` ignores run artifacts. If it has no `.noxa/*/artifacts/` line,
     append one (create the file if needed). Recordings and screenshots must never be committed.
2. Capture context:
   - Run `git status` and `git log -5 --oneline`. Save outputs.
   - Run `git ls-files` and note the count of returned files to gauge codebase size (no need for `wc -l` — review the list directly).
3. Write `.noxa/<slug>/inputs/feature.md` with:

~~~
# Feature Request
<original $ARGUMENTS>

## Captured at start
- Branch: <current branch>
- Last 5 commits: <list>
- Working tree clean: <yes/no>
~~~

4. **Load project memory.** Invoke `Skill("noxa-memory")` with `mode=read`. If
   `.noxa/memory/codebase-map.md` exists, it is your fast-start context (stack, reusable
   components, design tokens, conventions, critical flows) — Bryl and the executors use it
   instead of re-scanning the repo. If it is missing, the skill runs `init` to create it.

---

## STEP 0.25 — Triage (triage-tiers)

Right-size the run before investing in it. Invoke `Skill("triage-tiers")` with the feature
description and `.noxa/memory/codebase-map.md`. It writes `.noxa/<slug>/inputs/triage.md` with the
**tier** (T0/T1/T2/T3) and the derived flags `run_ux`, `run_pressure_test`,
`run_plan_and_checkpoint`, plus the `builders` and `review_lanes` for this run.

Print one banner line and proceed (auto-pick + override):
`🧭 Triage: <tier> (<name>) — <n files · domains · risk> → proceeding. Reply 'tier T<n>' to override.`
If the user replies `tier T<n>` before the next gate, update `triage.md` and recompute the flags.

The tier governs the rest of the pipeline:
- **T0 (solo) → fast-path.** Skip STEP 0.5–4. Dispatch ONE specialist for the dominant domain
  (frontend → Jazelei, backend → Omhar, otherwise Bryl) to implement the change inline against
  `feature.md`. Then run a static check (`tsc --noEmit` / lint / build if the repo has them), show
  `git diff --stat HEAD`, and go to STEP 5. No checkpoint.
- **T1/T2/T3** continue below, with each optional step gated by the triage flags.

---

## STEP 0.5 — UX Discovery (Gemini, Opus 4.8) — UI-facing features only

The target-user-first discipline, run before planning, **only when the feature involves
user-facing UI**.

0. **Gate on tier.** Skip this entire step unless `run_ux` is true (tier ≥ T1 and UI-facing). T0 never reaches here.

1. **Gate on UI-facing work.** Decide `is_ui_facing` from `$ARGUMENTS`:
   - UI-facing if it mentions a page / screen / component / form / flow / dashboard / view /
     modal / "UI" / "user-facing", or is plainly something an end user interacts with.
   - Backend-only if it's a migration, cron job, internal API/script, data pipeline, or infra
     with no user-facing surface.
   - If clearly backend-only → **skip this step** and go to STEP 1.
   - If ambiguous → ask once via `AskUserQuestion`: "Does this feature have a user-facing UI?
     (If yes, I'll define the target user first.)"

2. **Run the target-user intake (orchestrator-driven).** Subagents can't prompt the user, so
   YOU (the orchestrator) ask Gemini's structured intake via `AskUserQuestion` — capture all
   five fields, asking for any the user leaves blank (never guess the user):
   Primary user persona · Primary job-to-be-done · Usage context (device/environment/
   frequency) · Tech proficiency (novice → power user) · Accessibility / constraints.
   **Optional — motion reference.** If `$ARGUMENTS` names a website or a video for an animation or
   effect, or the user offers one, capture the URL or file path and which part to watch. Never
   require one; most features have none.

3. **Dispatch Gemini to synthesize the directive:**
~~~
Agent({
  description: "Gemini UX discovery for <slug>",
  model: "opus",
  prompt: "<read commands/agents/gemini.md and follow it. Do ONLY Mode D step ② (MAP the journey) and the directive-writing half of step ③ (write the UX Directive). Skip step ③'s Jazelei dispatch and steps ④/⑤ — the pipeline owns build + verification.>

           You are invoked for /noxa-build Phase 0 — UX Discovery. The target-user profile is
           ALREADY captured (below) — do NOT ask the user anything; synthesize from it.

           Target-user profile (the five fields the orchestrator captured via AskUserQuestion in sub-step 2 — paste their values here):
           <persona · job-to-be-done · usage context · tech proficiency · accessibility/constraints>

           Feature: <$ARGUMENTS>

           Motion reference: <URL or video file + which part to watch, or "none">
           If there is one: invoke Skill("video-capture"), record only that part with
           --out .noxa/<slug>/artifacts/reference, and write what it does, in plain words and
           numbers, into the UX Directive under a **Reference motion** heading. Do not ask the
           user to confirm it; the orchestrator does that at the plan checkpoint.

           Produce the user journey (simplest path per goal + per-goal acceptance criteria),
           name a reference anchor, and WRITE the full UX Directive to
           .noxa/<slug>/inputs/ux-directive.md (use your UX Directive template). Return: the
           path + a 5-line summary. Do NOT dispatch Jazelei or Franco here — the pipeline owns
           build + verification."
})
~~~

4. Read `.noxa/<slug>/inputs/ux-directive.md` after Gemini returns. It feeds Bryl (STEP 1) and
   Jazelei (STEP 3), and the journey is what Franco task-walks in the Verify & Fix loop.

---

## STEP 0.6 — Wave 0 PRD (Manny, T3 only)

For the biggest features, write a product spec before planning. **Gate:** run only if `tier == T3`
(from triage). Skip otherwise.

1. **Gather prior art.** Summarize relevant `.noxa/memory/` decisions + map, and run a Diwa recall:
   invoke `Skill("knowledge-vault")` in `recall` mode on the feature's domain; capture its answer.
2. **Dispatch Manny to write the PRD:**
~~~
Agent({
  description: "Manny PRD (Wave 0) for <slug>",
  model: "opus",
  prompt: "<read commands/agents/manny.md and follow it> You are invoked in PRD Mode (Wave 0).
           Feature: <$ARGUMENTS>.  Inputs: .noxa/<slug>/inputs/feature.md, ux-directive.md (if it
           exists), and this prior art: <paste the noxa-memory highlights + the Diwa recall answer>.
           Follow Skill('write-prd'): write .noxa/<slug>/inputs/prd.md with stories + acceptance
           criteria, scope, diagrams (Skill('diagram')), prior art, and success metrics. Return the
           path + a 5-line summary."
})
~~~
3. Read `.noxa/<slug>/inputs/prd.md`. It feeds the pressure-test (STEP 0.75) and Bryl's plan (STEP 1).

---

## STEP 0.75 — Pressure-test the approach (predict-pressure-test)

Catch a doomed approach **before** investing in a full plan. Skip for trivial changes (copy
tweak, single-prop change, config bump); run it whenever the feature adds a new flow, touches
data/auth, or spans frontend + backend.

0. **Gate on tier.** Run this step only if `run_pressure_test` (tier ≥ T2). Skip for T0/T1.
1. Draft a 3–6 line **proposed approach** from `feature.md` + `.noxa/memory/codebase-map.md`
   (what to add, what to reuse, the data/route shape). This is a sketch, not a plan.
2. Invoke `Skill("predict-pressure-test")` with `feature`, `approach`, and `context`
   (paths to `feature.md`, `.noxa/memory/codebase-map.md`, and `ux-directive.md` if present).
3. Handle the verdict:
   - **GO** — proceed to STEP 1. Carry every "must-address constraint" into Bryl's plan prompt.
   - **CAUTION** — proceed to STEP 1, but the cautions become **mandatory plan requirements**.
   - **STOP** — do NOT plan. Surface the STOP reason via `AskUserQuestion`: revise approach,
     override and proceed, or cancel. Only continue once resolved.

The result is written to `.noxa/<slug>/inputs/pressure-test.md` and fed to Bryl in STEP 1.

---

## STEP 1 — Plan (Bryl, Opus 4.8)

Spawn Bryl as a subagent:

~~~
Agent({
  description: "Bryl planning <slug>",
  model: "opus",
  prompt: "<read commands/agents/bryl.md and follow it>

           You are invoked in PLANNING MODE for /noxa-build Phase 1.

           Feature: <$ARGUMENTS>
           Inputs:  .noxa/<slug>/inputs/feature.md  (read it)
                    .noxa/memory/codebase-map.md  (read it IF it exists — the durable project map: stack, reusable components, design tokens, conventions, critical flows. Plan around what already exists; prefer reuse over net-new.)
                    .noxa/<slug>/inputs/pressure-test.md  (read it IF it exists — the pre-plan panel verdict. Every 'must-address constraint' is a REQUIREMENT your plan must visibly satisfy; show how each is handled.)
                    .noxa/<slug>/inputs/ux-directive.md  (read it IF it exists — the locked target user + journey to plan around; fold it into scope and the User Flow)
                    .noxa/<slug>/inputs/prd.md  (read it IF it exists — the T3 product spec: stories, acceptance criteria, scope, diagrams. Align scope with it; reference its diagrams instead of duplicating.)

           Follow your Planning Mode procedure EXACTLY:
             1. Read .noxa/<slug>/inputs/feature.md
             2. Run pre-flight (git ls-files, package.json, sample files)
             3. Invoke Skill('react-best-practices') and Skill('typescript-best-practices')
             4. Produce .noxa/<slug>/plan.md per the exact skeleton in your persona

           Return: path to plan.md + a 5-line summary."
})
~~~

For `tier ≥ T1`, Bryl also invokes `Skill("contract-authoring")` so `plan.md` ends with a
`## Per-agent contracts` section (one disjoint-ownership contract per builder). The Execute step
hands each builder its contract.

Read `.noxa/<slug>/plan.md` after Bryl returns.

---

## STEP 2 — Checkpoint (the ONLY human gate)

**Gate:** run only if `run_plan_and_checkpoint` (tier ≥ T1). T0 took the fast-path and never reaches here.

Display to the user:
- Plan summary (scope + count of components + count of backend tasks + test scenarios).
- Path to the full plan: `.noxa/<slug>/plan.md`.
- If `.noxa/<slug>/inputs/ux-directive.md` has a **Reference motion** section, show it word for
  word and ask, in the same question, whether that is the effect they meant. A "no" is a
  **Revise**: re-dispatch the STEP 0.5 Gemini prompt with the user's correction. Gemini runs the
  `video-capture` tool's `clean` on `.noxa/<slug>/artifacts/reference` (deleting the rejected run),
  records the part the user describes into the same folder, and rewrites the **Reference motion**
  section. Then Bryl re-plans and the checkpoint shows the new section.

Ask via `AskUserQuestion`:
- Question: "Approve plan and proceed with execution?"
- Options:
  - **Approve** — continue to Phase 2
  - **Revise** — describe what to change; re-spawn Bryl with revision notes
  - **Cancel** — halt; .noxa/<slug>/ preserved

If **Revise**:
- Ask: "What would you like changed in the plan?"
- Re-spawn Bryl with: original prompt + revision notes + "Update .noxa/<slug>/plan.md in place."
- Re-display, re-ask.
- After 3 revise cycles, ask: "Continue revising or cancel?"

If **Cancel**:
- Output: "Pipeline cancelled. Artifacts preserved at .noxa/<slug>/."
- Halt.

If **Approve**: continue to STEP 3.

---

## STEP 3 — Wave 1: Build (Jazelei + Omhar, Opus 4.8, parallel, exclusive owners)

Read `.noxa/<slug>/plan.md` and determine work split:
- `has_frontend_work` = true if "Component breakdown" section has any tasks (non-empty list)
- `has_backend_work`  = true if "Backend breakdown"  section has any tasks

Spawn BOTH agents in a SINGLE message (parallel):

~~~
[when has_frontend_work]
Agent({
  description: "Jazelei building <slug>",
  model: "opus",
  prompt: "<read commands/agents/jazelei.md and follow it>

           You are invoked in MODE B (Build) for /noxa-build Phase 2.

           Plan: .noxa/<slug>/plan.md  (read fully)
           UX Directive: .noxa/<slug>/inputs/ux-directive.md  (read it IF it exists — build the simplest interaction model for the target user; its acceptance criteria are yours)
           Your tasks: the 'Component breakdown' section.

           MANDATORY skill order, per component:
             1. Skill('code-reuse-auditor')  BEFORE writing each component
             2. Skill('frontend-design')      BEFORE writing any JSX
             3. Skill('ui-craft')             BEFORE writing any JSX: Design Read, brand
                source, 21st search when available
             4. Write the component
             5. ui-craft audit (its section 5) on the component, then fix what it finds
           After all components are written:
             6. Skill('dead-code-detector')
             7. Skill('file-size-guard')

           Output your Mode B template. Cite the auditor verdict per component.
           Return: paths to files written + Build report (Mode B format)."
})

[when has_backend_work]
Agent({
  description: "Omhar building <slug>",
  model: "opus",
  prompt: "<read commands/agents/omhar.md and follow it>

           You are invoked in MODE B (Build) for /noxa-build Phase 2.

           Plan: .noxa/<slug>/plan.md  (read fully)
           Your tasks: the 'Backend breakdown' section.

           MANDATORY skill order, per file:
             1. Skill('code-reuse-auditor')  BEFORE writing
             2. Write the code
           After all files are written:
             3. Skill('dead-code-detector')
             4. Skill('file-size-guard')

           Output your Mode B template. Cite the auditor verdict per file.
           Return: paths to files written + Build report (Mode B format)."
})
~~~

Pass each builder its contract from `plan.md` (`## Per-agent contracts`) in its spawn prompt — its
`Owns` set, DONE-WHEN, DO-NOT, and REPORT format. A builder must stay within its `Owns` files.

After both return:
- Write `.noxa/<slug>/execution-report.md` consolidating both Build reports (one section per agent).
- Capture `git diff --stat HEAD` and append to the report.
- **Enforce ownership:** invoke `Skill("enforce-ownership")` — it reverts any file a builder changed outside its contract's `Owns` lane (boundary violations + strays), keeps in-lane work, flags overlapping ownership (P1), and records the result in `execution-report.md`. Auto-corrects, then continues to Verify & Fix.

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

This single step **replaces the old Review + Test phases.** Instead of reviewing the diff
and halting on findings, the team detects bugs (static + runtime + visual + functional +
security), **fixes them**, and re-verifies — up to 3 rounds — until the feature is GREEN or
it escalates with a precise report.

Invoke the engine skill in the orchestrator session:

~~~
Skill("verify-and-fix-loop")
~~~

Select review lanes from triage's `review_lanes`: **T1** = light (Franco functional + static only);
**T2** = Gemini · Franco · Custodio (the default below); **T3** = all reviewers with **security
always** (Custodio), plus Manny (scope), Gab (if infra changed), Android (if mobile).

Pass it:
- `slug`  = `<slug>`
- `target` = the files from `git diff --stat HEAD` (this run's Execute output)
- `plan`  = `.noxa/<slug>/plan.md`
- `ux_directive` = `.noxa/<slug>/inputs/ux-directive.md` (pass it IF it exists — enables the clarity / simplicity lane: Franco task-walks the journey as the target persona; GREEN then requires zero P0/P1 confusion points)
- `cap`   = 3

The skill runs the full loop and owns the mechanics (see `skills/verify-and-fix-loop.md`):
1. **Verify** — selected lanes append to `.noxa/<slug>/artifacts/findings.json`:
   - **static** (orchestrator): `tsc --noEmit`, lint, build, `dead-code-detector`, `file-size-guard`.
   - **runtime** (orchestrator starts the dev server; **Gemini + Franco** drive it via
     Playwright MCP): screenshots at 320/768/1440/2560 across initial/loading/empty/error/
     success, plus console errors and failed network requests.
   - **visual** — Gemini (opus) reviews the rendered screenshots.
   - **functional** — Franco (opus) verifies flows + edge cases.
   - **security** — Custodio (opus) if changed files warrant it.
2. **Triage** — Bryl dedupes, sets severity (with SLC escalation), assigns an owner.
3. **Gate** — GREEN when zero P0/P1 remain, static passes, runtime passes (or is flagged
   unavailable), and visual review is clean.
4. **Fix** — if not green, **Jazelei (opus, frontend)** ∥ **Omhar (opus, backend)** run
   Fix Mode passes, update `findings.json`, then the loop re-verifies. Max 3 rounds.

The skill writes `.noxa/<slug>/verify-report.md` and returns a verdict:
`GREEN` | `VETOED` | `KILLED` | `ESCALATE` | `BLOCKED`.

**Runtime availability:** if the app can't be started (no dev server, backend-only, missing
env), the skill skips the runtime + visual lanes, sets `runtime_available: false`, and
continues with QA + security (static/build already gated upstream by the 9-Gate). The report
flags that runtime was not verified. The
orchestrator does NOT need to pre-install Playwright — the runtime lane degrades gracefully.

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

If `.noxa/<slug>/artifacts/reference` holds a motion reference and the run ended GREEN + COMPLETE,
delete it now with the `video-capture` tool's `clean` (the feature it described is built), and say so
in the report. Leave it on any other verdict, so the next run can still compare against it.

Read all artifacts:
- .noxa/<slug>/plan.md
- .noxa/<slug>/execution-report.md
- .noxa/<slug>/verify-report.md  (from the Verify & Fix loop)

Display to the user:

~~~
# /noxa-build: <slug> — Complete

## Outcome
**Verdict:** GREEN ✓ | VETOED ⛔ | KILLED ☠ | ESCALATE ⚠ | BLOCKED ✗   ·   **Verify rounds:** <n>/3
**Runtime verified:** yes | no (<reason>)

## What was built
- Files changed: <count>  ·  Lines: +<add>/-<del>
- Frontend: <component count>  ·  Backend: <route/handler count>

## What the team auto-fixed
[from verify-report.md "What was fixed" — each F-id, location, what was wrong, fix applied]

## Still needs you (ESCALATE only)
[remaining P0/P1 with file:line + suggested fix + what was tried each round]

## Security governance (VETOED / KILLED only)
[VETOED] Custodio vetoed a ship-blocking security issue — <finding + file:line>. Bryl's
recommendation: <…>. Ship is blocked pending your decision (fix / accept-risk override / cancel).
[KILLED] The approach is unsafe by design — <killing finding + rationale>. Re-run /noxa-build
with a revised approach (suggested direction in verify-report.md).

## Phase artifacts (committed to .noxa/<slug>/)
- plan.md             — Bryl's approved plan
- execution-report.md — Build report
- verify-report.md    — Verify & Fix loop result (detect → fix → re-verify)

## SLC verdict
| Pillar    | Status | Notes                              |
|-----------|--------|------------------------------------|
| Simple    | OK/WARN/FAIL | <scope match vs plan.md>     |
| Lovable   | OK/WARN/FAIL | <visual review result from the loop>  |
| Complete  | OK/WARN/FAIL | <all states covered + runtime passing>  |

## Suggested next step
- GREEN:    review the diff, then commit + ship
- VETOED:   resolve the security veto (fix it, override with rationale, or cancel), then re-run /noxa-verify <slug>
- KILLED:   the approach was rejected as unsafe — re-run /noxa-build with the revised approach in verify-report.md
- ESCALATE: address the remaining P0/P1 items, then re-run /noxa-verify <slug>
- BLOCKED:  see verify-report.md — the app couldn't be built/run
~~~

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

---

## Failure handling

| Failure | Behavior | User sees |
|---|---|---|
| Bryl can't produce plan.md | Halt at Phase 1 | Bryl's error + raw context |
| User chooses REVISE 3 times | Pause at Step 2 | "Continue or cancel?" |
| file-size-guard BLOCK unresolved | Halt at Phase 2 | execution-report + blocked file path |
| 9-Gate fails after 3 rounds (Wave 1) | **BLOCKED** before Wave 2 | gate-report.md: failing gate + what was tried |
| Verify loop finds P0/P1 bugs | **Auto-fixed and re-verified** (up to 3 rounds) | GREEN report; no manual action needed |
| Custodio vetoes a security issue (Wave 2) | **VETOED** — loop pauses for your sign-off | verify-report.md: vetoed finding + Bryl's recommendation; choose fix / override / cancel |
| Approach unsafe by design (Wave 2) | **KILLED** — loop halts, no fix attempted | verify-report.md: killing finding + rationale + suggested re-plan direction |
| Bugs unfixable after 3 rounds | ESCALATE at Phase 3 | verify-report.md: remaining items + what was tried |
| App can't be built/run | BLOCKED (or runtime lane skipped) | verify-report.md: blocker / "runtime not verified" |
| Completion Mandate can't finish cleanly | **BLOCKED** at the mandate | mandate-report.md: the cleanup that couldn't be made safe |

Phase 3 (Verify & Fix) **auto-fixes** what it finds and only hands the user a feature that
is GREEN — or an ESCALATE report with a precise, attempted-fix history when a bug resists 3
rounds. The one thing it will **not** silently auto-patch is a Custodio **veto/kill**: a serious
ship-blocking security issue pauses for your sign-off (VETOED) and an unsafe-by-design approach
halts for a re-plan (KILLED). Phases 1–2 still halt on hard blockers and produce clear artifacts.
