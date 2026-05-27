# /noxa-extend Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a `/noxa-extend` command to the noxadevteam plugin — a brownfield-aware feature pipeline that maps an existing codebase first, enforces strict reuse, and runs a regression sweep so new features don't break existing ones.

**Architecture:** Sibling command to `/noxa-build` and `/noxa-verify`. Adds a new Phase 0 (Codebase Map) before Plan; tightens Phase 2 to make `code-reuse-auditor` mandatory; passes `regression_flows` into the existing `verify-and-fix-loop` skill so Franco drives both new-feature and existing critical flows.

**Tech Stack:** Markdown command/skill files for Claude Code plugin. No JS/TS code, no build step. Verification is via `grep` for expected sections and a final smoke test against a real repo.

**Reference spec:** `docs/superpowers/specs/2026-05-27-noxa-extend-design.md`

---

## File structure

Files this plan creates or modifies:

| File | Status | Responsibility |
|------|--------|----------------|
| `commands/agents/bryl.md` | Modify | Append `## Codebase Mapping Mode (invoked by /noxa-extend Phase 0)` section after the existing Planning Mode |
| `skills/verify-and-fix-loop.md` | Modify | Accept `regression_flows` input; document Group A vs Group B test groups; add P1-minimum rule for regressions |
| `commands/noxa-extend.md` | **Create** | The orchestrator command — full 3-phase pipeline (Map → Plan → Execute → Verify & Fix) with 2 human gates |
| `README.md` | Modify | Add `/noxa-extend` row to commands table, add usage section, add "which command to use" decision chart |

---

## Task 1: Add Codebase Mapping Mode to Bryl persona

**Files:**
- Modify: `commands/agents/bryl.md` (append after line 207, the end of the existing "Architectural decisions" section)

- [ ] **Step 1: Append the new Mode section to Bryl's persona**

Open `commands/agents/bryl.md` and append the following block at the end of the file (after the "Architectural decisions" section):

```markdown

---

## Codebase Mapping Mode (invoked by /noxa-extend Phase 0)

When invoked from `/noxa-extend` Phase 0, you are the codebase cartographer. Your job is to produce a single authoritative picture of *what already exists* so downstream agents extend instead of recreate.

### Pre-flight (MANDATORY before writing codebase-map.md)

1. Read `.noxa/<slug>/inputs/feature.md` so you understand what's being added — this focuses your mapping on the relevant areas.
2. Run `git ls-files | head -200` and review the output to understand the project layout.
3. Read `package.json` (or equivalents: `requirements.txt`, `Cargo.toml`, etc.) to lock down the stack.
4. Scan for schema files: `*.prisma`, `supabase/migrations/`, `db/migrations/`, `*.sql`.
5. Scan for auth/config touchpoints: `middleware.ts`, `lib/auth*`, `app/auth/`, `.env.example`.
6. Scan for design tokens: `tailwind.config.*`, `tokens.css`, `theme.ts`, `styles/globals.css`.
7. Sample 3-5 representative source files (one route handler, one component, one server action, one schema file) to identify conventions.

### Output structure — produce `.noxa/<slug>/codebase-map.md` with EXACTLY this skeleton:

~~~markdown
# Codebase Map — <slug>

## Stack
- Framework: <e.g., Next.js 14 App Router>
- Database: <e.g., Supabase Postgres>
- Auth: <e.g., Supabase Auth (cookie-based)>
- Styling: <e.g., Tailwind + shadcn/ui>
- Tests: <e.g., Vitest + Playwright>

## Existing schemas (DO NOT recreate)
- `<table_name>` (columns) — source: `<file>`
- ...

## Existing patterns (FOLLOW these)
- API routes: <convention with a real example path>
- Auth check: <convention with a real example>
- Forms: <convention>
- Server actions: <convention>

## Reusable components (USE these, don't rebuild)
- `<ComponentName>` — `<path>`
- ...

## Design tokens (USE these — no hardcoded values)
- Color tokens: <list from tailwind.config or tokens.css>
- Spacing scale: <list>
- Radius scale: <list>

## Critical existing flows (regression-test these)
1. <flow name and short description>
2. <flow name and short description>
3. <flow name and short description>

## Protected files (DO NOT modify without permission)
- <path>
- ...

## Open questions for the human
- <if anything is ambiguous, list here for resolution at Gate #1>
~~~

### Discipline rules

- The map MUST cite real paths and real component names. No "TBD" and no generic descriptions.
- "Critical existing flows" must list 3-5 user-facing flows the feature could plausibly break (login, dashboard load, billing checkout, etc.). These feed Franco's regression sweep in Phase 3.
- "Protected files" must include any file that is infrastructure (middleware, auth, db client, migrations) — modifying these without explicit user consent should never happen.
- If you cannot infer the stack confidently (e.g., empty repo, unknown framework), write that in "Open questions" and halt rather than guessing.
- Keep the whole file under ~200 lines. This is a map, not an audit.
```

