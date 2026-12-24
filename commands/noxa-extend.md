---
description: Add a new feature to an EXISTING codebase — maps what's there first, enforces strict reuse, and regression-tests existing critical flows
allowed-tools: Agent, Read, Edit, Write, Grep, Glob, AskUserQuestion, Bash(git:*), Bash(ls:*), Bash(mkdir:*), Bash(npx:*), Bash(npm:*), Bash(tsc:*), Bash(python3:*), Bash(open:*), Bash(xdg-open:*), Bash(start:*), mcp__playwright__*, mcp__plugin_playwright_playwright__*, WebFetch, mcp__21st__*, mcp__plugin_21st_21st__*, WebSearch, Bash(strix:*), Bash(docker:*), Bash(graphify:*), mcp__graphify__*, mcp__context7__*
argument-hint: <feature description in quotes>
---

# /noxa-extend — Brownfield feature pipeline

You orchestrate Noxa's Dev Team as Bryl, on an EXISTING codebase. The user's feature request is in `$ARGUMENTS`. The team maps the code first, reuses what exists instead of rebuilding it, and re-tests the critical flows that already work.

If `$ARGUMENTS` is empty, ask via `AskUserQuestion`: "What feature would you like to add to the existing codebase? (one sentence)".

## Slug derivation
`slug` = lowercase, kebab-case version of the feature description, truncated to ~40 chars at a word boundary.
Example: `"Add team invitations to the org settings page"` → `add-team-invitations-to-org-settings`.

**Hands-off.** Invoke `Skill("hands-off-build")` at the start and follow it. Every question is asked in STEPS 0.1 to 4.5. Once the user approves the mockup (or the plan, with no screens), the **build lock** starts: from there to the final report, never call `AskUserQuestion`.

**Goal lock.** When the build lock starts, write `.noxa/<slug>/goal-lock.json` with the Write tool (`goal-and-loop`, "Goal lock"): one entry per goal in `goals.md`, each `not done`, `maxAttempts` 5. While a goal is `not done`, the plugin's Stop hook does not let the run end.

**Tiers.** T0 takes the fast path in the triage step. Steps marked T1+ skip T0.

---

## STEP 0 — Initialize

