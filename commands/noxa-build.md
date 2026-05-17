---
description: Plan -> Execute -> Review -> Test a feature end-to-end with Noxa's Dev Team
allowed-tools: Agent, Read, Edit, Write, Grep, Glob, AskUserQuestion, Bash(git:*), Bash(ls:*), Bash(mkdir:*), Bash(npx:*), Bash(npm:*)
argument-hint: <feature description in quotes>
---

# /noxa-build — End-to-end feature pipeline

You are orchestrating Noxa's Dev Team across 4 phases. The user's feature request is in `$ARGUMENTS`.

If `$ARGUMENTS` is empty, ask via `AskUserQuestion`: "What feature would you like to build? (one sentence)".

## Slug derivation
`slug` = lowercase, kebab-case version of the feature description, truncated to ~40 chars.
Example: `"Add Stripe checkout for premium users"` -> `add-stripe-checkout-for-premium-users` -> `add-stripe-checkout` (truncate at word boundary).

## Orchestration vocabulary

This file uses two numbering systems:
- **STEP** (0-6): orchestrator stages including non-pipeline steps (Init, Checkpoint, Final Report).
- **PHASE** (1-4): the 4 pipeline phases referenced in subagent prompts.

Mapping:
- STEP 0 Initialize  — pre-phase
- STEP 1 → **PHASE 1** Plan (Bryl)
- STEP 2 Checkpoint  — gate, not a phase
- STEP 3 → **PHASE 2** Execute (Jazelei + Omhar)
- STEP 4 → **PHASE 3** Review (Custodio + Franco + Gemini)
- STEP 5 → **PHASE 4** Test (Franco)
- STEP 6 Final Report — post-phase

---

## STEP 0 — Initialize

1. Create directories:
   - `mkdir -p .noxa/<slug>/inputs`
   - `mkdir -p .noxa/<slug>/artifacts`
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

---

## STEP 1 — Plan (Bryl, Opus 4.7)

Spawn Bryl as a subagent:

~~~
Agent({
  description: "Bryl planning <slug>",
  model: "opus",
  prompt: "<read commands/agents/bryl.md and follow it>

           You are invoked in PLANNING MODE for /noxa-build Phase 1.

           Feature: <$ARGUMENTS>
           Inputs:  .noxa/<slug>/inputs/feature.md  (read it)

           Follow your Planning Mode procedure EXACTLY:
             1. Read .noxa/<slug>/inputs/feature.md
             2. Run pre-flight (git ls-files, package.json, sample files)
             3. Invoke Skill('react-best-practices') and Skill('typescript-best-practices')
             4. Produce .noxa/<slug>/plan.md per the exact skeleton in your persona

           Return: path to plan.md + a 5-line summary."
})
~~~

Read `.noxa/<slug>/plan.md` after Bryl returns.

---

## STEP 2 — Checkpoint (the ONLY human gate)

Display to the user:
- Plan summary (scope + count of components + count of backend tasks + test scenarios).
- Path to the full plan: `.noxa/<slug>/plan.md`.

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

## STEP 3 — Execute (Jazelei + Omhar, Sonnet, parallel)

Read `.noxa/<slug>/plan.md` and determine work split:
- `has_frontend_work` = true if "Component breakdown" section has any tasks (non-empty list)
- `has_backend_work`  = true if "Backend breakdown"  section has any tasks

Spawn BOTH agents in a SINGLE message (parallel):

~~~
[when has_frontend_work]
Agent({
  description: "Jazelei building <slug>",
  model: "sonnet",
  prompt: "<read commands/agents/jazelei.md and follow it>

           You are invoked in MODE B (Build) for /noxa-build Phase 2.

           Plan: .noxa/<slug>/plan.md  (read fully)
           Your tasks: the 'Component breakdown' section.

           MANDATORY skill order, per component:
             1. Skill('code-reuse-auditor')  BEFORE writing each component
             2. Skill('frontend-design')      BEFORE writing any JSX
             3. Write the component
           After all components are written:
             4. Skill('dead-code-detector')
             5. Skill('file-size-guard')

           Output your Mode B template. Cite the auditor verdict per component.
           Return: paths to files written + Build report (Mode B format)."
})