- [ ] **Step 2: Verify the section was added correctly**

Run: `grep -n "Codebase Mapping Mode" C:\Users\regid\Desktop\noxadevteam-plugin\commands\agents\bryl.md`
Expected: one match on the new section header.

Run: `grep -c "^## " C:\Users\regid\Desktop\noxadevteam-plugin\commands\agents\bryl.md`
Expected: at least 8 (the original sections plus the new one).

- [ ] **Step 3: Commit**

```
git -C "C:\Users\regid\Desktop\noxadevteam-plugin" add commands/agents/bryl.md
git -C "C:\Users\regid\Desktop\noxadevteam-plugin" commit -m "Add Codebase Mapping Mode to Bryl persona for /noxa-extend Phase 0"
```

---

## Task 2: Extend verify-and-fix-loop skill to accept regression_flows

**Files:**
- Modify: `skills/verify-and-fix-loop.md`

- [ ] **Step 1: Add `regression_flows` to the "Inputs the caller must provide" list**

Find the "Inputs the caller must provide" section (around line 17 in `skills/verify-and-fix-loop.md`). Replace the existing block:

```markdown
## Inputs the caller must provide

- `slug` — feature slug; artifacts live under `.noxa/<slug>/`.
- `target` — what to verify: changed files (`git diff --stat`), a branch, or a path set.
- `plan` — path to `.noxa/<slug>/plan.md` **if it exists** (gives expected behavior, user
  flow, test scenarios). If absent, the caller supplies a short "expected behavior" brief.
- `cap` — max rounds (default **3**).
```

…with:

```markdown
## Inputs the caller must provide

- `slug` — feature slug; artifacts live under `.noxa/<slug>/`.
- `target` — what to verify: changed files (`git diff --stat`), a branch, or a path set.
- `plan` — path to `.noxa/<slug>/plan.md` **if it exists** (gives expected behavior, user
  flow, test scenarios). If absent, the caller supplies a short "expected behavior" brief.
- `cap` — max rounds (default **3**).
- `regression_flows` *(optional)* — list of critical existing user flows that must continue
  to work after the new code lands. Each entry is a short name + entry route (e.g.
  `"login: /auth/sign-in"`). Sourced from `codebase-map.md` when invoked by `/noxa-extend`.
  If empty/omitted, the runtime lane runs only the new-feature flows (the default for
  `/noxa-build` and `/noxa-verify`).
```

- [ ] **Step 2: Document the two test groups in the Runtime Lane / Functional lane**

Find the "Functional / QA lane — Franco" section (around line 117). Replace this block:

```markdown
**Functional / QA lane — Franco (model: sonnet):**
- Spawn Franco with the running base URL + diff + plan scenarios. Franco uses Playwright
  MCP to drive interactions (click/fill/type), then captures `browser_console_messages` and
  `browser_network_requests`, and verifies each flow completes. Read `commands/agents/franco.md`.
- Verify flows behave correctly; enumerate edge cases (input/state/network). Each runtime
  failure → a finding (`source: runtime`/`franco-qa`, `category: ui-interaction|functional`).
```

…with:

```markdown
**Functional / QA lane — Franco (model: sonnet):**
- Spawn Franco with the running base URL + diff + plan scenarios. Franco uses Playwright
  MCP to drive interactions (click/fill/type), then captures `browser_console_messages` and
  `browser_network_requests`, and verifies each flow completes. Read `commands/agents/franco.md`.
- Franco drives **two test groups**:
  - **Group A — New feature flows** (always): from `plan.md` "User Flow" / "Test scenarios"
    and the changed components/routes. Failures → `category: ui-interaction|functional`.
  - **Group B — Regression flows** (only when `regression_flows` is non-empty): drive each
    entry through its happy path. Any console error, failed network request (4xx/5xx), or
    broken interaction → finding with `category: regression` and **severity P1 minimum**.
    A regression escalates above any same-evidence non-regression issue because it means
    we broke something users already trusted.
```

- [ ] **Step 3: Add the regression rule to the Triage and Gate sections**

Find the "② TRIAGE — Bryl" section (around line 158). At the end of the bullet list inside that section, add a new bullet:

```markdown
- **Regression floor:** any finding with `category: regression` has minimum severity **P1**.
  If a lane reported it lower, Bryl raises it. SLC never demotes; the regression rule is the
  same — only ever escalates.
```

Then find the "③ GATE — deliver or keep fixing" section (around line 168). Replace this block:

```markdown
The feature is **GREEN** when ALL of:
- Zero `P0` and zero `P1` findings remain `open`/`reopened`.
- Static lane passes (typecheck + lint + build).
- Runtime lane passes (no console errors, no failed requests, flows complete) — OR
  `runtime_available: false` (then the report flags runtime as unverified).
- Visual review has no `open` P0/P1 `ui-visual` findings — OR `runtime_available: false`.
```

…with:

```markdown
The feature is **GREEN** when ALL of:
- Zero `P0` and zero `P1` findings remain `open`/`reopened`.
- Static lane passes (typecheck + lint + build).
- Runtime lane passes (no console errors, no failed requests, flows complete) — OR
  `runtime_available: false` (then the report flags runtime as unverified).
- Visual review has no `open` P0/P1 `ui-visual` findings — OR `runtime_available: false`.
- **Zero `open` findings with `category: regression`** — a regression keeps the feature
  red even if all new-feature findings are clean. Only applies when `regression_flows`
  was provided.
```

- [ ] **Step 4: Add regression category to the findings-ledger field rules**

Find the "Field rules" list (around line 64). Replace this line:

```markdown
- `category` — `ui-visual | ui-interaction | functional | backend | security | static`.
```

…with:

```markdown
- `category` — `ui-visual | ui-interaction | functional | backend | security | static | regression`.
```

- [ ] **Step 5: Update the verify-report template to surface regressions**

Find the `verify-report.md` template (around line 210). Inside the template, after the "What was fixed (this run)" section, add this new section:

```markdown
## Regressions caught (only when regression_flows provided)
- F-00x [P1] <flow name> @ <location> — <what broke> → <fix applied> (round <r>)
- (or: "None — all regression flows passed.")
```

- [ ] **Step 6: Verify the skill changes**

Run: `grep -n "regression_flows" C:\Users\regid\Desktop\noxadevteam-plugin\skills\verify-and-fix-loop.md`
Expected: at least 4 matches (Inputs, Functional lane Group B, Gate condition, comment in template).

Run: `grep -n "category: regression" C:\Users\regid\Desktop\noxadevteam-plugin\skills\verify-and-fix-loop.md`
Expected: at least 2 matches.

- [ ] **Step 7: Commit**

```
git -C "C:\Users\regid\Desktop\noxadevteam-plugin" add skills/verify-and-fix-loop.md
git -C "C:\Users\regid\Desktop\noxadevteam-plugin" commit -m "Extend verify-and-fix-loop to support regression_flows input"
```

---

## Task 3: Create commands/noxa-extend.md (the orchestrator)

**Files:**
- Create: `commands/noxa-extend.md`

This is the biggest task — the command file is roughly 300 lines. Build it incrementally across the steps below.

- [ ] **Step 1: Create the file with frontmatter and header**

Create `commands/noxa-extend.md` with this initial content:

```markdown
---
description: Add a new feature to an EXISTING codebase — maps what's there first, enforces strict reuse, and regression-tests existing critical flows
allowed-tools: Agent, Read, Edit, Write, Grep, Glob, AskUserQuestion, Bash(git:*), Bash(ls:*), Bash(mkdir:*), Bash(npx:*), Bash(npm:*), Bash(tsc:*)
argument-hint: <feature description in quotes>
---

# /noxa-extend — Brownfield feature pipeline

You are orchestrating Noxa's Dev Team across 3 phases against an EXISTING codebase. The user's feature request is in `$ARGUMENTS`.

This command differs from `/noxa-build` in three ways:
1. A new **Phase 0** maps the existing codebase before any planning.
2. The Plan and Execute phases enforce strict reuse (no recreating what exists).
3. The Verify lane includes a **regression sweep** on critical existing flows.

If `$ARGUMENTS` is empty, ask via `AskUserQuestion`: "What feature would you like to add to the existing codebase? (one sentence)".

## Slug derivation
`slug` = lowercase, kebab-case version of the feature description, truncated to ~40 chars at a word boundary.
Example: `"Add team invitations to the org settings page"` → `add-team-invitations-to-org-settings`.

## Orchestration vocabulary

- **STEP** (0-7): orchestrator stages.
- **PHASE** (0-3): the 4 pipeline phases referenced in subagent prompts.

Mapping:
- STEP 0 Initialize — pre-phase
- STEP 1 → **PHASE 0** Map (Bryl, Codebase Mapping Mode)
- STEP 2 Gate #1 — human checkpoint
- STEP 3 → **PHASE 1** Plan (Bryl, extend-aware Planning Mode)
- STEP 4 Gate #2 — human checkpoint
- STEP 5 → **PHASE 2** Execute (Jazelei + Omhar, strict reuse)
- STEP 6 → **PHASE 3** Verify & Fix loop (with regression sweep)
- STEP 7 Final Report — post-phase
```