0. **Resume an approved plan.** If `$ARGUMENTS` is the name of a folder under `.noxa/` that holds
   an `approved.md` (written by `/noxadevteam:plan`, or by an earlier run's checkpoints):
   - If its `Pipeline:` line says `noxa-build`, say "This plan was made for /noxadevteam:noxa-build. Run
     /noxadevteam:noxa-build <slug> instead." and stop.
   - Otherwise do not ask: typing the slug is the yes. Say "Building from the plan approved on
     <date>." Use that folder as `<slug>` and read its `inputs/brief.md`, `inputs/triage.md`,
     `codebase-map.md`, `plan.md` and `goals.md`. If `approved.md` has a `Mockup approved` or
     `Mockup: none` line, start the build lock and go straight to STEP 4.9. Otherwise, with no
     `Look chosen` or `Look:` line, go to STEP 4.3; else go to STEP 4.5.
0b. **Build from a saved review.** If the first word of `$ARGUMENTS` is a folder under `.noxa/`
   that holds `inputs/review.md` and no `approved.md` (a `/noxadevteam` review saved it), do not
   ask whether to use it: typing the name is the yes. Use that folder as `<slug>`.
   - The feature request is the review's `## Action plan for the build`, narrowed by any words
     after the name ("only P0 and P1", "only A1, A3"). Write the chosen rows into `feature.md`.
   - The grill (STEP 0.1) treats the chosen rows and the review's findings as settled facts. It
     asks only what the rows leave open: every `Owner: decide` row, and anything the readiness
     sweep needs. A clear action plan often needs no questions, only the "Here's what I
     understood" check.
   - Everything after that runs as normal: the map, the plan page with the goals (one goal per
     chosen row, from its "Done when"), the mockup when screens change, then the hands-off build.
   - On `/noxadevteam:noxa-build <slug>` with a review folder, say "A review is built with
     /noxadevteam:noxa-extend <slug>." and stop.
1. Create directories:
   - `mkdir -p .noxa/<slug>/inputs`
   - `mkdir -p .noxa/<slug>/artifacts`
   - Make sure the project's `.gitignore` ignores run artifacts. If it has no `.noxa/*/artifacts/` line (and no `.noxa/*/goal-lock.json` line),
     append one (create the file if needed). Recordings and screenshots must never be committed.
     Add a `.playwright-mcp/` line too, the browser tool's own output folder, plus `graphify-out/`
     (the code graph) and `strix_runs/` (attack-test runs).
2. Capture context:
   - Run `git status` and `git log -5 --oneline`. Save outputs.
   - Run `git ls-files` and note the count of returned files.
3. Write `.noxa/<slug>/inputs/feature.md` with:

~~~
# Feature Request (Brownfield)
<original $ARGUMENTS>

## Captured at start
- Branch: <current branch>
- Last 5 commits: <list>
- Working tree clean: <yes/no>
- Repo file count: <n>
~~~

4. **Load project memory.** Invoke `Skill("noxa-memory")` with `mode=read`. If
   `.noxa/memory/codebase-map.md` exists, it becomes the **base** for Phase 0 mapping — Bryl
   verifies and delta-maps it rather than re-discovering the whole repo from scratch. If it
   is missing, the skill runs `init`, and Phase 0 produces it for the first time. For an app with
   screens it also makes sure `.noxa/memory/design-system.md` exists (exact sizes, depth, choices).
5. **Build the code graph** (`codebase-graph`). If `graphify --version` works, run
   `graphify update .` when `graphify-out/graph.json` exists, else `graphify extract . --code-only`
   (local, no model, nothing leaves the machine). Every agent can then ask it how the code fits
   together. Not installed: note `graph: not available` and continue; never install it.

---

## STEP 0.1 — Grill (Bryl's questions, asked by you)

Before sizing, mapping or planning anything, make sure the team knows what the user wants.
Subagents cannot ask the user, so YOU run this step as Bryl: read the "Grill Mode" section of
`commands/agents/bryl.md`, then invoke `Skill("grill-me")` and follow it until the user answers
**Yes, that's it**. Include its "Existing app" branch: what must not change, and what to reuse.

- Give it `$ARGUMENTS`, `.noxa/<slug>/inputs/feature.md` and `.noxa/memory/codebase-map.md`.
  Facts come from the code and the map, never from the user.
- It writes `.noxa/<slug>/inputs/brief.md`. Every later step reads it. For anything with
  screens it also runs the design interview and writes `.noxa/<slug>/inputs/design-brief.md`. Only when the user chose a new look; otherwise the app's current look is the reference.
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
- **`NEEDS ANSWER` before the build lock** (STEPS 0.5 to 4.5): collect every open question,
  ask them together (up to 4 per `AskUserQuestion`, recommended answer first), add the answers
  to the Decisions table in `brief.md`, then re-dispatch that agent with the answers.
- **After the build lock** (STEP 5 on): never ask. An agent returns `DECIDED` lines; if one still
  returns `NEEDS ANSWER`, decide it yourself as Bryl in the `hands-off-build` order. Log every
  call in `.noxa/<slug>/calls-made.md`.

---

## STEP 0.5 — Triage (triage-tiers)

Right-size the run before mapping and planning. Invoke `Skill("triage-tiers")` with the confirmed
feature (`brief.md`'s Summary and Decisions) and `.noxa/memory/codebase-map.md` (the durable map loaded in STEP 0). It writes
`.noxa/<slug>/inputs/triage.md` with the tier and the derived flags `run_pressure_test`,
`run_plan_and_checkpoint`, plus `builders` and `review_lanes`. Print:
`🧭 Triage: <tier> (<name>) — <n files · domains · risk> → proceeding. Reply 'tier T<n>' to override.`
- **T0 (solo) → fast-path.** Dispatch ONE specialist (dominant domain) to implement inline using
  `brief.md` and `.noxa/memory/codebase-map.md` for context (strict reuse still applies); run a static check,
  then dispatch Custodio for his **Quick security check** (`commands/agents/custodio.md`) on the
  changed files (a finding goes back to the same specialist to fix the safe way, Custodio re-checks,
  up to 2 rounds; anything still open is listed in the report), show `git diff --stat HEAD`, then go to STEP 7. Skip the per-run map, all gates, pressure-test, and
  multi-agent review.
- **T1/T2/T3** continue: the per-run Codebase Map + gates run as today, with the pressure-test
  (`tier ≥ T2`) and review depth gated by tier.

---

## STEP 1 — Phase 0: Codebase Map (Bryl, opus)

Spawn Bryl as a subagent in **Codebase Mapping Mode**:

~~~
Agent({
  description: "Bryl mapping codebase for <slug>",
  model: "opus",
  prompt: "<read commands/agents/bryl.md and follow it>

           You are invoked in CODEBASE MAPPING MODE for /noxa-extend Phase 0.

           Feature: <$ARGUMENTS>
           Inputs:  .noxa/<slug>/inputs/feature.md  (read it)
                    .noxa/<slug>/inputs/brief.md  (read it: the user's confirmed answers, including what must not change; map the area they point at)
                    .noxa/memory/codebase-map.md  (read it IF it exists — the durable project map. Treat it as your STARTING POINT: verify it still matches the repo, correct anything stale, and extend it for the area this feature touches. Do not re-map sections it already covers accurately.)

           Follow your Codebase Mapping Mode procedure EXACTLY:
             1. Run pre-flight (read feature.md + the durable map above, git ls-files,
                package.json, schemas, auth touchpoints, design tokens, sample 3-5 source files)
             2. Produce .noxa/<slug>/codebase-map.md per the exact skeleton in your persona

           The 'Critical existing flows' and 'Protected files' sections MUST be present
           and non-empty — they drive Phase 2 enforcement and Phase 3 regression sweeps.

           Return: path to codebase-map.md + a 5-line summary."
})
~~~

Read `.noxa/<slug>/codebase-map.md` after Bryl returns.

---

## STEP 2 — Gate #1: Codebase Map review (human checkpoint)

Display to the user:
- Summary of `codebase-map.md`: stack, # of reusable components, # of critical flows, # of protected files.
- Path to the full map: `.noxa/<slug>/codebase-map.md`.
- Any "Open questions for the human" raised by Bryl.

Ask via `AskUserQuestion`:
- Question: "Approve codebase map and continue to planning?"
- Options:
  - **Approve** — continue to STEP 3
  - **Revise** — describe what Bryl missed or got wrong; re-spawn Bryl with revision notes
  - **Cancel**: halt; keep .noxa/<slug>/

If **Revise**:
- Ask: "What did Bryl miss in the codebase map?"
- Re-spawn Bryl with: original prompt + revision notes + "Update .noxa/<slug>/codebase-map.md in place."
- Re-display, re-ask.
- After 3 revise cycles, ask: "Continue revising or cancel?"

If **Cancel**:
- Output: "Pipeline cancelled. Artifacts preserved at .noxa/<slug>/."
- Halt.

If **Approve**: continue to STEP 3.

---

## STEP 2.7 — Wave 0 PRD (Manny, T3 only)

For T3 features, write a product spec before planning. **Gate:** run only if `tier == T3` (from the
STEP 0.5 triage). Gather prior art from `.noxa/<slug>/codebase-map.md` + `.noxa/memory/` and a Diwa
recall (`Skill("knowledge-vault")` mode=recall). Dispatch Manny in PRD Mode (read
`commands/agents/manny.md`, and pass `.noxa/<slug>/inputs/brief.md`) to write `.noxa/<slug>/inputs/prd.md` via `Skill("write-prd")` and
`Skill("diagram")`. Read it back; it feeds the pressure-test and Bryl's plan.

---

## STEP 3 — Phase 1: Plan (Bryl, opus, extend-aware)

**Gate:** run the pressure-test only if `run_pressure_test` (tier ≥ T2; from STEP 0.5 triage).

**Pre-plan pressure-test (non-trivial features).** Before spawning Bryl, draft a 3–6 line
proposed approach from the approved `codebase-map.md` and `brief.md` (what to add, what to reuse, the
data/route shape) and invoke `Skill("predict-pressure-test")` with `feature`, `approach`, and
`context` (paths to `feature.md`, `.noxa/<slug>/codebase-map.md`, `ux-directive.md` if present).
Handle the verdict: **GO/CAUTION** → proceed, carrying each must-address constraint into Bryl's
plan prompt (CAUTION constraints are mandatory plan requirements); **STOP** → pause via
`AskUserQuestion` (revise approach / override / cancel) before planning. The result is written
to `.noxa/<slug>/inputs/pressure-test.md`. Skip for trivial changes. Then:

**Fonts and colours, in parallel.** Only when `brief.md` says the user wants a new look, or the
codebase map shows no fonts or colours of the app's own: spawn Gemini (Mode F) **in the same
message** as Bryl, so the research runs while Bryl plans. Otherwise the app keeps its look.

~~~
Agent({
  description: "Gemini fonts and colours for <slug>",
  model: "opus",
  prompt: "<read commands/agents/gemini.md and follow it>

           You are invoked in MODE F — FONTS AND COLOURS for /noxa-extend, in parallel with the plan.
           Brief: .noxa/<slug>/inputs/brief.md · UX Directive: .noxa/<slug>/inputs/ux-directive.md (IF it exists)
           Codebase map: .noxa/<slug>/codebase-map.md (the app's current look, and what the new one must still fit)
           Invoke Skill('font-and-palette') and follow it: research, at least 3 font pairs and
           3 palettes, scored and ranked, and the page at .noxa/<slug>/look/index.html.
           Do not ask the user anything. Return your Mode F report."
})
~~~

Spawn Bryl as a subagent in **Planning Mode**, but pass the codebase map as additional input:

~~~
Agent({
  description: "Bryl planning extension <slug>",
  model: "opus",
  prompt: "<read commands/agents/bryl.md and follow it>

           You are invoked in PLANNING MODE for /noxa-extend Phase 1.

           Feature:       <$ARGUMENTS>
           Inputs:        .noxa/<slug>/inputs/feature.md  (read it)
                          .noxa/<slug>/inputs/brief.md  (read it: the user's confirmed
                          answers. Plan to its decisions; never re-decide one. If the plan
                          needs an answer it does not have, return NEEDS ANSWER)
                          .noxa/<slug>/inputs/pressure-test.md  (read it IF it exists — every
                          'must-address constraint' is a REQUIREMENT your plan must satisfy)
           Codebase map:  .noxa/<slug>/codebase-map.md   (read it FIRST — it is the
                          source of truth for what already exists)
           PRD:           .noxa/<slug>/inputs/prd.md   (read it IF it exists — T3 product spec; align scope, reference its diagrams)

           Follow your Planning Mode procedure, plus these /noxa-extend-specific rules:
             - Add a 'Reuse plan' section listing every existing thing you will reuse
               instead of building (cite the codebase map for each row).
             - Add an 'Extension contract' section listing new files, files-to-modify
               (with reasons), files-explicitly-not-touched (mirror Protected files from
               the codebase map), schema migrations (if any), new dependencies (justify).
             - In 'Component breakdown' and 'Backend breakdown', the 'Preliminary verdict'
               field MUST be REUSE / EXTEND / NEW for every item, citing the codebase map.

           HARD RAIL: do NOT propose modifying any file in the codebase map's
           'Protected files' list. If you must modify one, list it under 'Open questions
           for the human' instead and halt.

           Invoke Skill('react-best-practices') and Skill('typescript-best-practices')
           so planning is stack-aware (use the stack from codebase-map.md).

           After plan.md and its contracts, write .noxa/<slug>/goals.md
           (Skill('goal-check') section 1; add a goal for each existing flow the user said
           must not change), run your Builder pre-mortem, then invoke Skill('plan-page') and
           write .noxa/<slug>/plan.html. On this page, 'What we'll make' also counts what is
           reused.

           Return: paths to plan.md, goals.md and plan.html + a 5-line summary + every
           NEEDS ANSWER line from the pre-mortem, all at once."
})
~~~

After Bryl returns:

For `tier ≥ T1`, `plan.md` ends with a `## Per-agent contracts` section — one disjoint-ownership
contract per builder, honoring the codebase map's Protected files (never owned). Bryl produces it
via `Skill("contract-authoring")` in his Planning mode.

1. Read `.noxa/<slug>/plan.md` and `goals.md`. If Bryl returned `NEEDS ANSWER` lines, ask them
   all now, as in STEP 0.1, then re-spawn Bryl with the answers to update `plan.md`, `goals.md`
   and `plan.html` before Gate #2. The user should never see a plan that still has open questions.
2. Read `.noxa/<slug>/codebase-map.md` again and extract the "Protected files" list.
3. **Protected-files hard rail check:** scan `plan.md`'s 'Extension contract' "Files to MODIFY" list against the Protected files list. If any overlap exists, do NOT show the plan to the user — re-spawn Bryl with: original prompt + "Your plan modifies <path>, which is in the codebase-map's Protected files list. Re-plan without touching that file, or escalate it under 'Open questions for the human' so the user can decide."
4. Repeat the rail check up to 3 times. If Bryl can't avoid touching a Protected file after 3 attempts, surface the issue to the user at Gate #2 with the violating file highlighted.

---

## STEP 4 — Gate #2: Plan review (human checkpoint)

Display to the user:
- **The plan page.** Open `.noxa/<slug>/plan.html` in the user's browser and, when the Artifact
  tool is available, publish it as a private claude.ai link, as the `plan-page` skill's
  "Showing it to the user" section says. Give the link or the path.
- The 6-part checkpoint summary from `plain-language-brief` (mode 3): what we build, what we do
  not, the counts, the biggest risk and its fix, what saying yes costs (from the page), and the path.
- **Reuse summary**: count of REUSE / EXTEND / NEW verdicts from the plan.
- **Files to modify**: full list from the Extension contract.
- Path to full plan: `.noxa/<slug>/plan.md`.

Ask via `AskUserQuestion`:
- Question: "Approve plan and proceed with execution?"
- Options:
  - **Approve** — continue to STEP 4.3 (fonts and colours), or STEP 4.9 when there are no screens
  - **Revise** — describe what to change; re-spawn Bryl with revision notes
  - **Cancel**: halt; keep .noxa/<slug>/

If **Revise**:
- Ask: "What would you like changed in the plan?"
- Re-spawn Bryl (Planning Mode) with: original prompt + revision notes + "Update .noxa/<slug>/plan.md in place, then rebuild plan.html."
- Re-run the protected-files rail check (STEP 3 step 3).
- Re-display (re-open the page, republish the same link), re-ask.
- After 3 revise cycles, ask: "Continue revising or cancel?"

If **Cancel**:
- Output: "Pipeline cancelled. Artifacts preserved at .noxa/<slug>/."
- Halt.

If **Approve**: write `.noxa/<slug>/approved.md` with two lines, `Pipeline: noxa-extend` and
`Plan approved: <date>`. Continue to STEP 4.3.

---

## STEP 4.3 — Fonts and colours: the user picks (Gemini, Mode F)

The user chooses the project's fonts and colours from ranked options. **Gate:** run only when the
plan has screens and Gemini's research ran (a new look was asked for, or the app has none). Otherwise append `Look: none (the app keeps its look)` to `approved.md` and go to STEP 4.5.

1. Gemini started the research in parallel with the plan (STEP 3). Wait for its report. If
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
   Continue to STEP 4.5.

---

## STEP 4.5 — Gate #3: Mockup (Gemini, Mode E)

The user sees the screens before any code is written. **Gate:** run only if the approved plan's
"Component breakdown" has tasks. With no screens to build, append `Mockup: none (no screens)` to
`approved.md` and go to STEP 4.9.

1. **Dispatch Gemini:**
~~~
Agent({
  description: "Gemini mockup for <slug>",
  model: "opus",
  prompt: "<read commands/agents/gemini.md and follow it>

           You are invoked in MODE E: MOCKUP for /noxa-extend, before any code is written.

           Plan:          .noxa/<slug>/plan.md  (approved by the user)
           Brief:         .noxa/<slug>/inputs/brief.md
           Codebase map:  .noxa/<slug>/codebase-map.md  (read it FIRST: the mockup must look
                          like the app it joins, with its design tokens and existing components)
           Design memory: .noxa/memory/design-system.md  (read it IF it exists: exact sizes, depth
                          style, past choices; match them)
           Look:          .noxa/<slug>/look.md  (read it IF it exists: the new fonts and colours
                          the user chose; they replace the app's old ones)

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
     - **Approve**: continue to STEP 4.9
     - **Revise**: say what to change
     - **Cancel**: halt; .noxa/<slug>/ preserved

If **Revise**:
- Ask: "What would you like changed in the mockup?"
- Re-dispatch Gemini (Mode E) with the notes and "Update .noxa/<slug>/mockup/index.html in place."
- If Gemini returns `PLAN CHANGE`, the note changes what gets built: re-spawn Bryl to update
  `plan.md` and `plan.html` first (re-run the protected-files rail check), then run Gate #2
  again (show the page, ask, and on Approve update the date in `approved.md`). Then send the
  note back to Gemini.
- Re-display (re-open, republish the same link), re-ask.
- After 3 revise cycles, ask: "Continue revising or cancel?"

If **Cancel**: same as Gate #2.

If **Approve**: append `Mockup approved: <date>` to `.noxa/<slug>/approved.md`. Start the build
lock: say "Building now. I won't ask you anything until it's done. You'll get the result and a
list of the calls we made." Continue to STEP 4.9. (With no screens, say it when the plan is approved.)

---

## STEP 4.9 — Tests first (Franco, TDD, T1+)

The first step of the build lock, before any app code. **Skip on T0**, when the plan's
`## Tests first` says `N/A`, or when there is no test runner and the plan did not approve one
(one `DECIDED` line in `calls-made.md`; STEP 5.2 then writes tests after the build).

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

Add Franco's `DECIDED` lines to `calls-made.md`. Then continue to STEP 5, giving each
builder `tests-first.md` and the test files it owns.

---

## STEP 5 — Phase 2 / Wave 1: Build (Jazelei + Omhar, latest Opus, parallel, exclusive owners, strict reuse)

Read `.noxa/<slug>/plan.md` and determine work split:
- `has_frontend_work` = true if "Component breakdown" has any tasks.
- `has_backend_work`  = true if "Backend breakdown"  has any tasks.

Spawn BOTH agents in a SINGLE message (parallel):

~~~
[when has_frontend_work]
Agent({
  description: "Jazelei extending <slug>",
  model: "opus",
  prompt: "<read commands/agents/jazelei.md and follow it>

           You are invoked in MODE B (Build) for /noxa-extend Phase 2.

           Plan:          .noxa/<slug>/plan.md           (read fully)
           Codebase map:  .noxa/<slug>/codebase-map.md   (read fully — source of truth
                          for existing patterns, components, design tokens, protected files)
           Look:          .noxa/<slug>/look.md  (read it IF it exists: the fonts and colours the
                          user chose. Make them the app's design tokens; no other fonts or colours.)
           Design memory: .noxa/memory/design-system.md  (read it IF it exists: use its exact
                          component sizes, radius, depth and density)
           Mockup:        .noxa/<slug>/mockup/index.html  (read it IF it exists: the look the
                          user approved. Match its layout, order, hierarchy and states with the
                          app's real components and real data. Its content is sample content.)

           Your tasks: the 'Component breakdown' section of the plan.

           Skill order, per component: Skill('code-reuse-auditor') with the codebase-map context,
           Skill('frontend-design'), Skill('ui-craft') (the project's own tokens first), write
           it, then the ui-craft audit (its section 5) and its fixes. When the auditor returns
           REUSE you MUST use the existing thing; skipping the auditor halts the run.

           HARD RAIL: do NOT modify any file in the codebase map's 'Protected files'
           list. If you encounter one, stop and return immediately with an error.

           After all components: Skill('dead-code-detector'), Skill('file-size-guard').

           Public website: also follow Skill('search-visibility') sections 1, 2 and 4, and the
           plan's 'Search visibility' section, on every public page.

           Tests first: .noxa/<slug>/tests-first.md (IF it exists), per Skill('test-first')
           section 4. Never edit, skip or delete a test; report a wrong one as TEST DISPUTE,
           and each T line you own as green or still red.
           Build lock: Skill('hands-off-build') section 2. Never ask the user; list each call as
           DECIDED. A missing key: build behind a named placeholder.
           Goals: .noxa/<slug>/goals.md (Franco checks each on video after you; build so each
           'Pass when' is visible on screen with the labels it names).

           Output your Mode B template. For each component, cite the auditor verdict
           and quote the codebase-map row that justified the reuse/new decision.
           Return: paths to files written + Build report (Mode B format)."
})

[when has_backend_work]
Agent({
  description: "Omhar extending <slug>",
  model: "opus",
  prompt: "<read commands/agents/omhar.md and follow it>

           You are invoked in MODE B (Build) for /noxa-extend Phase 2.

           Plan:          .noxa/<slug>/plan.md           (read fully)
           Codebase map:  .noxa/<slug>/codebase-map.md   (read fully — source of truth
                          for existing schemas, auth patterns, protected files)

           Your tasks: the 'Backend breakdown' section of the plan.

           Skill order: Skill('code-reuse-auditor') before each file, with the codebase-map
           context (REUSE means use the existing thing; skipping it halts the run), then write
           it. Extend existing schemas; never recreate a table in the map's 'Existing schemas'.

           HARD RAIL: do NOT modify any file in the codebase map's 'Protected files'
           list. If you encounter one, stop and return immediately with an error.

           After all files: Skill('dead-code-detector'), Skill('file-size-guard').

           Public website: also build the server side of Skill('search-visibility'): status
           codes, redirects, sitemap.xml, robots.txt, and the IndexNow ping.

           Tests first: .noxa/<slug>/tests-first.md (IF it exists), per Skill('test-first')
           section 4. Never edit, skip or delete a test; report a wrong one as TEST DISPUTE,
           and each T line you own as green or still red.
           Build lock: Skill('hands-off-build') section 2. Never ask the user; list each call as
           DECIDED. A missing key: build behind a named placeholder.
           Goals: .noxa/<slug>/goals.md (each goal must work end to end through your server code).

           Output your Mode B template. Cite the auditor verdict per file.
           Return: paths to files written + Build report (Mode B format)."
})
~~~

Give each builder its contract from `plan.md` (`## Per-agent contracts`): its `Owns` files, DONE-WHEN, DO-NOT and REPORT format. A builder stays inside its `Owns` files.

After both return:
- Write `.noxa/<slug>/execution-report.md` consolidating both Build reports.
- Copy every `DECIDED` line from both reports into `.noxa/<slug>/calls-made.md`.
- Capture `git diff --stat HEAD` and append to the report.
- **Enforce ownership:** invoke `Skill("enforce-ownership")`. It reverts any file a builder changed outside its `Owns` lane and records it in the report.
- Append a "Reuse audit summary" section to the report:

~~~
## Reuse audit summary
- code-reuse-auditor invocations: <n>
- REUSE verdicts (used existing thing): <n>
- NEW-OK verdicts (built new): <n>
- BYPASSED: <n>   (MUST be 0 to proceed to Phase 3)
~~~

**Halt conditions:**
- Any agent returned a Protected-file-modified error → halt; display the protected file path.
- `BYPASSED > 0` in the reuse audit summary → halt; display the bypass evidence (which file, which existing thing should have been reused).
- Any `file-size-guard` BLOCK unresolved → halt; display the offending file.

---

## STEP 5.2 — Unit tests (Franco, T1+)

Before the quality gate runs, make sure the new logic has unit tests. **Skip on T0.**

~~~
Agent({
  description: "Franco unit tests for <slug>",
  model: "opus",
  prompt: "<read commands/agents/franco.md and follow it>

           If .noxa/<slug>/tests-first.md exists, first follow Skill('test-first') section 5:
           every T line green, each TEST DISPUTE settled, any T line still red listed as a P1
           for its owner. Then invoke Skill('unit-tests') for the new or changed logic in
           git diff --stat HEAD that no T line covers. Plan: .noxa/<slug>/plan.md (its Test
           scenarios). No test runner and none approved: Skill('unit-tests') section 1
           (DECIDED, never ask). Do not change app code: a real bug is a finding for its
           owner. Return your Unit tests report."
})
~~~

Add the report to `.noxa/<slug>/execution-report.md` and its `DECIDED` lines to `calls-made.md`.
A bug Franco found goes to its owner (Jazelei or Omhar) to fix before STEP 5.5.

---

## STEP 5.5 — Wave 1: 9-Gate quality check (T1+)

Invoke `Skill("nine-gate-quality")` with `slug`, `target` = the files from `git diff --stat HEAD`, `cap` = 3. It writes `.noxa/<slug>/gate-report.md`.

- **PASS**: continue to STEP 6.
- **BLOCKED**: halt and show `gate-report.md` (the failing gate and what was tried).

---

## STEP 6 — Wave 2: Verify & Fix loop (Phase 3, with regression sweep)

Read `.noxa/<slug>/codebase-map.md` and take its "Critical existing flows" list. Then invoke `Skill("verify-and-fix-loop")`. It finds bugs, fixes them and checks again, for up to 3 rounds, on the new feature and on the existing flows. A broken existing flow is at least a P1, and GREEN needs none open.

Lanes come from triage's `review_lanes`. When an approved mockup exists, add Gemini's visual lane on every tier.

Pass it:
- `slug`, `cap` = 3, `target` = the files from `git diff --stat HEAD`, `plan` = `.noxa/<slug>/plan.md`
- `regression_flows` = the "Critical existing flows" list
- `mockup` = `.noxa/<slug>/mockup/index.html`, IF it exists (Gemini compares the built screens with it)
- `goals` = `.noxa/<slug>/goals.md`, IF it exists (Franco acts out each goal on video; GREEN needs every goal done)

The skill writes `.noxa/<slug>/verify-report.md` and returns one verdict. It never stops halfway to ask.
- `GREEN`: deliver.
- `ESCALATE`: P0 or P1 findings are still open after 3 rounds.
- `VETOED`: a ship-blocking security issue could not be fixed the safe way in 3 rounds; the final report asks the user to choose.
- `KILLED`: the approach is unsafe by design; no fix was tried, the run needs a new plan.
- `BLOCKED`: the app cannot be built.

If the app cannot be started, the runtime, visual and regression lanes are skipped and the report says runtime was not verified.

**Goal lock after the loop.** Copy Franco's goal table into `.noxa/<slug>/goal-lock.json` (`done`, `not done` or `waiting on you`). While a goal is `not done`, do not write the final report: run `Skill("verify-and-fix-loop")` again on the open goals (cap 1) and update the lock. Stop when every goal is `done` or `waiting on you`, or when the lock's attempts run out (then "Still needs you" lists each open goal, what blocks it, and the `/goal` line).

---

**Claude Security inside the build.** When the user's original request (`$ARGUMENTS`) accepts that the Claude Security scan may take a long time and use a lot of tokens, run `Skill("final-security-scan")` here, after the loop and before the mandate, so its findings are fixed in this run. Otherwise it runs after the final report.

## STEP 6.5 — Completion Mandate (T1+, GREEN only)

The team is not done until this finishes. Invoke `Skill("completion-mandate")` with `slug`, `target` (this run's changed files), `cap` = 3. It writes `.noxa/<slug>/mandate-report.md`.

- **COMPLETE**: continue to the final report.
- **BLOCKED**: a cleanup could not be made safe; show `mandate-report.md` and halt.

---

## STEP 7 — Final Report

Read all artifacts:
- `.noxa/<slug>/codebase-map.md`
- `.noxa/<slug>/plan.md` and `goals.md`
- `.noxa/<slug>/calls-made.md`
- `.noxa/<slug>/execution-report.md`
- `.noxa/<slug>/verify-report.md`

Display to the user (the goals and the calls come first, as `hands-off-build` section 3 says):

~~~
# /noxa-extend: <slug> — Complete

## Your goals
G1 <goal>: done | not done | waiting on you (<what to add>). <what the video showed, 1 line>
(or: "Goals not checked on video: <reason>")

## Calls we made for you
- <question>: <what we chose> (<why>). To change it: <how>
(or: "None")

## Outcome
**Verdict:** GREEN ✓ | VETOED ⛔ | KILLED ☠ | ESCALATE ⚠ | BLOCKED ✗   ·   **Verify rounds:** <n>/3
**Runtime verified:** yes | no (<reason>)
**Regression sweep:** passed | <N> flows broken | not run (<reason>)

## What was reused (not built)
[from plan.md "Reuse plan" — each row: new-thing-we-would-have-built → existing-thing-used]

## What was built (new)
- New files: <count>  ·  Lines: +<add>/-<del>
- Frontend: <component count>  ·  Backend: <route/handler count>
- Tests first: <n> written before the code, <n> green · <n> added after · disputes: <n>  (or: skipped, <why>)

## What the team auto-fixed
[from verify-report.md "What was fixed" — each F-id, location, what was wrong, fix applied]

## Regressions caught and fixed
[from verify-report.md "Regressions caught" — each F-id, flow name, what broke, fix applied]
(or: "None — all regression flows passed.")

## Still needs you (ESCALATE, or the goal lock ran out)
[remaining P0/P1 with file:line + suggested fix + what was tried each round]
[To let Claude keep fixing until it is done: the ready `/goal` line from the `goal-and-loop`
 skill, in a fenced block, for the user to paste. Never start it yourself.]

## Security governance (VETOED / KILLED only)
[VETOED] A ship-blocking security issue the team could not fix the safe way in 3 rounds:
<finding + file:line>, what was tried, Bryl's recommendation. Ship is blocked until you choose:
another fix, accept the risk in writing, or drop that part.
[KILLED] The approach is unsafe by design — <killing finding + rationale>. Re-run /noxa-extend
with a revised approach (suggested direction in verify-report.md).

## Phase artifacts (in .noxa/<slug>/)
- inputs/brief.md      — what you told Bryl in the grill, confirmed
- codebase-map.md      — Bryl's read of the existing codebase
- plan.md              — Approved extension plan (plan.html is the page you approved)
- goals.md             — your goals; the e2e spec goals-<slug>.spec.ts re-checks them on every future run
- calls-made.md        : every call the team made without asking you
- look.md              — the fonts and colours you picked (when a new look was asked for)
- mockup/index.html    — the look you approved (when the feature has screens)
- execution-report.md  — Build report (+ reuse audit summary)
- verify-report.md     — Verify & Fix loop result (incl. regression sweep)

## SLC verdict
| Pillar    | Status | Notes |
|-----------|--------|-------|
| Simple    | OK/WARN/FAIL | <reuse ratio — high reuse = simple extension> |
| Lovable   | OK/WARN/FAIL | <visual review result> |
| Complete  | OK/WARN/FAIL | <new-feature states + regression sweep both pass> |

## Suggested next step
- GREEN:    review the diff, then type `/ship` to send it (the ready line from `goal-and-loop`, "`/ship` and `/steward`")  (want a narrated demo for the client? /noxadevteam:demo-video <url>)
- VETOED:   resolve the security veto (fix it, override with rationale, or cancel), then re-run /noxa-verify <slug>
- KILLED:   the approach was rejected as unsafe — re-run /noxa-extend with the revised approach in verify-report.md
- ESCALATE: address the remaining P0/P1 items, then re-run /noxa-verify <slug>
- BLOCKED:  see verify-report.md — the app couldn't be built/run
~~~

### STEP 7.1 — Final security scan (Claude Security)

Invoke `Skill("final-security-scan")` and follow it on every verdict except `BLOCKED` and `KILLED` (T0 included), over the directories this run changed, at the tier's effort. The plugin asks the user one fixed question about time and tokens first. Skip this step if the scan already ran inside the build. CRITICAL and HIGH findings are fixed the safe way without asking, re-gated, confirmed by Custodio, and added to the report under "Final security scan". Plugin or Workflow tool missing: say `claude-security: not run (<why>)` with the setup line, and finish.

**On GREEN + COMPLETE, persist the run** (Bryl + Diwa):
1. **Memory + ADR.** Invoke `Skill("noxa-memory")` with `mode=refresh`, passing this run's
   `.noxa/<slug>/codebase-map.md` as the source of any corrections. New reusable components, new
   critical flows, and the run's decision fold into `.noxa/memory/codebase-map.md` and append an
   **ADR-formatted** entry to `.noxa/memory/decisions.md` (the in-repo source of truth). When the
   run changed screens, it also updates `.noxa/memory/design-system.md` from the built code.
2. **Session log.** Write `.noxa/<slug>/session.md`: tier, 9-Gate result, Wave 2 verdict, mandate
   result, what was reused vs built, key decisions, and the fix history.

Skip this on any other verdict.

---

## Failure handling

- Bryl cannot produce `codebase-map.md`: halt, and show Bryl's error with the raw context.
- "Something's off" at the end of the grill: ask another round on that part, then show the corrected "Here's what I understood".
- An existing flow stays broken after 3 rounds: ESCALATE, and the report calls it a regression, not a new bug.