[when has_backend_work]
Agent({
  description: "Omhar building <slug>",
  model: "sonnet",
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

After both return:
- Write `.noxa/<slug>/execution-report.md` consolidating both Build reports (one section per agent).
- Capture `git diff --stat HEAD` and append to the report.

**Halt condition:** if any agent returned a `file-size-guard` BLOCK that wasn't resolved -> display the report and halt before Phase 3.

---

## STEP 4 — Review (Custodio + Franco + Gemini if frontend, Sonnet + Opus for Gemini, parallel)

Determine reviewers:
- Always: Custodio (security), Franco (test plan review only — no test execution yet).
- If `has_frontend_work`: add Gemini.

Spawn in a single message (parallel):

~~~
Agent({
  description: "Custodio reviewing <slug>",
  model: "sonnet",
  prompt: "<read commands/agents/custodio.md and follow it>
           Plan: .noxa/<slug>/plan.md
           Execution report: .noxa/<slug>/execution-report.md
           Changed files: git diff --stat HEAD
           Produce P0-P3 review. Keep under 500 words."
})

Agent({
  description: "Franco reviewing test plan for <slug>",
  model: "sonnet",
  prompt: "<read commands/agents/franco.md and follow it>
           You are in REVIEW mode (Mode A), NOT Mode B (no test generation yet).
           Plan: .noxa/<slug>/plan.md
           Execution report: .noxa/<slug>/execution-report.md
           Changed files: git diff --stat HEAD
           Review the test scenarios for completeness and the code for testability.
           Produce P0-P3 review. Keep under 500 words."
})

[if has_frontend_work]
Agent({
  description: "Gemini reviewing UI of <slug>",
  model: "opus",
  prompt: "<read commands/agents/gemini.md and follow it>
           Plan: .noxa/<slug>/plan.md
           Execution report: .noxa/<slug>/execution-report.md
           Changed files: git diff --stat HEAD
           Produce P0-P3 design review. Keep under 500 words."
})
~~~

After all reviewers return:
- Synthesize into `.noxa/<slug>/review.md` grouped by severity (P0 first), with ship verdict (READY / FIX REQUIRED / BLOCKED).
- Also run `dead-code-detector` and `file-size-guard` as orchestrator audit passes (in the main session, no subagent — these skills are cheap to invoke). Append findings to review.md.

**Halt condition:** if any P0 -> display review.md and halt before Phase 4 (don't waste tokens on Playwright when code is broken).

---

## STEP 5 — Test (Franco, Sonnet)

Only run if Phase 4 was not halted by P0.

### Prerequisite: confirm Playwright is installed

Before spawning Franco, the orchestrator must verify Playwright availability — Franco runs as a subagent and cannot prompt for user confirmation.

1. Check `package.json` for `@playwright/test` (use `grep` on the file).
2. **If present:** proceed to spawn Franco.
3. **If missing:** AskUserQuestion:
   - Question: "Playwright is not installed in this project. Install it now? (npm init playwright@latest — interactive setup)"
   - Options: **Install** (run `npm init playwright@latest`, wait for completion, then spawn Franco) | **Skip Phase 4** (write `test-report.md` noting Playwright was unavailable, jump to STEP 6) | **Cancel** (halt pipeline)

~~~
Agent({
  description: "Franco testing <slug>",
  model: "sonnet",
  prompt: "<read commands/agents/franco.md and follow it>

           You are invoked in MODE B (Test Authoring) for /noxa-build Phase 4.

           Plan: .noxa/<slug>/plan.md  (read 'Test scenarios')
           Implementation: git diff --stat HEAD (and the files listed there)

           MANDATORY: invoke Skill('playwright-e2e')

           Generate: tests/e2e/<slug>.spec.ts
           Run:      npx playwright test tests/e2e/<slug>.spec.ts --reporter=line
           Write:    .noxa/<slug>/test-report.md

           Return: test pass/fail summary + path to report."
})
~~~

---

## STEP 6 — Final report

Read all four artifacts:
- .noxa/<slug>/plan.md
- .noxa/<slug>/execution-report.md
- .noxa/<slug>/review.md
- .noxa/<slug>/test-report.md (if Phase 4 ran)

Display to the user:

~~~
# /noxa-build: <slug> — Complete

## Outcome
**Ship verdict:** READY | FIX REQUIRED | BLOCKED
**Tests:** PASS (n/n) | FAIL (m/n) | NOT RUN

## What was built
- Files changed: <count>  ·  Lines: +<add>/-<del>
- Frontend: <component count>  ·  Backend: <route/handler count>

## Phase artifacts (committed to .noxa/<slug>/)
- plan.md             — Bryl's approved plan
- execution-report.md — Build report
- review.md           — P0-P3 findings + auditor passes
- test-report.md      — Playwright results (if run)

## SLC verdict
| Pillar    | Status | Notes                              |
|-----------|--------|------------------------------------|
| Simple    | OK/WARN/FAIL | <scope match vs plan.md>     |
| Lovable   | OK/WARN/FAIL | <polish per Gemini + frontend-design> |
| Complete  | OK/WARN/FAIL | <all states covered + tests passing>  |

## Action items
[List P0/P1 from review.md + any test failures, each with file:line and fix]

## Suggested next step
- READY:        commit + ship
- FIX REQUIRED: address P0/P1 items, then re-run individual phases as needed
- BLOCKED:      see review.md, decide manually
~~~

---

## Failure handling

| Failure | Halts at | User sees |
|---|---|---|
| Bryl can't produce plan.md | End of Phase 1 | Bryl's error + raw context |
| User chooses REVISE 3 times | Step 2 | "Continue or cancel?" |
| file-size-guard BLOCK unresolved | End of Phase 2 | execution-report + blocked file path |
| Review finds P0 | End of Phase 3 | review.md, no Phase 4 |
| Playwright fails | End of Phase 4 | test-report with diagnosis |

The pipeline never auto-fixes failures. It produces clear artifacts and lets the user decide.