- [ ] **Step 2: Add STEP 0 Initialize**

Append to `commands/noxa-extend.md`:

```markdown

---

## STEP 0 — Initialize

1. Create directories:
   - `mkdir -p .noxa/<slug>/inputs`
   - `mkdir -p .noxa/<slug>/artifacts`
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
```

- [ ] **Step 3: Add STEP 1 Phase 0 Map**

Append:

```markdown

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

           Follow your Codebase Mapping Mode procedure EXACTLY:
             1. Run pre-flight (read feature.md, git ls-files, package.json, schemas,
                auth touchpoints, design tokens, sample 3-5 source files)
             2. Produce .noxa/<slug>/codebase-map.md per the exact skeleton in your persona

           The 'Critical existing flows' and 'Protected files' sections MUST be present
           and non-empty — they drive Phase 2 enforcement and Phase 3 regression sweeps.

           Return: path to codebase-map.md + a 5-line summary."
})
~~~

Read `.noxa/<slug>/codebase-map.md` after Bryl returns.
```

- [ ] **Step 4: Add STEP 2 Gate #1**

Append:

```markdown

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
  - **Cancel** — halt; .noxa/<slug>/ preserved

If **Revise**:
- Ask: "What did Bryl miss in the codebase map?"
- Re-spawn Bryl with: original prompt + revision notes + "Update .noxa/<slug>/codebase-map.md in place."
- Re-display, re-ask.
- After 3 revise cycles, ask: "Continue revising or cancel?"

If **Cancel**:
- Output: "Pipeline cancelled. Artifacts preserved at .noxa/<slug>/."
- Halt.

If **Approve**: continue to STEP 3.
```

- [ ] **Step 5: Add STEP 3 Phase 1 Plan (with protected-files hard rail)**

Append:

```markdown

---

## STEP 3 — Phase 1: Plan (Bryl, opus, extend-aware)

Spawn Bryl as a subagent in **Planning Mode**, but pass the codebase map as additional input:

~~~
Agent({
  description: "Bryl planning extension <slug>",
  model: "opus",
  prompt: "<read commands/agents/bryl.md and follow it>

           You are invoked in PLANNING MODE for /noxa-extend Phase 1.

           Feature:       <$ARGUMENTS>
           Inputs:        .noxa/<slug>/inputs/feature.md  (read it)
           Codebase map:  .noxa/<slug>/codebase-map.md   (read it FIRST — it is the
                          source of truth for what already exists)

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

           Return: path to plan.md + a 5-line summary."
})
~~~

After Bryl returns:

1. Read `.noxa/<slug>/plan.md`.
2. Read `.noxa/<slug>/codebase-map.md` again and extract the "Protected files" list.
3. **Protected-files hard rail check:** scan `plan.md`'s 'Extension contract' "Files to MODIFY" list against the Protected files list. If any overlap exists, do NOT show the plan to the user — re-spawn Bryl with: original prompt + "Your plan modifies <path>, which is in the codebase-map's Protected files list. Re-plan without touching that file, or escalate it under 'Open questions for the human' so the user can decide."
4. Repeat the rail check up to 3 times. If Bryl can't avoid touching a Protected file after 3 attempts, surface the issue to the user at Gate #2 with the violating file highlighted.
```

- [ ] **Step 6: Add STEP 4 Gate #2**

Append:

```markdown

---

## STEP 4 — Gate #2: Plan review (human checkpoint)

Display to the user:
- Plan summary: scope, # of new components, # of backend tasks, # of files modified, test scenarios.
- **Reuse summary**: count of REUSE / EXTEND / NEW verdicts from the plan.
- **Files to modify**: full list from the Extension contract.
- Path to full plan: `.noxa/<slug>/plan.md`.

Ask via `AskUserQuestion`:
- Question: "Approve plan and proceed with execution?"
- Options:
  - **Approve** — continue to STEP 5
  - **Revise** — describe what to change; re-spawn Bryl with revision notes
  - **Cancel** — halt; .noxa/<slug>/ preserved

If **Revise**:
- Ask: "What would you like changed in the plan?"
- Re-spawn Bryl (Planning Mode) with: original prompt + revision notes + "Update .noxa/<slug>/plan.md in place."
- Re-run the protected-files rail check (STEP 3 step 3).
- Re-display, re-ask.
- After 3 revise cycles, ask: "Continue revising or cancel?"

If **Cancel**:
- Output: "Pipeline cancelled. Artifacts preserved at .noxa/<slug>/."
- Halt.

If **Approve**: continue to STEP 5.
```

