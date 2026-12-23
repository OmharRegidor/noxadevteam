---
description: Plan -> Execute -> Verify & Fix a feature end-to-end with Noxa's Dev Team (auto-fixes bugs before handing to you)
allowed-tools: Agent, Read, Edit, Write, Grep, Glob, AskUserQuestion, Bash(git:*), Bash(ls:*), Bash(mkdir:*), Bash(npx:*), Bash(npm:*), Bash(tsc:*), Bash(python3:*), Bash(open:*), Bash(xdg-open:*), Bash(start:*), mcp__playwright__*, mcp__plugin_playwright_playwright__*, WebFetch, mcp__21st__*, mcp__plugin_21st_21st__*, WebSearch, Bash(strix:*), Bash(docker:*), Bash(graphify:*), mcp__graphify__*, mcp__context7__*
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
- STEP 0.1 Grill (`grill-me`, you as Bryl) — ask the user until the feature is clear; writes brief.md (pre-phase)
- STEP 0.25 Triage (`triage-tiers`) — score → tier T0–T3; right-sizes the run (pre-phase)
- STEP 0.5 UX Discovery (Gemini) — UI-facing only; writes ux-directive.md (pre-phase)
- STEP 0.6 Wave 0 PRD (`write-prd`, Manny) — T3 only; writes prd.md (pre-phase)
- STEP 0.75 Pressure-test (`predict-pressure-test`) — pre-plan GO/CAUTION/STOP gate (non-trivial features)
- STEP 1 → **PHASE 1** Plan (Bryl)
- STEP 2 Plan checkpoint  — gate, not a phase; the user approves the plan page (`plan-page`)
- STEP 2.3 Fonts and colours (Gemini, Mode F, researched in parallel with STEP 1) — screens only; the user picks from at least 3 ranked font pairs and 3 palettes → look.md
- STEP 2.5 Mockup (Gemini, Mode E) + its checkpoint — screens only; the user approves the look before any code
- ---- **Build lock** (`hands-off-build`): from here to the final report, nobody asks the user anything ----
- STEP 2.9 Tests first (`test-first`, Franco) — T1+; TDD: failing tests for every planned behaviour, written before any app code
- STEP 3 → **PHASE 2 / Wave 1** Build — exclusive owners, enforced (Jazelei + Omhar); builders make the failing tests pass
- STEP 3.2 Unit tests (`unit-tests` + `test-first` section 5, Franco) — T1+; every test-first test green, plus tests for logic no test covered, before the gate
- STEP 3.5 → **Wave 1: 9-Gate** (`nine-gate-quality`: fmt·lint·tsc·unit·intg·build·e2e; T1+; PASS/BLOCKED)
- STEP 4 → **PHASE 3 / Wave 2** Verify & Fix loop (`verify-and-fix-loop` skill: detect → fix → re-verify, max 3 rounds)
- STEP 4.5 → **Completion Mandate** (`completion-mandate`: simplify·code-review·reuse·dead-code·re-gate·Diwa-learning; BLOCKING; T1+; GREEN only)
- STEP 5 Final Report (+ Persistence: memory/ADR + session.md) — post-phase

The old "Review" (Phase 3) and "Test" (Phase 4) stages are now subsumed by the Verify &
Fix loop: it runs the same review lanes (Custodio/Franco/Gemini) AND drives the app at
runtime AND **fixes** what it finds, instead of halting and dumping reports.

**Hands-off.** Invoke `Skill("hands-off-build")` at the start and follow it. Every question is
asked in STEPS 0.1 to 2.5 (the ask window). After the user approves the mockup (or the plan, with
no screens), the build lock starts: STEPS 3 to 5 never call `AskUserQuestion`, and the next thing
the user reads is the final report. Franco checks each of the user's goals on video
(`goal-check`) so the result matches what was asked.

**Goal lock.** When the build lock starts, write `.noxa/<slug>/goal-lock.json` with the Write
tool (`goal-and-loop`, "Goal lock"): one entry per goal in `goals.md`, each `not done`,
`maxAttempts` 5. While any goal is `not done`, the plugin's Stop hook does not let the run end.

---

## STEP 0 — Initialize