- [ ] **Step 7: Add STEP 5 Phase 2 Execute (with strict reuse + halt conditions)**

Append:

```markdown

---

## STEP 5 — Phase 2: Execute (Jazelei + Omhar, sonnet, parallel, strict reuse)

Read `.noxa/<slug>/plan.md` and determine work split:
- `has_frontend_work` = true if "Component breakdown" has any tasks.
- `has_backend_work`  = true if "Backend breakdown"  has any tasks.

Spawn BOTH agents in a SINGLE message (parallel):

~~~
[when has_frontend_work]
Agent({
  description: "Jazelei extending <slug>",
  model: "sonnet",
  prompt: "<read commands/agents/jazelei.md and follow it>

           You are invoked in MODE B (Build) for /noxa-extend Phase 2.

           Plan:          .noxa/<slug>/plan.md           (read fully)
           Codebase map:  .noxa/<slug>/codebase-map.md   (read fully — source of truth
                          for existing patterns, components, design tokens, protected files)

           Your tasks: the 'Component breakdown' section of the plan.

           STRICT MANDATORY skill order, per component:
             1. Skill('code-reuse-auditor')  BEFORE writing each component, passing the
                codebase-map context. If the auditor returns REUSE, you MUST use the
                existing thing — do not write the new file. If it returns NEW-OK, proceed.
                Bypassing this is a halt condition.
             2. Skill('frontend-design')      BEFORE writing any JSX
             3. Write the component

           HARD RAIL: do NOT modify any file in the codebase map's 'Protected files'
           list. If you encounter one, stop and return immediately with an error.

           After all components are written:
             4. Skill('dead-code-detector')
             5. Skill('file-size-guard')

           Output your Mode B template. For each component, cite the auditor verdict
           and quote the codebase-map row that justified the reuse/new decision.
           Return: paths to files written + Build report (Mode B format)."
})

[when has_backend_work]
Agent({
  description: "Omhar extending <slug>",
  model: "sonnet",
  prompt: "<read commands/agents/omhar.md and follow it>

           You are invoked in MODE B (Build) for /noxa-extend Phase 2.

           Plan:          .noxa/<slug>/plan.md           (read fully)
           Codebase map:  .noxa/<slug>/codebase-map.md   (read fully — source of truth
                          for existing schemas, auth patterns, protected files)

           Your tasks: the 'Backend breakdown' section of the plan.

           STRICT MANDATORY skill order, per file:
             1. Skill('code-reuse-auditor')  BEFORE writing, passing codebase-map context.
                REUSE → use existing. NEW-OK → proceed. Bypass is a halt condition.
             2. Write the code (extend existing schemas; never recreate tables already
                listed in codebase-map's 'Existing schemas' section)

           HARD RAIL: do NOT modify any file in the codebase map's 'Protected files'
           list. If you encounter one, stop and return immediately with an error.

           After all files are written:
             3. Skill('dead-code-detector')
             4. Skill('file-size-guard')

           Output your Mode B template. Cite the auditor verdict per file.
           Return: paths to files written + Build report (Mode B format)."
})
~~~

After both return:
- Write `.noxa/<slug>/execution-report.md` consolidating both Build reports.
- Capture `git diff --stat HEAD` and append to the report.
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
```

- [ ] **Step 8: Add STEP 6 Phase 3 Verify & Fix (with regression sweep)**

Append:

```markdown

---

## STEP 6 — Phase 3: Verify & Fix loop (with regression sweep)

This step uses the same `verify-and-fix-loop` engine as `/noxa-build` and `/noxa-verify`,
plus the `regression_flows` parameter so Franco drives existing critical flows in
addition to the new feature's flows.

1. Read `.noxa/<slug>/codebase-map.md` and extract the "Critical existing flows" list.
2. Invoke the engine skill:

~~~
Skill("verify-and-fix-loop")
~~~

Pass it:
- `slug`             = `<slug>`
- `target`           = files from `git diff --stat HEAD` (this run's Execute output)
- `plan`             = `.noxa/<slug>/plan.md`
- `cap`              = 3
- `regression_flows` = <list extracted from codebase-map.md "Critical existing flows">

The skill runs the full detect → triage → fix → re-verify loop. Franco's runtime lane
will drive BOTH new-feature flows (Group A) AND the regression flows (Group B).
Any regression finding has automatic P1-minimum severity. Gate requires zero open
regression findings.

The skill writes `.noxa/<slug>/verify-report.md` and returns:
`GREEN` | `ESCALATE` | `BLOCKED`.

**Runtime availability:** same graceful fallback as other commands — if the app can't be
started, regression sweep is skipped, the report flags it, and the static + QA + security
lanes still run.

**No mid-loop halt:** P0/P1 findings (including regressions) are auto-fixed across rounds.
Exit points are GREEN (deliver), ESCALATE (3 rounds exhausted), or BLOCKED (app won't build).
```

- [ ] **Step 9: Add STEP 7 Final Report**

Append:

```markdown

---

## STEP 7 — Final Report

Read all artifacts:
- `.noxa/<slug>/codebase-map.md`
- `.noxa/<slug>/plan.md`
- `.noxa/<slug>/execution-report.md`
- `.noxa/<slug>/verify-report.md`

Display to the user:

~~~
# /noxa-extend: <slug> — Complete

## Outcome
**Verdict:** GREEN ✓ | ESCALATE ⚠ | BLOCKED ✗   ·   **Verify rounds:** <n>/3
**Runtime verified:** yes | no (<reason>)
**Regression sweep:** passed | <N> flows broken | not run (<reason>)

## What was reused (not built)
[from plan.md "Reuse plan" — each row: new-thing-we-would-have-built → existing-thing-used]

## What was built (new)
- New files: <count>  ·  Lines: +<add>/-<del>
- Frontend: <component count>  ·  Backend: <route/handler count>

## What the team auto-fixed
[from verify-report.md "What was fixed" — each F-id, location, what was wrong, fix applied]

## Regressions caught and fixed
[from verify-report.md "Regressions caught" — each F-id, flow name, what broke, fix applied]
(or: "None — all regression flows passed.")

## Still needs you (ESCALATE only)
[remaining P0/P1 with file:line + suggested fix + what was tried each round]

## Phase artifacts (in .noxa/<slug>/)
- codebase-map.md      — Bryl's read of the existing codebase
- plan.md              — Approved extension plan
- execution-report.md  — Build report (+ reuse audit summary)
- verify-report.md     — Verify & Fix loop result (incl. regression sweep)

## SLC verdict
| Pillar    | Status | Notes |
|-----------|--------|-------|
| Simple    | OK/WARN/FAIL | <reuse ratio — high reuse = simple extension> |
| Lovable   | OK/WARN/FAIL | <visual review result> |
| Complete  | OK/WARN/FAIL | <new-feature states + regression sweep both pass> |

## Suggested next step
- GREEN:    review the diff, then commit + ship
- ESCALATE: address the remaining P0/P1 items, then re-run /noxa-verify <slug>
- BLOCKED:  see verify-report.md — the app couldn't be built/run
~~~
```

- [ ] **Step 10: Add the Failure handling table**

Append:

```markdown

---

## Failure handling

| Failure | Behavior | User sees |
|---|---|---|
| Bryl can't produce codebase-map.md | Halt at Phase 0 | Bryl's error + raw context |
| User REVISEs the map 3 times | Pause at Gate #1 | "Continue or cancel?" |
| Plan proposes touching a Protected file | Auto-reject, re-spawn Bryl (up to 3 retries) | After 3 retries, surfaced at Gate #2 with violating file highlighted |
| User REVISEs the plan 3 times | Pause at Gate #2 | "Continue or cancel?" |
| code-reuse-auditor BYPASSED in Execute | Halt at Phase 2 | execution-report + bypass evidence (file + which existing thing should have been used) |
| Agent modified a Protected file | Halt at Phase 2 | execution-report + protected file path |
| file-size-guard BLOCK unresolved | Halt at Phase 2 | execution-report + blocked file path |
| Verify loop finds P0/P1 bugs (incl. regressions) | Auto-fixed and re-verified (up to 3 rounds) | GREEN report; no manual action needed |
| Bugs unfixable after 3 rounds | ESCALATE at Phase 3 | verify-report.md: remaining items + what was tried |
| Regression flow broken and unfixable | ESCALATE at Phase 3 | verify-report.md flags it as regression, not a new bug |
| App can't be built/run | BLOCKED (or runtime/regression lanes skipped) | verify-report.md: blocker / "runtime not verified" |
```

- [ ] **Step 11: Verify the full file**

Run: `grep -c "^## " C:\Users\regid\Desktop\noxadevteam-plugin\commands\noxa-extend.md`
Expected: 10 (Slug derivation, Orchestration vocabulary, STEP 0, STEP 1, STEP 2, STEP 3, STEP 4, STEP 5, STEP 6, STEP 7, Failure handling — but Slug derivation and Orchestration vocabulary use H2 too, so the count should be ≥ 10).

Run: `grep -n "^## STEP " C:\Users\regid\Desktop\noxadevteam-plugin\commands\noxa-extend.md`
Expected: 8 matches (STEP 0 through STEP 7).

Run: `grep -n "regression_flows" C:\Users\regid\Desktop\noxadevteam-plugin\commands\noxa-extend.md`
Expected: at least 2 matches.