0. **A saved review is built with `/noxa-extend`.** If `$ARGUMENTS` starts with a folder under
   `.noxa/` that holds `inputs/review.md`, say "A review is built with /noxadevteam:noxa-extend
   <that folder>." and stop.
   **Resume an approved plan.** If `$ARGUMENTS` is the name of a folder under `.noxa/` that holds
   an `approved.md` (written by `/noxadevteam:plan`, or by an earlier run's checkpoints):
   - If its `Pipeline:` line says `noxa-extend`, say "This plan was made for /noxadevteam:noxa-extend. Run
     /noxadevteam:noxa-extend <slug> instead." and stop.
   - Otherwise do not ask: typing the slug is the yes. Say "Building from the plan approved on
     <date>." Use that folder as `<slug>` and read its `inputs/brief.md`, `inputs/triage.md`,
     `plan.md` and `goals.md`. If `approved.md` has a `Mockup approved` or `Mockup: none` line,
     start the build lock and go straight to STEP 2.9. Otherwise, with no `Look chosen` or `Look:`
     line, go to STEP 2.3 (the fonts and colours were never chosen); else go to STEP 2.5.
1. Create directories:
   - `mkdir -p .noxa/<slug>/inputs`
   - `mkdir -p .noxa/<slug>/artifacts`
   - Make sure the project's `.gitignore` ignores run artifacts. If it has no `.noxa/*/artifacts/` line (and no `.noxa/*/goal-lock.json` line),
     append one (create the file if needed). Recordings and screenshots must never be committed.
     Add a `.playwright-mcp/` line too, the browser tool's own output folder, plus `graphify-out/`
     (the code graph) and `strix_runs/` (attack-test runs).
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
   `.noxa/memory/design-system.md`, when it exists, holds the exact look (sizes, depth, choices).
5. **Build the code graph** (`codebase-graph`). If `graphify --version` works, run
   `graphify update .` when `graphify-out/graph.json` exists, else `graphify extract . --code-only`
   (local, no model, nothing leaves the machine). Every agent can then ask it how the code fits
   together. Not installed: note `graph: not available` and continue; never install it.

---

## STEP 0.1 — Grill (Bryl's questions, asked by you)

Before sizing or planning anything, make sure the team knows what the user wants. Subagents
cannot ask the user, so YOU run this step as Bryl: read the "Grill Mode" section of
`commands/agents/bryl.md`, then invoke `Skill("grill-me")` and follow it until the user answers
**Yes, that's it**.

- Give it `$ARGUMENTS`, `.noxa/<slug>/inputs/feature.md` and `.noxa/memory/codebase-map.md`.
  Facts come from the code and the map, never from the user.
- It writes `.noxa/<slug>/inputs/brief.md`. Every later step reads it. For anything with
  screens it also runs the design interview and writes `.noxa/<slug>/inputs/design-brief.md`.
- **Design directions.** When the design interview ends with "show me 3 directions", dispatch
  Gemini: "<read commands/agents/gemini.md and follow it> Invoke Skill('design-directions') and
  build .noxa/<slug>/directions.html from inputs/brief.md and inputs/design-brief.md. Do not
  ask the user anything. Return the page path, the 3 directions in one line each, and your
  recommendation." Then show the page and ask as that skill's section 3 says, and write the pick
  under `## Direction` in `design-brief.md`. This is still the grill: the "Here's what I
  understood" check comes after the pick.
- A small, clear request skips the rounds and goes straight to the "Here's what I understood" check.
- If the user picks **Stop here**, halt: "Stopped after the questions. Your answers are saved in
  .noxa/<slug>/inputs/brief.md."
- **`NEEDS ANSWER` before the build lock** (STEPS 0.25 to 2.5): collect every open question,
  ask them together (up to 4 per `AskUserQuestion`, recommended answer first), add the answers
  to the Decisions table in `brief.md`, then re-dispatch that agent with the answers.
- **After the build lock** (STEP 3 on): never ask. An agent returns `DECIDED` lines; if one still
  returns `NEEDS ANSWER`, decide it yourself as Bryl in the `hands-off-build` order. Log every
  call in `.noxa/<slug>/calls-made.md`.

---

## STEP 0.25 — Triage (triage-tiers)

Right-size the run before investing in it. Invoke `Skill("triage-tiers")` with the confirmed
feature (`brief.md`'s Summary and Decisions) and `.noxa/memory/codebase-map.md`. It writes `.noxa/<slug>/inputs/triage.md` with the
**tier** (T0/T1/T2/T3) and the derived flags `run_ux`, `run_pressure_test`,
`run_plan_and_checkpoint`, plus the `builders` and `review_lanes` for this run.

Print one banner line and proceed (auto-pick + override):
`🧭 Triage: <tier> (<name>) — <n files · domains · risk> → proceeding. Reply 'tier T<n>' to override.`
If the user replies `tier T<n>` before the next gate, update `triage.md` and recompute the flags.

The tier governs the rest of the pipeline:
- **T0 (solo) → fast-path.** Skip STEP 0.5–4. Dispatch ONE specialist for the dominant domain
  (frontend → Jazelei, backend → Omhar, otherwise Bryl) to implement the change inline against
  `feature.md` and `brief.md`. Then run a static check (`tsc --noEmit` / lint / build if the repo has them),
  then dispatch Custodio for his **Quick security check** (`commands/agents/custodio.md`) on the
  changed files. A finding goes back to the same specialist to fix the safe way, and Custodio
  re-checks, up to 2 rounds; anything still open is listed in the report. Show
  `git diff --stat HEAD`, and go to STEP 5. No checkpoint.
- **T1/T2/T3** continue below, with each optional step gated by the triage flags.

---

## STEP 0.5 — UX Discovery (Gemini, latest Opus) — UI-facing features only

The target-user-first discipline, run before planning, **only when the feature involves
user-facing UI**.

0. **Gate on tier.** Skip this entire step unless `run_ux` is true (tier ≥ T1 and UI-facing). T0 never reaches here.

1. **Gate on UI-facing work.** Decide `is_ui_facing` from `$ARGUMENTS` and `brief.md`:
   - UI-facing if it mentions a page / screen / component / form / flow / dashboard / view /
     modal / "UI" / "user-facing", or is plainly something an end user interacts with.
   - Backend-only if it's a migration, cron job, internal API/script, data pipeline, or infra
     with no user-facing surface.
   - If clearly backend-only → **skip this step** and go to STEP 1.
   - If `brief.md` settles it, use that. If still ambiguous → ask once via `AskUserQuestion`: "Does this feature have a user-facing UI?
     (If yes, I'll define the target user first.)"

2. **Run the target-user intake (orchestrator-driven).** Subagents can't prompt the user, so
   YOU (the orchestrator) ask Gemini's structured intake via `AskUserQuestion`. First read the
   "Target user" section of `brief.md` and **skip every field the grilling already settled** (an answer
   marked `assumed` counts as settled: the user accepted the recommendation); ask
   only the rest, asking again for any the user leaves blank (never guess the user):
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

           Target-user profile (the five fields, from brief.md and the sub-step 2 intake — paste their values here):
           <persona · job-to-be-done · usage context · tech proficiency · accessibility/constraints>

           Feature: <$ARGUMENTS>
           Brief: .noxa/<slug>/inputs/brief.md  (the user's confirmed answers; build on them, never contradict them)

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
           Feature: <$ARGUMENTS>.  Inputs: .noxa/<slug>/inputs/feature.md, brief.md, ux-directive.md (if it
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
1. Draft a 3–6 line **proposed approach** from `feature.md` + `brief.md` + `.noxa/memory/codebase-map.md`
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

## STEP 1 — Plan (Bryl, latest Opus), with Gemini's font and colour research alongside

When the feature has screens (`run_ux`) and `brief.md` does not fix both the fonts and the
colours, spawn Gemini (Mode F) **in the same message** as Bryl, so the research runs while Bryl
plans:

~~~
Agent({
  description: "Gemini fonts and colours for <slug>",
  model: "opus",
  prompt: "<read commands/agents/gemini.md and follow it>

           You are invoked in MODE F — FONTS AND COLOURS for /noxa-build, in parallel with the plan.
           Brief: .noxa/<slug>/inputs/brief.md · UX Directive: .noxa/<slug>/inputs/ux-directive.md (IF it exists)
           Project look: .noxa/memory/codebase-map.md (IF it exists)
           Invoke Skill('font-and-palette') and follow it: research, at least 3 font pairs and
           3 palettes, scored and ranked, and the page at .noxa/<slug>/look/index.html.
           Do not ask the user anything. Return your Mode F report."
})
~~~

Spawn Bryl as a subagent:

~~~
Agent({
  description: "Bryl planning <slug>",
  model: "opus",
  prompt: "<read commands/agents/bryl.md and follow it>

           You are invoked in PLANNING MODE for /noxa-build Phase 1.

           Feature: <$ARGUMENTS>
           Inputs:  .noxa/<slug>/inputs/feature.md  (read it)
                    .noxa/<slug>/inputs/brief.md  (read it — the user's confirmed answers from the grill. Plan to its decisions; never re-decide one. If the plan needs an answer it does not have, return NEEDS ANSWER instead of guessing.)
                    .noxa/memory/codebase-map.md  (read it IF it exists — the durable project map: stack, reusable components, design tokens, conventions, critical flows. Plan around what already exists; prefer reuse over net-new.)
                    .noxa/<slug>/inputs/pressure-test.md  (read it IF it exists — the pre-plan panel verdict. Every 'must-address constraint' is a REQUIREMENT your plan must visibly satisfy; show how each is handled.)
                    .noxa/<slug>/inputs/ux-directive.md  (read it IF it exists — the locked target user + journey to plan around; fold it into scope and the User Flow)
                    .noxa/<slug>/inputs/prd.md  (read it IF it exists — the T3 product spec: stories, acceptance criteria, scope, diagrams. Align scope with it; reference its diagrams instead of duplicating.)

           Follow your Planning Mode procedure EXACTLY:
             1. Read .noxa/<slug>/inputs/feature.md
             2. Run pre-flight (git ls-files, package.json, sample files)
             3. Invoke Skill('react-best-practices') and Skill('typescript-best-practices')
             4. Produce .noxa/<slug>/plan.md per the exact skeleton in your persona
             5. Write .noxa/<slug>/goals.md (Skill('goal-check') section 1)
             6. Run your Builder pre-mortem
             7. Invoke Skill('plan-page') and write .noxa/<slug>/plan.html from plan.md

           Return: paths to plan.md, goals.md and plan.html + a 5-line summary + every
           NEEDS ANSWER line from the pre-mortem, all at once."
})
~~~

For `tier ≥ T1`, Bryl also invokes `Skill("contract-authoring")` so `plan.md` ends with a
`## Per-agent contracts` section (one disjoint-ownership contract per builder). The Execute step
hands each builder its contract.

Read `.noxa/<slug>/plan.md` and `goals.md` after Bryl returns. If Bryl returned `NEEDS ANSWER`
lines, ask them all now, as in STEP 0.1, then re-spawn Bryl with the answers to update `plan.md`,
`goals.md` and `plan.html` before the checkpoint. The user should never see a plan that still has
open questions.

---

## STEP 2 — Plan checkpoint

**Gate:** run only if `run_plan_and_checkpoint` (tier ≥ T1). T0 took the fast-path and never reaches here.

Display to the user:
- **The plan page.** Open `.noxa/<slug>/plan.html` in the user's browser and, when the Artifact
  tool is available, publish it as a private claude.ai link, as the `plan-page` skill's
  "Showing it to the user" section says. Give the link or the path.
- The 6-part checkpoint summary from `plain-language-brief` (mode 3): what we build, what we do
  not, the counts, the biggest risk and its fix, what saying yes costs (from the page), and the path.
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
  - **Approve** — continue to STEP 2.3 (fonts and colours), or STEP 2.9 when there are no screens
  - **Revise** — describe what to change; re-spawn Bryl with revision notes
  - **Cancel** — halt; .noxa/<slug>/ preserved

If **Revise**:
- Ask: "What would you like changed in the plan?"
- Re-spawn Bryl with: original prompt + revision notes + "Update .noxa/<slug>/plan.md in place, then rebuild plan.html."
- Re-display (re-open the page, republish the same link), re-ask.
- After 3 revise cycles, ask: "Continue revising or cancel?"

If **Cancel**:
- Output: "Pipeline cancelled. Artifacts preserved at .noxa/<slug>/."
- Halt.

If **Approve**: write `.noxa/<slug>/approved.md` with two lines, `Pipeline: noxa-build` and
`Plan approved: <date>`. Continue to STEP 2.3.

---

## STEP 2.3 — Fonts and colours: the user picks (Gemini, Mode F)

The user chooses the project's fonts and colours from ranked options. **Gate:** run only when the
plan has screens and Gemini's research ran (brief.md did not fix both fonts and colours). Otherwise append `Look: none (no screens, or brand look fixed)` to `approved.md` and go to STEP 2.5.

1. Gemini started the research in parallel with the plan (STEP 1). Wait for its report. If
   it was not started (a resume, or the plan changed to add screens), dispatch it now with the
   same prompt.
2. **Show it:** open `.noxa/<slug>/look/index.html` in the user's browser and, when the Artifact
   tool is available, publish it as a private claude.ai link. Show Gemini's ranked lists and
   the category note.
3. Ask the two questions from `font-and-palette` section 5 in one `AskUserQuestion` call
   ("Which font pair?" and "Which colours?", #1 of each marked Recommended).
4. A mix or a change request goes back to Gemini (Mode F) with the user's words; show the
   updated page and ask again. After 3 rounds, ask: "Pick from these, or keep revising?"
5. Send the pick to Gemini to write `.noxa/<slug>/look.md` (skill section 6), add it to
   `brief.md`'s Decisions table, and append `Look chosen: <date>` to `approved.md`.
   Continue to STEP 2.5.

---

## STEP 2.5 — Mockup (Gemini, Mode E) and its checkpoint

The user sees the screens before any code is written. **Gate:** run only if the approved plan's
"Component breakdown" has tasks. With no screens to build, append `Mockup: none (no screens)` to
`approved.md` and go to STEP 2.9.

1. **Dispatch Gemini:**
~~~
Agent({
  description: "Gemini mockup for <slug>",
  model: "opus",
  prompt: "<read commands/agents/gemini.md and follow it>

           You are invoked in MODE E — MOCKUP for /noxa-build, before any code is written.

           Plan:         .noxa/<slug>/plan.md  (approved by the user)
           Brief:        .noxa/<slug>/inputs/brief.md
           UX Directive: .noxa/<slug>/inputs/ux-directive.md  (read it IF it exists)
           Look:         .noxa/<slug>/look.md  (read it IF it exists — the fonts and colours the user chose; use them exactly)
           Project look: .noxa/memory/codebase-map.md  (read it IF it exists — design tokens + components)
           Design memory: .noxa/memory/design-system.md  (read it IF it exists: exact sizes, depth style, past choices; match them)

           One design, unless brief.md says the user wants options. Write
           .noxa/<slug>/mockup/index.html, check it at 1280 and 390, delete your screenshots,
           and return your Mode E report. Do not ask the user anything."
})
~~~
2. **Show it:** open `.noxa/<slug>/mockup/index.html` in the user's browser and, when the Artifact
   tool is available, publish it as a private claude.ai link (same steps as the plan page). Show
   Gemini's list of screens and states.
3. Ask via `AskUserQuestion`:
   - Question: "Approve this look and start building?"
   - Options:
     - **Approve** — continue to STEP 3
     - **Revise** — say what to change
     - **Cancel** — halt; .noxa/<slug>/ preserved

If **Revise**:
- Ask: "What would you like changed in the mockup?"
- Re-dispatch Gemini (Mode E) with the notes and "Update .noxa/<slug>/mockup/index.html in place."
- If Gemini returns `PLAN CHANGE`, the note changes what gets built: re-spawn Bryl to update
  `plan.md` and `plan.html` first, then run the STEP 2 checkpoint again (show the page, ask, and on
  Approve update the date in `approved.md`). Then send the note back to Gemini.
- Re-display (re-open, republish the same link), re-ask.
- After 3 revise cycles, ask: "Continue revising or cancel?"

If **Cancel**: same as STEP 2.

If **Approve**: append `Mockup approved: <date>` to `.noxa/<slug>/approved.md`. Start the build
lock: say "Building now. I won't ask you anything until it's done. You'll get the result and a
list of the calls we made." Continue to STEP 2.9. (With no screens, say it when the plan is approved.)

---

## STEP 2.9 — Tests first (Franco, TDD, T1+)

The first step of the build lock, before any app code. **Skip on T0**, when the plan's
`## Tests first` says `N/A`, or when there is no test runner and the plan did not approve one
(one `DECIDED` line in `calls-made.md`; STEP 3.2 then writes tests after the build).

~~~
Agent({
  description: "Franco tests first for <slug>",
  model: "opus",
  prompt: "<read commands/agents/franco.md and follow it>

           Invoke Skill('test-first') and run its section 3 (red). Plan: .noxa/<slug>/plan.md
           (its '## Tests first' lines, the contracts' Types & signatures, Test scenarios).
           Goals: .noxa/<slug>/goals.md. Write one failing test per T line, run the suite, make
           sure each new test fails for the right reason and every old test still passes. Do
           not write or change app code. Write .noxa/<slug>/tests-first.md. Build lock: never
           ask the user; list each call as DECIDED. Return the tests-first table."
})
~~~

Add Franco's `DECIDED` lines to `calls-made.md`. Then continue to STEP 3, giving each
builder `tests-first.md` and the test files it owns.

---

## STEP 3 — Wave 1: Build (Jazelei + Omhar, latest Opus, parallel, exclusive owners)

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
           Look: .noxa/<slug>/look.md  (read it IF it exists — the fonts and colours the user chose. Make them the project's design tokens; load the fonts as its Load line says. No other fonts or colours.)
           Design memory: .noxa/memory/design-system.md  (read it IF it exists: use its exact component sizes, radius, depth and density)
           Mockup: .noxa/<slug>/mockup/index.html  (read it IF it exists — the look the user approved. Match its layout, order, hierarchy and states with real components and real data. Its content is sample content, not data to copy.)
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

           Public website: also follow Skill('search-visibility') sections 1, 2 and 4, and the
           plan's 'Search visibility' section, on every public page.

           Tests first: .noxa/<slug>/tests-first.md (read it IF it exists). Follow
           Skill('test-first') section 4: make your failing tests pass one at a time with the
           smallest code, run the whole suite each time, then refactor with it green. Never
           edit, skip or delete a test; a test you think is wrong is a TEST DISPUTE line in
           your report. Report each T line you own as green or still red.
           Build lock: follow Skill('hands-off-build') section 2. Never ask the user; decide in
           its order and list each call as DECIDED. A missing key: build behind a named placeholder.
           Goals: .noxa/<slug>/goals.md (Franco checks each on video after you; build so each
           'Pass when' is visible on screen with the labels it names).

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

           Public website: also build the server side of Skill('search-visibility'): status
           codes, redirects, sitemap.xml, robots.txt, and the IndexNow ping.

           Tests first: .noxa/<slug>/tests-first.md (read it IF it exists). Follow
           Skill('test-first') section 4: make your failing tests pass one at a time with the
           smallest code, run the whole suite each time, then refactor with it green. Never
           edit, skip or delete a test; a test you think is wrong is a TEST DISPUTE line in
           your report. Report each T line you own as green or still red.
           Build lock: follow Skill('hands-off-build') section 2. Never ask the user; decide in
           its order and list each call as DECIDED. A missing key: build behind a named placeholder.
           Goals: .noxa/<slug>/goals.md (each goal must work end to end through your server code).

           Output your Mode B template. Cite the auditor verdict per file.
           Return: paths to files written + Build report (Mode B format)."
})
~~~

Pass each builder its contract from `plan.md` (`## Per-agent contracts`) in its spawn prompt — its
`Owns` set, DONE-WHEN, DO-NOT, and REPORT format. A builder must stay within its `Owns` files.

After both return:
- Write `.noxa/<slug>/execution-report.md` consolidating both Build reports (one section per agent).
- Copy every `DECIDED` line from both reports into `.noxa/<slug>/calls-made.md`.
- Capture `git diff --stat HEAD` and append to the report.
- **Enforce ownership:** invoke `Skill("enforce-ownership")` — it reverts any file a builder changed outside its contract's `Owns` lane (boundary violations + strays), keeps in-lane work, flags overlapping ownership (P1), and records the result in `execution-report.md`. Auto-corrects, then continues to Verify & Fix.

**Halt condition:** if any agent returned a `file-size-guard` BLOCK that wasn't resolved -> display the report and halt before Phase 3.

---

## STEP 3.2 — Unit tests (Franco, T1+)

Before the quality gate runs, make sure the new logic has unit tests. **Skip on T0.**

~~~
Agent({
  description: "Franco unit tests for <slug>",
  model: "opus",
  prompt: "<read commands/agents/franco.md and follow it>

           If .noxa/<slug>/tests-first.md exists, first follow Skill('test-first') section 5:
           run the suite, every T line must be green, settle each TEST DISPUTE, and list any T
           line still red as a P1 for its owner. Then invoke Skill('unit-tests') and write unit
           tests for the new or changed logic in this run's files (git diff --stat HEAD) that
           no T line covers. Plan: .noxa/<slug>/plan.md (its Test
           scenarios, including the Unit line). Use the project's runner; if it has none and
           the plan did not approve one, follow Skill('unit-tests') section 1 (DECIDED, never
           ask). Do not change app code: a test that shows a real bug is a finding for its
           owner. Return your Unit tests report."
})
~~~

Add the report to `.noxa/<slug>/execution-report.md` and its `DECIDED` lines to `calls-made.md`.
A bug Franco found goes to its owner (Jazelei or Omhar) to fix before STEP 3.5.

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

Select review lanes from triage's `review_lanes`: **T1** = light (Franco functional + static + Custodio's Quick security check);
**T2** = Gemini · Franco · Custodio (the default below); **T3** = all reviewers with **security
always** (Custodio), plus Manny (scope), Gab (if infra changed), Android (if mobile).
**When an approved mockup exists, add Gemini's visual lane on every tier**, at least for the
mockup comparison.

Pass it:
- `slug`  = `<slug>`
- `target` = the files from `git diff --stat HEAD` (this run's Execute output)
- `plan`  = `.noxa/<slug>/plan.md`
- `ux_directive` = `.noxa/<slug>/inputs/ux-directive.md` (pass it IF it exists — enables the clarity / simplicity lane: Franco task-walks the journey as the target persona; GREEN then requires zero P0/P1 confusion points)
- `mockup` = `.noxa/<slug>/mockup/index.html` (pass it IF it exists — Gemini's visual lane compares the built screens with the approved mockup)
- `goals` = `.noxa/<slug>/goals.md` (pass it IF it exists — Franco acts out each goal on video; GREEN needs every goal done)
- `cap`   = 3

The skill runs the full loop and owns the mechanics (see `skills/verify-and-fix-loop.md`):
1. **Verify** — selected lanes append to `.noxa/<slug>/artifacts/findings.json`:
   - **static** (orchestrator): `tsc --noEmit`, lint, build, `dead-code-detector`, `file-size-guard`.
   - **runtime** (orchestrator starts the dev server; **Gemini + Franco** drive it via
     Playwright MCP): screenshots at 320/768/1440/2560 across initial/loading/empty/error/
     success, plus console errors and failed network requests.
   - **visual** — Gemini (opus) reviews the rendered screenshots.
   - **functional** — Franco (opus) verifies flows + edge cases.
   - **security** — Custodio (opus) on every run: Quick security check on T1, full review on T2+.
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
won't build) — plus two **Wave 2 governance** exits: **VETOED** (a serious ship-blocking
security issue the team could not fix the safe way in 3 rounds; the loop never pauses for it, the
final report asks) and **KILLED** (the approach is unsafe by design → the loop halted for a
re-plan, no fix attempted).

**Goal lock after the loop.** Copy Franco's goal table into `.noxa/<slug>/goal-lock.json`
(`done`, `not done` or `waiting on you`). If a goal is still `not done`, do not write the final
report: run `Skill("verify-and-fix-loop")` again on the open goals (cap 1), update the lock, and
repeat. The Stop hook enforces this. The report comes when every goal is `done` or `waiting on
you`, or when the lock's attempts run out (then "Still needs you" lists each open goal, what
blocks it, and the `/goal` line).

---

**Claude Security inside the build.** When the user's original request (`$ARGUMENTS`) accepts
that the Claude Security scan may take a long time and use a lot of tokens, run
`Skill("final-security-scan")` here, after the loop and before the mandate, so its findings are
fixed in this run. Otherwise it runs after the final report (STEP 5.1).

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
- .noxa/<slug>/plan.md and goals.md
- .noxa/<slug>/calls-made.md
- .noxa/<slug>/execution-report.md
- .noxa/<slug>/verify-report.md  (from the Verify & Fix loop)

Display to the user (the goals and the calls come first, as `hands-off-build` section 3 says):

~~~
# /noxa-build: <slug> — Complete

## Your goals
G1 <goal>: done | not done | waiting on you (<what to add>). <what the video showed, 1 line>
(or: "Goals not checked on video: <reason>")

## Calls we made for you
- <question>: <what we chose> (<why>). To change it: <how>
(or: "None")

## Outcome
**Verdict:** GREEN ✓ | VETOED ⛔ | KILLED ☠ | ESCALATE ⚠ | BLOCKED ✗   ·   **Verify rounds:** <n>/3
**Runtime verified:** yes | no (<reason>)

## What was built
- Files changed: <count>  ·  Lines: +<add>/-<del>
- Frontend: <component count>  ·  Backend: <route/handler count>
- Tests first: <n> written before the code, <n> green · <n> added after · disputes: <n>  (or: skipped, <why>)

## What the team auto-fixed
[from verify-report.md "What was fixed" — each F-id, location, what was wrong, fix applied]

## Still needs you (ESCALATE, or the goal lock ran out)
[remaining P0/P1 with file:line + suggested fix + what was tried each round]
[To let Claude keep fixing until it is done: the ready `/goal` line from the `goal-and-loop`
 skill, in a fenced block, for the user to paste. Never start it yourself.]

## Security governance (VETOED / KILLED only)
[VETOED] A ship-blocking security issue the team could not fix the safe way in 3 rounds:
<finding + file:line>, what was tried, Bryl's recommendation. Ship is blocked until you choose:
another fix, accept the risk in writing, or drop that part.
[KILLED] The approach is unsafe by design — <killing finding + rationale>. Re-run /noxa-build
with a revised approach (suggested direction in verify-report.md).

## Phase artifacts (committed to .noxa/<slug>/)
- inputs/brief.md     — what you told Bryl in the grill, confirmed
- plan.md             — Bryl's approved plan (plan.html is the page you approved)
- goals.md            — your goals; the e2e spec goals-<slug>.spec.ts re-checks them on every future run
- calls-made.md       : every call the team made without asking you
- look.md             — the fonts and colours you picked (look/index.html has every option and look/research.md the research)
- mockup/index.html   — the look you approved (when the feature has screens)
- execution-report.md — Build report
- verify-report.md    — Verify & Fix loop result (detect → fix → re-verify)

## SLC verdict
| Pillar    | Status | Notes                              |
|-----------|--------|------------------------------------|
| Simple    | OK/WARN/FAIL | <scope match vs plan.md>     |
| Lovable   | OK/WARN/FAIL | <visual review result from the loop>  |
| Complete  | OK/WARN/FAIL | <all states covered + runtime passing>  |

## Suggested next step
- GREEN:    review the diff, then type `/ship` to send it (the ready line from `goal-and-loop`, "`/ship` and `/steward`")  (want a narrated demo for the client? /noxadevteam:demo-video <url>)
- VETOED:   resolve the security veto (fix it, override with rationale, or cancel), then re-run /noxa-verify <slug>
- KILLED:   the approach was rejected as unsafe — re-run /noxa-build with the revised approach in verify-report.md
- ESCALATE: address the remaining P0/P1 items, then re-run /noxa-verify <slug>
- BLOCKED:  see verify-report.md — the app couldn't be built/run
~~~

### STEP 5.1 — Final security scan (Claude Security)

Invoke `Skill("final-security-scan")` and follow it, on every verdict except `BLOCKED` and
`KILLED` (T0 included). It runs Anthropic's Claude Security plugin in this session: a scoped
"Scan codebase" over the whole repository, at the tier's effort. The plugin asks the user one fixed question
about time and tokens before it starts (skipped only when the user's original request already
accepted that cost; then this scan already ran after STEP 4). CRITICAL and HIGH findings are fixed
the safe way without asking, re-gated and confirmed by Custodio; the result is added to the
report under "Final security scan". Plugin or Workflow tool missing: say
`claude-security: not run (<why>)` with the setup line, and finish.

**On GREEN + COMPLETE, persist the run** (Bryl + Diwa):
1. **Memory + ADR.** Invoke `Skill("noxa-memory")` with `mode=refresh` — folds new components,
   flows, and env vars into `.noxa/memory/codebase-map.md` and appends an **ADR-formatted** entry to
   `.noxa/memory/decisions.md` (the in-repo source of truth for architectural decisions). When the
   run built screens, it also writes or updates `.noxa/memory/design-system.md` from the built code.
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
| User says "Something's off" at the end of the grill | Another round of questions on that part | The corrected "Here's what I understood" |
| User chooses REVISE 3 times | Pause at Step 2 | "Continue or cancel?" |
| User chooses REVISE on the mockup 3 times | Pause at Step 2.5 | "Continue or cancel?" |
| file-size-guard BLOCK unresolved | Halt at Phase 2 | execution-report + blocked file path |
| 9-Gate fails after 3 rounds (Wave 1) | **BLOCKED** before Wave 2 | gate-report.md: failing gate + what was tried |
| Verify loop finds P0/P1 bugs | **Auto-fixed and re-verified** (up to 3 rounds) | GREEN report; no manual action needed |
| Custodio vetoes a security issue (Wave 2) | Fixed the safe way inside the loop, no pause; **VETOED** only if still open after 3 rounds | Final report: the finding, what was tried, Bryl's recommendation; choose another fix / accept the risk / drop that part |
| A goal fails on video | P1 `goal` finding (P0 for G1), fixed and re-checked in the loop | Final report: each goal done / not done |
| An open question during the build | The team decides (`hands-off-build` order) and logs it | Final report: "Calls we made for you" |
| Approach unsafe by design (Wave 2) | **KILLED** — loop halts, no fix attempted | verify-report.md: killing finding + rationale + suggested re-plan direction |
| Bugs unfixable after 3 rounds | ESCALATE at Phase 3 | verify-report.md: remaining items + what was tried |
| App can't be built/run | BLOCKED (or runtime lane skipped) | verify-report.md: blocker / "runtime not verified" |
| Completion Mandate can't finish cleanly | **BLOCKED** at the mandate | mandate-report.md: the cleanup that couldn't be made safe |

Phase 3 (Verify & Fix) **auto-fixes** what it finds and only hands the user a feature that
is GREEN — or an ESCALATE report with a precise, attempted-fix history when a bug resists 3
rounds. It never stops to ask you anything after you approve the mockup. A serious security
issue is fixed the safe way, and only reaches you in the final report if that failed (VETOED);
an unsafe-by-design approach ends the run for a re-plan (KILLED). Phases 1–2 still halt on hard
blockers and produce clear artifacts.