Run: `grep -n "codebase-map.md" C:\Users\regid\Desktop\noxadevteam-plugin\commands\noxa-extend.md`
Expected: at least 8 matches (referenced across many steps).

- [ ] **Step 12: Validate frontmatter**

Open the file and confirm the YAML frontmatter at the top contains exactly:
- `description:` (one line)
- `allowed-tools:` (one line)
- `argument-hint:` (one line)
- A closing `---` line before the content begins.

This must match the structure used by `commands/noxa-build.md` and `commands/noxa-verify.md`.

- [ ] **Step 13: Commit**

```
git -C "C:\Users\regid\Desktop\noxadevteam-plugin" add commands/noxa-extend.md
git -C "C:\Users\regid\Desktop\noxadevteam-plugin" commit -m "Add /noxa-extend command for brownfield feature pipeline"
```

---

## Task 4: Update README.md to document /noxa-extend

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Update the commands table**

In `README.md`, find this block (around lines 47-51):

```markdown
| Command | When | Builds? | Edits your code? |
|---------|------|---------|------------------|
| `/noxa-build "<feature>"` | Build something new | Yes | **Yes** — writes + auto-fixes (loop baked in) |
| `/noxa-verify [target]` | QA code that already exists | No | **Yes** — auto-fixes only |
| `/noxadevteam [target]` | Want a second opinion, no edits | No | No — read-only |
```

Replace with:

```markdown
| Command | When | Builds? | Edits your code? |
|---------|------|---------|------------------|
| `/noxa-build "<feature>"` | Build something new from scratch | Yes | **Yes** — writes + auto-fixes (loop baked in) |
| `/noxa-extend "<feature>"` | Add a feature to an EXISTING codebase | Yes | **Yes** — writes + auto-fixes (with strict reuse + regression sweep) |
| `/noxa-verify [target]` | QA code that already exists | No | **Yes** — auto-fixes only |
| `/noxadevteam [target]` | Want a second opinion, no edits | No | No — read-only |
```

- [ ] **Step 2: Update the line about which commands share the engine**

Find this line (around line 53):

```markdown
`/noxa-build` and `/noxa-verify` share one engine: the **`verify-and-fix-loop` skill**.
```

Replace with:

```markdown
`/noxa-build`, `/noxa-extend`, and `/noxa-verify` share one engine: the **`verify-and-fix-loop` skill**.
```

- [ ] **Step 3: Add an "Extend an existing codebase" usage section**

Find the section starting with `### Verify & fix existing code` (around line 83).

Immediately BEFORE that heading, insert this new section:

```markdown
### Add to an existing codebase (Map → Plan → Execute → Verify & Fix + Regression sweep)

~~~
/noxa-extend "add team invitations to the org settings page"
/noxa-extend "wire Stripe Connect into the existing payouts flow"
~~~

When you already have a working app and want to add a feature *into* it (not from scratch), `/noxa-extend` runs a 4-phase pipeline:

1. **Map** — Bryl (Opus) scans the codebase and writes `.noxa/<slug>/codebase-map.md`: stack, existing schemas, reusable components, design tokens, critical user flows, and protected files (middleware, auth, migrations).
2. **Gate #1** — you approve / revise / cancel the map. If Bryl misread something, fix it here before it taints planning.
3. **Plan** — Bryl writes `plan.md` with two extra sections vs `/noxa-build`: a **Reuse plan** (what we will NOT build) and an **Extension contract** (new files, files-to-modify, files-not-touched). Protected files are blocked at this stage — if the plan tries to touch one, the orchestrator rejects it before you ever see it.
4. **Gate #2** — you approve / revise / cancel the plan.
5. **Execute** — Jazelei + Omhar build with `code-reuse-auditor` running mandatorily before every file write. Bypassing the auditor or touching a Protected file is a halt condition.
6. **Verify & Fix** — the same loop as `/noxa-build`, plus a **regression sweep**: Franco drives the critical existing flows from the codebase map through Playwright. Any regression auto-escalates to P1 minimum severity. GREEN requires zero open regressions.

> **When to use which:** `/noxa-build` for empty/greenfield. `/noxa-extend` for "I have a working app, add this feature without breaking what's there." `/noxa-verify` for "I have code that already exists, just QA + fix it."

```

- [ ] **Step 4: Verify the README changes**

Run: `grep -n "/noxa-extend" C:\Users\regid\Desktop\noxadevteam-plugin\README.md`
Expected: at least 5 matches (table row, engine line, section header, two example invocations).

Run: `grep -n "regression sweep" C:\Users\regid\Desktop\noxadevteam-plugin\README.md`
Expected: at least 2 matches.

- [ ] **Step 5: Commit**

```
git -C "C:\Users\regid\Desktop\noxadevteam-plugin" add README.md
git -C "C:\Users\regid\Desktop\noxadevteam-plugin" commit -m "Document /noxa-extend in README with usage and decision chart"
```

---

## Task 5: Smoke test on a real repo (manual verification)

**Files:**
- None changed — this task is verification only.

The previous tasks produced markdown files for a Claude Code plugin. The only meaningful end-to-end test is to invoke `/noxa-extend` against a real existing codebase and observe whether the pipeline behaves as designed.

- [ ] **Step 1: Reload the plugin (so Claude Code picks up the new command file)**

In a fresh Claude Code session, run:
```
/plugin reload noxadevteam
```
(Or restart Claude Code if reload isn't available.)

Expected: `/noxa-extend` now appears in the slash-command autocomplete list.

- [ ] **Step 2: Pick a small existing test repo**

Either:
- Use any small existing Next.js + Supabase app you have, OR
- Clone a public sample (e.g. the Next.js + Supabase auth starter) into a sandbox directory.

The repo must have: a `package.json`, at least one schema/migration, at least one existing component, and at least one auth-related file.

- [ ] **Step 3: Run /noxa-extend with a small extension request**

In Claude Code, from the test repo directory:
```
/noxa-extend "add a settings page with a 'delete account' button that hits an existing DELETE /api/account endpoint"
```

Use a small request so the smoke test stays bounded.

- [ ] **Step 4: Verify Phase 0 (Map) executes and Gate #1 appears**

Expected within ~2 minutes:
- `.noxa/<slug>/codebase-map.md` exists with all required sections populated (Stack, Existing schemas, Existing patterns, Reusable components, Design tokens, Critical existing flows, Protected files).
- Claude Code prompts you with the Gate #1 `AskUserQuestion`.

If the map is missing sections or the gate doesn't appear, return to Task 1 and check the Bryl persona section, or Task 3 Step 3 (the Phase 0 step in noxa-extend.md).

- [ ] **Step 5: Approve the map and verify Phase 1 (Plan) produces an extend-aware plan**

Choose **Approve** at Gate #1.

Expected within ~3 minutes:
- `.noxa/<slug>/plan.md` exists.
- It contains a "Reuse plan" section with at least one row.
- It contains an "Extension contract" section with explicit "Files to MODIFY" and "Files NOT TOUCHED" lists.
- The "Files NOT TOUCHED" list mirrors the Protected files from `codebase-map.md`.
- Gate #2 prompt appears.

If "Reuse plan" or "Extension contract" sections are missing, return to Task 3 Step 5 (the Phase 1 step in noxa-extend.md) and confirm the spawn-prompt rules.

- [ ] **Step 6: Approve the plan and verify Phase 2 (Execute) honors the reuse audit**

Choose **Approve** at Gate #2.

Expected within ~5 minutes:
- `.noxa/<slug>/execution-report.md` exists.
- It contains a "Reuse audit summary" section.
- `BYPASSED: 0` appears in that section.
- No Protected file appears in `git diff --stat HEAD`.

If a Protected file was modified, the pipeline should have halted — investigate the halt condition logic in Task 3 Step 7.

- [ ] **Step 7: Verify Phase 3 (Verify & Fix) runs the regression sweep**

Expected within ~10 minutes (longer if multiple rounds run):
- `.noxa/<slug>/verify-report.md` exists.
- The report has a "Regressions caught" section (even if it says "None — all regression flows passed.").
- "Runtime verified: yes" if the dev server started, otherwise "no" with a reason.
- Final verdict line: `Verdict: GREEN ✓` (ideal), `ESCALATE ⚠` (some bugs unfixed after 3 rounds), or `BLOCKED ✗` (app wouldn't build).

If the verify-report has no "Regressions caught" section, return to Task 2 Step 5 (the verify-report template change).

- [ ] **Step 8: Verify the Final Report**

Expected: Claude Code displays the STEP 7 final report with all six sections (Outcome, What was reused, What was built, What the team auto-fixed, Regressions caught and fixed, SLC verdict).

- [ ] **Step 9: Document the smoke test outcome**

Note in chat (no need to write a file):
- Did `/noxa-extend` complete end-to-end? Y/N
- If N, which step failed and what was the failure mode?
- Are there any artifacts (codebase-map.md / plan.md / verify-report.md) that look wrong and would benefit from a follow-up tweak?

If everything passed, congratulate yourself — `/noxa-extend` is live and the brownfield workflow is real. If anything failed, open a follow-up task in this plan (or a new mini-plan) to fix the specific failure mode rather than patching blindly.
