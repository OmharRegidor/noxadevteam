# UX-First Discipline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make Gemini the UX lead who pins down the target user before any build, directs Jazelei to build the simplest journey for that persona, and has Franco run a Simplicity QA — both as a standalone `/gemini` loop and as an upfront phase in `/noxa-build`.

**Architecture:** Add a new **Mode D — UX Discovery & Direction Loop** to Gemini's persona (front door for build/design work, with a hard-gate target-user intake), a new **Mode E — Simplicity QA** to Franco (task-walk the live app as the persona, scored against a clarity rubric), a **UX Directive Rule** so Jazelei builds to the directive, an `AskUserQuestion` permission + routing on the `/gemini` command, a **Phase 0 — UX Discovery** in `/noxa-build` (UI-facing only), and a **clarity dimension** in the `verify-and-fix-loop` skill (Franco's functional lane + an extended GREEN gate). Gemini directs; Jazelei implements.

**Tech Stack:** Markdown persona/command/skill files for a Claude Code plugin. No JS/TS, no build, no test runner — verification is `grep` for expected content + JSON validity + a manual smoke check (matching this repo's existing plan convention, e.g. `2026-05-29-franco-debug-mode.md`).

**Reference spec:** `docs/superpowers/specs/2026-05-29-ux-first-discipline-design.md`

---

## File structure

| File | Status | Responsibility |
|------|--------|----------------|
| `commands/agents/gemini.md` | Modify | Add Mode D (UX Discovery & Direction Loop) + structured intake + mode-selection note + one Boundaries line |
| `commands/agents/franco.md` | Modify | Add Mode E (Simplicity QA) + one Boundaries line |
| `commands/agents/jazelei.md` | Modify | Add UX Directive Rule (mindset) + one line each in Mode B and Mode C |
| `commands/gemini.md` | Modify | Add `AskUserQuestion` to `allowed-tools` + Mode-D routing instruction |
| `commands/noxa-build.md` | Modify | Add STEP 0.5 (Phase 0 — UX Discovery, UI-facing only) + wire `ux-directive.md` into Bryl/Jazelei prompts + pass `ux_directive` to the loop |
| `skills/verify-and-fix-loop.md` | Modify | Add `ux_directive` input + `clarity` category + Franco "Group C — Simplicity walk" + extend the GREEN gate |
| `README.md` | Modify | Document Gemini Mode D, Franco Mode E, and Phase 0 |
| `.claude-plugin/plugin.json` | Modify | Bump version `1.3.0` → `1.4.0` |

> **Note vs. spec:** the spec's file list (§12) omitted `skills/verify-and-fix-loop.md`, but the GREEN gate and Franco's functional lane live in that skill, so §10b (the pipeline clarity gate) cannot be implemented without it. Task 6 covers it. No new agents, commands, or skills are created.

**Commit-then-verify note:** the `verify-and-fix-loop` GREEN gate (Task 6) reads `clarity` findings that Franco's Mode E (Task 2) emits and Jazelei's Mode C (Task 3) consumes — so do Tasks 1–3 before Task 6. Tasks are ordered for this.

---

## Task 1: Add "Mode D — UX Discovery & Direction Loop" to Gemini's persona

**Files:**
- Modify: `commands/agents/gemini.md`

- [ ] **Step 1: Read the file to confirm structure**

Read `commands/agents/gemini.md`. Confirm it has, in order: intro/header blocks, `## Traits`, `## Behavioral Mindset`, `## Focus Areas`, `## Key Actions`, `## Outputs` (with the line "You operate in one of two modes — pick based on the user's intent:" then `### Mode A — Review`, `### Mode B — Build / Improve`, `### Mode C — Visual lane`), `## Boundaries`, `## Deliverables`. You will (a) update the "two modes" intro line and (b) insert Mode D immediately BEFORE `## Boundaries`, and (c) add one Boundaries "Will do" line.

- [ ] **Step 2: Update the Outputs mode-selection intro**

Using the Edit tool, replace this exact line:

```
You operate in one of two modes — pick based on the user's intent:
```

with:

```
You operate in one of several modes — pick based on the user's intent.

**Front door for generative work:** any request to *design* or *build* something new (a UI, feature, screen, system, or flow) runs **Mode D — UX Discovery & Direction Loop** below — you discover the target user first, then direct Jazelei. **Mode A** audits existing UI (a file path or "review" request). **Mode B** is retained only for the narrow case where the target user is already established and the user explicitly asks *you* to produce a snippet/prototype yourself. **Mode C** is the verify-and-fix loop's visual lane.
```

- [ ] **Step 3: Insert the Mode D section before `## Boundaries`**

Using the Edit tool, insert the following block immediately BEFORE the `## Boundaries` heading (right after the Mode C section ends). Insert the content starting at `### Mode D` through the final closing `~~~` — do NOT include any outer fence:

````
### Mode D — UX Discovery & Direction Loop (the front door for build/design work)

When the user asks you to **design or build** something new — a UI, feature, screen, system,
or flow ("build a checkout flow", "design a dashboard for X", "I'm building a system to do
Y") — you do NOT start designing or writing code. You run a target-user-first loop: pin down
who it's for, design the simplest journey for *those* people, **direct Jazelei to build it**,
and have **Franco run a Simplicity QA** — looping up to **3 rounds** until the experience is
the simplest possible, or you escalate. You direct; Jazelei implements. You do not write the
production UI yourself in this mode.

**Mode selection:**
- Create / design / build intent → this mode (UX Discovery & Direction).
- A file path or explicit "review" request → Mode A (UI/UX audit).
- Ambiguous → ask ONE question: "Do you want me to review existing UI, or design and build
  something new? If building, what's the system and who is it for?"

**① DISCOVER — the hard gate (ask via AskUserQuestion; never guess the user):**
You MUST capture the full target-user profile before producing a journey, a directive, or any
dispatch. If the user skips a field, ask — do not invent it. Capture:
- **Primary user persona** — who they are (role, domain familiarity).
- **Primary job-to-be-done** — the core goal they came to accomplish.
- **Usage context** — device(s), environment, frequency.
- **Tech proficiency** — novice → power user (sets how self-evident the UI must be).
- **Accessibility / constraints** — a11y needs, locale/language, low bandwidth, regulatory.
You may propose sensible defaults inside the question so the user can confirm fast — but a
proposed default is not an answer; a confirmed answer is required.

**② MAP — design the journey for that persona:**
- Lay out the key flows, the goal of each, and the **simplest possible path** to each goal
  (minimal steps, an obvious next action at every step).
- Name a **reference anchor** (Linear / Stripe / Vercel / …) and why it fits this persona.
- Set the success criterion per goal: "the target user completes this goal without
  instructions, hesitation, or recall."

**③ DIRECT — write the UX Directive and dispatch Jazelei (via the Agent tool):**
Write the UX Directive (template below), then dispatch Jazelei in Mode B — Build:
~~~
Agent({
  description: "Jazelei building <feature> for <persona>",
  model: "opus",
  prompt: "<read commands/agents/jazelei.md and follow it>

           You are invoked in MODE B — BUILD for a Gemini UX direction session.

           UX Directive (source of truth — build to it; its acceptance criteria are yours):
           <paste the full UX Directive>

           Build the simplest interaction model for this persona. Cover all states
           (initial/loading/empty/error/success). Return: files written + your Mode B report."
})
~~~

**④ SIMPLICITY QA — dispatch Franco (via the Agent tool):**
If you can start a dev server yourself (`npm run dev` / `npx`), do so and pass Franco the URL;
otherwise tell Franco to start it. If no app can run, note that live simplicity verification
was unavailable (exit BLOCKED with the static directive + a heuristic review).
~~~
Agent({
  description: "Franco simplicity QA for <feature> — round <n>",
  model: "sonnet",
  prompt: "<read commands/agents/franco.md and follow it>

           You are invoked in MODE E — SIMPLICITY QA for a Gemini UX direction session.

           Target user:  <persona @ proficiency>
           Journey + per-goal acceptance criteria:
           <paste the journey from the UX Directive>
           Base URL:     <running dev server URL, or 'start it if needed'>

           Task-walk the live app AS this persona via Playwright MCP. Score each step against
           the clarity rubric. Return confusion points (one row each) per your Mode E output."
})
~~~

**⑤ ROUTE — loop or exit:**
- Franco returns **zero P0/P1 confusion points** → exit **SIMPLE ✓**; write the UX Direction
  Report.
- Confusion points remain → dispatch Jazelei in **Mode C — Fix** with each confusion point +
  the specific simplification, then re-run ④:
~~~
Agent({
  description: "Jazelei simplifying <feature> — round <n>",
  model: "opus",
  prompt: "<read commands/agents/jazelei.md and follow it>

           You are invoked in MODE C — FIX for a Gemini UX direction session.

           Confusion points to resolve (from Franco's Simplicity QA):
           <paste the confusion-point rows: location, journey step, why confusing, suggested
            simplification>

           Apply minimal, targeted simplifications only — no scope creep. Re-run
           Skill('dead-code-detector') + Skill('file-size-guard') on touched files.
           Return: what you changed (file:line) + why it removes the confusion."
})
~~~

**Cap:** after 3 rounds still confusing → exit **ESCALATE ⚠** with per-round history. Never
loop past 3.

**The UX Directive (your handoff to Jazelei):**
~~~
## UX Directive — <feature/system>

### Target user (locked)
- Persona: <who>
- Job-to-be-done: <core goal>
- Usage context: <device / environment / frequency>
- Tech proficiency: <novice … power user>
- Accessibility / constraints: <a11y, locale, bandwidth, …>

### Reference anchor
<Linear / Stripe / … + one-line why it fits this persona>

### User journey (simplest path)
1. <step> → goal: <…> → simplest path: <minimal actions>
2. …

### Interaction model
<what the user sees; the obvious next action at each step; what is progressive-disclosed vs.
shown upfront>

### Do / Don't
- DO: <self-evident affordances, recognition over recall, minimal choices>
- DON'T: <jargon the persona wouldn't know, dead ends, hidden actions, extra steps>

### States to cover
initial / loading / empty / error / success (+ first-time-user state)

### Acceptance criteria (per journey goal)
- The target user completes <goal> without instructions, hesitation, or recall.
- <per-goal measurable clarity criteria>
~~~

**Output — UX Direction Report:**
~~~
## Gemini's UX Direction Report

**Feature/system:** <what was built>
**Verdict:** SIMPLE ✓ | ESCALATE ⚠ | BLOCKED ✗
**Rounds used:** <n>/3

### Target user (locked)
<persona · job-to-be-done · context · proficiency · constraints>

### User journey (simplest path)
<the journey + per-goal acceptance criteria>

### What Jazelei built
<files/components + the interaction model delivered>

### Simplicity QA (Franco)
**Confusion points found → resolved:**
- Round <n>: <confusion point @ location> → <simplification applied>

### If ESCALATE
<per-round history: each round's confusion points + the simplification tried + why it didn't land>

### If BLOCKED
<why the app couldn't run; the static directive + heuristic review delivered instead>
~~~
````

- [ ] **Step 4: Add the Boundaries "Will do" line**

In `commands/agents/gemini.md`, find the `## Boundaries` → `**Will do:**` list. Add this as a new bullet at the END of the "Will do" list (immediately before the `**Will NOT do:**` line):

```
- Lead UX Discovery & Direction (Mode D): capture the target-user profile (hard gate), design the simplest journey, direct Jazelei to build it, and have Franco run a Simplicity QA — looping up to 3 rounds until the UX is the simplest possible. You direct the build; you do not write the production UI yourself in this mode.
```

Do NOT modify the `**Will NOT do:**` list — in particular, "Write or evaluate test cases or test strategy (Franco's domain)" stays (Franco still owns QA; the Simplicity QA is Franco's).

- [ ] **Step 5: Verify**

Run these checks (bash via the Bash tool):
- `grep -c "Mode D — UX Discovery & Direction Loop" commands/agents/gemini.md` — expect 2 (the mode-selection intro reference + the section heading)
- `grep -c "^### Mode " commands/agents/gemini.md` — expect 4 (Mode A, B, C, D)
- `grep -n "the hard gate" commands/agents/gemini.md` — expect 1 match
- `grep -ci "job-to-be-done" commands/agents/gemini.md` — expect 3 (DISCOVER list, UX Directive template, UX Direction Report)
- `grep -n "MODE E — SIMPLICITY QA" commands/agents/gemini.md` — expect 1 match (the Franco dispatch prompt)
- `grep -n "UX Direction Report" commands/agents/gemini.md` — expect 1 match
- `grep -n "Lead UX Discovery & Direction" commands/agents/gemini.md` — expect 1 match (Boundaries)
- Confirm fences are balanced: `grep -c "^~~~" commands/agents/gemini.md` should be an EVEN number (every `~~~` opens/closes a pair).

If any fail, fix and re-verify before committing.

- [ ] **Step 6: Commit**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add commands/agents/gemini.md
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Add Mode D UX Discovery & Direction loop to Gemini persona"
```

---

## Task 2: Add "Mode E — Simplicity QA" to Franco's persona

**Files:**
- Modify: `commands/agents/franco.md`

- [ ] **Step 1: Read the file to confirm structure**

Read `commands/agents/franco.md`. Confirm the modes appear in order: `### Mode B — Test Authoring`, `### Mode C — Runtime verification`, `### Mode D — Debug & Fix Loop`, then `## Boundaries`, `## Deliverables`. You will insert Mode E immediately BEFORE `## Boundaries` (right after Mode D ends), and add one Boundaries "Will do" line.

- [ ] **Step 2: Insert the Mode E section before `## Boundaries`**

Using the Edit tool, insert the following block immediately BEFORE the `## Boundaries` heading. Insert the content from `### Mode E` through the final closing `~~~` — do NOT include any outer fence:

````
### Mode E — Simplicity QA (invoked by Gemini's UX Discovery loop, or the verify-and-fix loop)

When Gemini (or the verify-and-fix loop) hands you a **target-user profile + a user journey +
a running app**, you test **behavioral clarity** — can the target user accomplish the journey
*unaided*? This is distinct from Gemini's design-craft review: you are NOT judging aesthetics,
polish, or design-system compliance. You answer one question: **"can this user do it without
having to ask what to do?"**

**Inputs:** the locked target-user profile, the journey + per-goal acceptance criteria, the
base URL of the running app.

**Procedure:**
1. Role-play the target persona at their stated proficiency — a novice does NOT "figure it
   out"; act with exactly the knowledge that persona has.
2. Drive the **live app via Playwright MCP** (`mcp__plugin_playwright_playwright__*`) through
   each journey step: `browser_navigate`, then `browser_click` / `browser_fill_form` /
   `browser_type` across states. Capture `browser_take_screenshot` at each decision point.
3. At each step, score against the **"Don't Make Me Think" clarity rubric**:
   - Obvious next step (no instructions needed)
   - Minimal choices per step (no decision paralysis)
   - Minimal steps-to-goal (no unnecessary detours)
   - No unexplained jargon (terms the persona wouldn't know)
   - Recognition over recall (nothing to remember from a prior screen)
   - Self-evident affordances (clickable things look clickable)
   - Forgiving of errors (mistakes are recoverable, not dead ends)
   - No dead ends (every state has a way forward)
4. Flag each **confusion point** — a place the persona would hesitate, not know the next
   action, hit a dead end, face jargon, or need recall.

**Severity:** a confusion point that BLOCKS a journey goal = P0/P1; friction that slows but
doesn't block = P2/P3.

**Fallback:** if the app can't be started (no dev server / missing env), do a static walk
(read the components against the journey) and clearly flag that the live task-walk was
unavailable — a static confusion point is lower-confidence.

**Output:**
~~~
## Franco's Simplicity QA — round <n>

**Persona walked:** <persona @ proficiency>
**Journey goals tested:** <list>
**Verdict:** SIMPLE ✓ | CONFUSING ✗ (<count> P0/P1 confusion points)

| severity | journey step | location (file:line, best guess) | what the persona would think/do | rubric item violated | suggested simplification |
|----------|--------------|----------------------------------|---------------------------------|----------------------|--------------------------|
| P0/P1/P2/P3 | <step> | src/...:NN | "<I don't know what to do here>" | <rubric item> | <concrete simpler approach> |

**What worked (clear, unaided):**
- <steps the persona completed without hesitation>
~~~
When invoked by the verify-and-fix loop, return these as rows to merge into `findings.json`
(`category: clarity`, `source: franco-qa`); when invoked by Gemini, return them for Gemini to
route to Jazelei. A confusion point is only valid if observed during the task-walk (or flagged
as static / un-verified-live).
````

- [ ] **Step 3: Add the Boundaries "Will do" line**

In `commands/agents/franco.md`, find `## Boundaries` → `**Will do:**`. Add this as a new bullet at the END of the "Will do" list (immediately before the `**Will NOT do:**` line):

```
- Run a Simplicity QA (Mode E): role-play the target persona and task-walk the live app to verify the user can complete the journey unaided, scoring against a clarity rubric and flagging confusion points. This tests behavioral clarity / task-completion — NOT visual design or aesthetics (those stay Gemini's domain).
```

Do NOT modify the `**Will NOT do:**` list — "Assess visual design, design system, or responsive layout (Gemini's domain)" stays; Mode E tests clarity, not craft.

- [ ] **Step 4: Verify**

Run:
- `grep -n "Mode E — Simplicity QA" commands/agents/franco.md` — expect 1 match
- `grep -c "^### Mode " commands/agents/franco.md` — expect 4 (Mode B, C, D, E)
- `grep -n "Don't Make Me Think" commands/agents/franco.md` — expect 1 match
- `grep -n "category: clarity" commands/agents/franco.md` — expect 1 match
- `grep -n "Run a Simplicity QA" commands/agents/franco.md` — expect 1 match (Boundaries)
- `grep -c "^~~~" commands/agents/franco.md` — expect an EVEN number (balanced fences).

If any fail, fix and re-verify.

- [ ] **Step 5: Commit**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add commands/agents/franco.md
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Add Mode E Simplicity QA to Franco persona"
```

---

## Task 3: Make Jazelei honor an upstream UX Directive

**Files:**
- Modify: `commands/agents/jazelei.md`

- [ ] **Step 1: Read the file to confirm anchors**

Read `commands/agents/jazelei.md`. Confirm: (a) the `## Behavioral Mindset` section contains a `**Universal Screen Adaptability Rule:**` block whose last bullet is "Navigation must have a clear mobile/desktop strategy with a smooth transition between them" and is immediately followed by `## Focus Areas`; (b) `### Mode B — Build / Improve` begins with "When the user asks you to *build*, *improve*, *refactor*, or *implement* UI (not just review), default to Mode B and deliver complete production code, not a critique list."; (c) `### Mode C — Fix` contains the sentence "You own ALL frontend findings this round (`ui-visual`, `ui-interaction`, and frontend `static`/`functional`)."

- [ ] **Step 2: Add the UX Directive Rule to Behavioral Mindset**

Using the Edit tool, find this exact line (the final bullet of the Universal Screen Adaptability Rule):

```
- Navigation must have a clear mobile/desktop strategy with a smooth transition between them
```

Replace it with that same line PLUS the new rule paragraph after it:

```
- Navigation must have a clear mobile/desktop strategy with a smooth transition between them

**UX Directive Rule:** When a **UX Directive** is supplied — passed inline by Gemini, or present at `.noxa/<slug>/inputs/ux-directive.md` — it is the source of truth for the target user, the user journey, and the simplest interaction model: build to it. Its per-journey **acceptance criteria are your acceptance criteria** — the target user must complete each goal without instructions, hesitation, or recall. The directive's "simplest path for the persona" overrides your own interaction-model preferences. When confusion points come back from Franco's Simplicity QA, fix them as minimal, targeted simplifications — no scope creep.
```

- [ ] **Step 3: Add the directive line to Mode B**

Find this exact sentence in `### Mode B — Build / Improve`:

```
When the user asks you to *build*, *improve*, *refactor*, or *implement* UI (not just review), default to Mode B and deliver complete production code, not a critique list.
```

Replace it with that sentence plus a follow-on:

```
When the user asks you to *build*, *improve*, *refactor*, or *implement* UI (not just review), default to Mode B and deliver complete production code, not a critique list.

If a **UX Directive** is supplied (inline from Gemini or `.noxa/<slug>/inputs/ux-directive.md`), read it FIRST and build to it — the target user, journey, and simplest interaction model in the directive are the source of truth, and its acceptance criteria are yours.
```

- [ ] **Step 4: Add `clarity` to Mode C's owned findings**

Find this exact sentence in `### Mode C — Fix`:

```
findings this round (`ui-visual`, `ui-interaction`, and frontend `static`/`functional`).
```

Replace it with:

```
findings this round (`ui-visual`, `ui-interaction`, `clarity`, and frontend `static`/`functional`). You may also be dispatched in Mode C by Gemini's UX Discovery loop with **confusion points** from Franco's Simplicity QA — treat each as a finding and apply the minimal simplification that removes the confusion.
```

- [ ] **Step 5: Verify**

Run:
- `grep -n "UX Directive Rule" commands/agents/jazelei.md` — expect 1 match
- `grep -c "ux-directive.md" commands/agents/jazelei.md` — expect 2 (mindset rule + Mode B line)
- `grep -n "clarity\`, and frontend" commands/agents/jazelei.md` — expect 1 match (Mode C list)
- `grep -n "confusion points" commands/agents/jazelei.md` — expect 1 match (Mode C)
- `grep -c "^### Mode " commands/agents/jazelei.md` — expect 3 (unchanged: Mode A, B, C)

If any fail, fix and re-verify.

- [ ] **Step 6: Commit**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add commands/agents/jazelei.md
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Make Jazelei honor an upstream UX directive (build + fix modes)"
```

---

## Task 4: Wire the `/gemini` command — AskUserQuestion permission + Mode-D routing

**Files:**
- Modify: `commands/gemini.md`

- [ ] **Step 1: Read the current command file**

Read `commands/gemini.md`. Confirm the frontmatter line is exactly:

```
allowed-tools: Agent, Read, Grep, Glob, Bash(git:*), Bash(npm:*), Bash(npx:*), Bash(ls:*), Edit, Write, LSP, WebFetch, mcp__plugin_playwright_playwright__*
```

and that the body contains the line: "Read @agents/gemini.md for your full instructions. Apply those instructions to review the target. Keep your response concise and actionable — only flag real issues."

- [ ] **Step 2: Add `AskUserQuestion` to allowed-tools**

Using the Edit tool, replace the frontmatter line:

**old_string:**
```
allowed-tools: Agent, Read, Grep, Glob, Bash(git:*), Bash(npm:*), Bash(npx:*), Bash(ls:*), Edit, Write, LSP, WebFetch, mcp__plugin_playwright_playwright__*
```

**new_string:**
```
allowed-tools: Agent, AskUserQuestion, Read, Grep, Glob, Bash(git:*), Bash(npm:*), Bash(npx:*), Bash(ls:*), Edit, Write, LSP, WebFetch, mcp__plugin_playwright_playwright__*
```

- [ ] **Step 3: Add the Mode-D routing instruction**

Using the Edit tool, find this exact line:

```
Read @agents/gemini.md for your full instructions. Apply those instructions to review the target. Keep your response concise and actionable — only flag real issues.
```

Replace it with that line plus the routing block:

```
Read @agents/gemini.md for your full instructions. Apply those instructions to review the target. Keep your response concise and actionable — only flag real issues.

**If `$ARGUMENTS` describes a feature, system, or a request to *design* or *build* something** (not a file path or a "review" request), do NOT run a review — run **Mode D — UX Discovery & Direction Loop** from your persona: ask who the target user is via `AskUserQuestion` (hard gate — never guess), map the simplest journey for that persona, dispatch Jazelei (Agent tool, Mode B) with a UX Directive, then dispatch Franco (Agent tool, Mode E) for a Simplicity QA — looping up to 3 rounds until the UX is the simplest possible (`SIMPLE ✓`) or you escalate. A file path or explicit "review" still runs your UI/UX review (Mode A). If the intent is ambiguous, ask once: review existing UI, or design/build something new?
```

- [ ] **Step 4: Verify**

Run:
- `grep -n "allowed-tools: Agent, AskUserQuestion," commands/gemini.md` — expect 1 match
- `grep -n "Mode D — UX Discovery & Direction Loop" commands/gemini.md` — expect 1 match
- `grep -n "hard gate — never guess" commands/gemini.md` — expect 1 match
- `grep -n "Mode E" commands/gemini.md` — expect 1 match

If any fail, fix and re-verify.

- [ ] **Step 5: Commit**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add commands/gemini.md
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Route /gemini to Mode D UX discovery on build/design intent"
```

---

## Task 5: Add Phase 0 (UX Discovery) to the `/noxa-build` pipeline

**Files:**
- Modify: `commands/noxa-build.md`

- [ ] **Step 1: Read the file to confirm anchors**

Read `commands/noxa-build.md`. Confirm: (a) the `## Orchestration vocabulary` section has a mapping list beginning "- STEP 0 Initialize  — pre-phase"; (b) `## STEP 0 — Initialize` ends with a `~~~` block, and the next heading is `## STEP 1 — Plan (Bryl, Opus 4.7)`; (c) Bryl's Agent prompt contains the lines "Feature: <$ARGUMENTS>" and "Inputs:  .noxa/<slug>/inputs/feature.md  (read it)"; (d) STEP 3's Jazelei prompt contains "Plan: .noxa/<slug>/plan.md  (read fully)" and "Your tasks: the 'Component breakdown' section."; (e) STEP 4 has a "Pass it:" list ending with "- `cap`   = 3".

- [ ] **Step 2: Add the STEP 0.5 heading to the Orchestration vocabulary mapping**

Using the Edit tool, find:

```
- STEP 0 Initialize  — pre-phase
- STEP 1 → **PHASE 1** Plan (Bryl)
```

Replace with:

```
- STEP 0 Initialize  — pre-phase
- STEP 0.5 UX Discovery (Gemini) — UI-facing only; writes ux-directive.md (pre-phase)
- STEP 1 → **PHASE 1** Plan (Bryl)
```

- [ ] **Step 3: Insert the STEP 0.5 section before STEP 1**

Using the Edit tool, find the STEP 1 heading and the `---` separator immediately before it:

```
---

## STEP 1 — Plan (Bryl, Opus 4.7)
```

Replace with the new STEP 0.5 section inserted before STEP 1 (insert the content from `## STEP 0.5` through the new `## STEP 1` heading; the `~~~` fences below are part of the content):

````
---

## STEP 0.5 — UX Discovery (Gemini, Opus 4.7) — UI-facing features only

The target-user-first discipline, run before planning, **only when the feature involves
user-facing UI**.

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

3. **Dispatch Gemini to synthesize the directive:**
~~~
Agent({
  description: "Gemini UX discovery for <slug>",
  model: "opus",
  prompt: "<read commands/agents/gemini.md and follow it — Mode D, steps ② MAP and ③ DIRECT only>

           You are invoked for /noxa-build Phase 0 — UX Discovery. The target-user profile is
           ALREADY captured (below) — do NOT ask the user anything; synthesize from it.

           Target-user profile:
           <paste the five captured fields>

           Feature: <$ARGUMENTS>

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

## STEP 1 — Plan (Bryl, Opus 4.7)
````

- [ ] **Step 4: Wire the UX directive into Bryl's planning prompt**

Using the Edit tool, find this exact pair of lines in Bryl's Agent prompt:

```
           Feature: <$ARGUMENTS>
           Inputs:  .noxa/<slug>/inputs/feature.md  (read it)
```

Replace with:

```
           Feature: <$ARGUMENTS>
           Inputs:  .noxa/<slug>/inputs/feature.md  (read it)
                    .noxa/<slug>/inputs/ux-directive.md  (read it IF it exists — the locked target user + journey to plan around; fold it into scope and the User Flow)
```

- [ ] **Step 5: Wire the UX directive into Jazelei's execute prompt**

Using the Edit tool, find this exact pair of lines in STEP 3's Jazelei prompt:

```
           Plan: .noxa/<slug>/plan.md  (read fully)
           Your tasks: the 'Component breakdown' section.
```

Replace with:

```
           Plan: .noxa/<slug>/plan.md  (read fully)
           UX Directive: .noxa/<slug>/inputs/ux-directive.md  (read it IF it exists — build the simplest interaction model for the target user; its acceptance criteria are yours)
           Your tasks: the 'Component breakdown' section.
```

- [ ] **Step 6: Pass `ux_directive` to the verify-and-fix loop**

Using the Edit tool, find this exact block in STEP 4:

```
Pass it:
- `slug`  = `<slug>`
- `target` = the files from `git diff --stat HEAD` (this run's Execute output)
- `plan`  = `.noxa/<slug>/plan.md`
- `cap`   = 3
```

Replace with:

```
Pass it:
- `slug`  = `<slug>`
- `target` = the files from `git diff --stat HEAD` (this run's Execute output)
- `plan`  = `.noxa/<slug>/plan.md`
- `ux_directive` = `.noxa/<slug>/inputs/ux-directive.md` (pass it IF it exists — enables the clarity / simplicity lane: Franco task-walks the journey as the target persona; GREEN then requires zero P0/P1 confusion points)
- `cap`   = 3
```

- [ ] **Step 7: Verify**

Run:
- `grep -n "STEP 0.5 — UX Discovery" commands/noxa-build.md` — expect 1 match (the section heading)
- `grep -c "STEP 0.5" commands/noxa-build.md` — expect 2 (vocabulary mapping + heading)
- `grep -n "is_ui_facing" commands/noxa-build.md` — expect 1 match
- `grep -c "ux-directive.md" commands/noxa-build.md` — expect at least 5 (STEP 0.5 dispatch + STEP 0.5 read-back + Bryl input + Jazelei input + loop input)
- `grep -n "ux_directive" commands/noxa-build.md` — expect 1 match (loop input)
- `grep -c "^## STEP " commands/noxa-build.md` — expect 7 (STEP 0, 0.5, 1, 2, 3, 4, 5)
- `grep -c "^~~~" commands/noxa-build.md` — expect an EVEN number (balanced fences).

If any fail, fix and re-verify.

- [ ] **Step 8: Commit**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add commands/noxa-build.md
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Add Phase 0 UX Discovery to /noxa-build and wire the UX directive downstream"
```

---

## Task 6: Add the clarity / simplicity dimension to the verify-and-fix loop

**Files:**
- Modify: `skills/verify-and-fix-loop.md`

- [ ] **Step 1: Read the file to confirm anchors**

Read `skills/verify-and-fix-loop.md`. Confirm: (a) "## Inputs the caller must provide" ends with the `regression_flows` bullet (the lines about "the default for `/noxa-build` and `/noxa-verify`."), immediately followed by `## Outputs`; (b) the `findings.json` "Field rules" list has the line "- `category` — `ui-visual | ui-interaction | functional | backend | security | static | regression`."; (c) the "**Functional / QA lane — Franco**" subsection has "**Group A — New feature flows**" and "**Group B — Regression flows**"; (d) the "### ③ GATE" section's bullet list contains the regression bullet ending "Only applies when `regression_flows` was provided."

- [ ] **Step 2: Add the `ux_directive` input**

Using the Edit tool, find this exact text (the end of the `regression_flows` bullet):

```
  If empty/omitted, the runtime lane runs only the new-feature flows (the default for
  `/noxa-build` and `/noxa-verify`).
```

Replace with:

```
  If empty/omitted, the runtime lane runs only the new-feature flows (the default for
  `/noxa-build` and `/noxa-verify`).
- `ux_directive` *(optional)* — path to `.noxa/<slug>/inputs/ux-directive.md` (the target-user
  profile + journey + per-goal acceptance criteria, from `/noxa-build` Phase 0). When present,
  Franco adds a **Simplicity walk** (Mode E) to the functional lane and the gate requires zero
  open P0/P1 `clarity` findings. If omitted, the simplicity lane does not run.
```

- [ ] **Step 3: Add `clarity` to the category field rule**

Using the Edit tool, replace:

```
- `category` — `ui-visual | ui-interaction | functional | backend | security | static | regression`.
```

with:

```
- `category` — `ui-visual | ui-interaction | functional | backend | security | static | regression | clarity`.
```

- [ ] **Step 4: Add "Group C — Simplicity walk" to Franco's functional lane**

Using the Edit tool, find this exact block (the end of Group B):

```
  - **Group B — Regression flows** (only when `regression_flows` is non-empty): drive each
    entry through its happy path. Any console error, failed network request (4xx/5xx), or
    broken interaction → finding with `category: regression` and **severity P1 minimum**.
    A regression escalates above any same-evidence non-regression issue because it means
    we broke something users already trusted.
```

Replace with that block plus Group C:

```
  - **Group B — Regression flows** (only when `regression_flows` is non-empty): drive each
    entry through its happy path. Any console error, failed network request (4xx/5xx), or
    broken interaction → finding with `category: regression` and **severity P1 minimum**.
    A regression escalates above any same-evidence non-regression issue because it means
    we broke something users already trusted.
  - **Group C — Simplicity walk** (only when `ux_directive` is provided): Franco runs his
    **Mode E — Simplicity QA** — role-plays the target persona from `ux_directive` and
    task-walks the journey, scoring each step against the clarity rubric. Each confusion point
    → finding with `category: clarity`, `source: franco-qa`, severity by how badly it blocks
    the goal (blocking = P0/P1; non-blocking friction = P2/P3).
```

- [ ] **Step 5: Extend the GREEN gate with the clarity condition**

Using the Edit tool, find this exact block in "### ③ GATE":

```
- **Zero `open` findings with `category: regression`** — a regression keeps the feature
  red even if all new-feature findings are clean. Only applies when `regression_flows`
  was provided.
```

Replace with that block plus the clarity condition:

```
- **Zero `open` findings with `category: regression`** — a regression keeps the feature
  red even if all new-feature findings are clean. Only applies when `regression_flows`
  was provided.
- **Zero `open` P0/P1 findings with `category: clarity`** — the feature stays red until the
  target persona can complete the journey unaided. Only applies when `ux_directive` was
  provided.
```

- [ ] **Step 6: Verify**

Run:
- `grep -n "ux_directive" skills/verify-and-fix-loop.md` — expect at least 3 (input def + Group C + gate)
- `grep -n "Group C — Simplicity walk" skills/verify-and-fix-loop.md` — expect 1 match
- `grep -c "category: clarity" skills/verify-and-fix-loop.md` — expect at least 2 (Group C + gate)
- `grep -n "regression | clarity" skills/verify-and-fix-loop.md` — expect 1 match (category enum)
- `grep -n "complete the journey unaided" skills/verify-and-fix-loop.md` — expect 1 match (gate)

If any fail, fix and re-verify.

- [ ] **Step 7: Commit**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add skills/verify-and-fix-loop.md
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Add clarity/simplicity dimension to verify-and-fix loop gate"
```

---

## Task 7: Update README and bump plugin version to 1.4.0

**Files:**
- Modify: `README.md`
- Modify: `.claude-plugin/plugin.json`

- [ ] **Step 1: Read the relevant README anchors**

Read `README.md`. Confirm: (a) the team table row for Gemini reads "| 8 | **Gemini** | Senior UI/UX Designer | Visual polish, design system, world-class aesthetics |"; (b) the build section has the line "`/noxa-build` runs a 3-phase pipeline:" followed by a numbered list starting "1. **Plan** — Bryl (Opus 4.7) …"; (c) the "Detects across lanes" bullet contains "**functional** (Franco), and **security** (Custodio)."; (d) the Solo review section has the "**Franco also debugs.**" paragraph.

- [ ] **Step 2: Add UX discovery to the Gemini team-table row**

Using the Edit tool, replace:

```
| 8 | **Gemini** | Senior UI/UX Designer | Visual polish, design system, world-class aesthetics |
```

with:

```
| 8 | **Gemini** | Senior UI/UX Designer | UX discovery, visual polish, design system, world-class aesthetics |
```

- [ ] **Step 3: Add the Phase 0 note to the build pipeline list**

Using the Edit tool, find:

```
`/noxa-build` runs a 3-phase pipeline:

1. **Plan** — Bryl (Opus 4.7) writes `.noxa/<slug>/plan.md` with scope, ERD (Mermaid), user flow, component spec, file-by-file tasks, and test scenarios.
```

Replace with:

```
`/noxa-build` runs the pipeline:

0. **UX Discovery** *(UI-facing features only)* — Gemini asks **who the target user is** (a hard gate), then writes `.noxa/<slug>/inputs/ux-directive.md` (target user + simplest journey + acceptance criteria) that Bryl plans around and Jazelei builds to. Backend-only features skip this step.
1. **Plan** — Bryl (Opus 4.7) writes `.noxa/<slug>/plan.md` with scope, ERD (Mermaid), user flow, component spec, file-by-file tasks, and test scenarios.
```

- [ ] **Step 4: Add the clarity lane to the "Detects" bullet**

Using the Edit tool, find:

```
**functional** (Franco), and **security** (Custodio).
```

Replace with:

```
**functional** (Franco), **clarity** (when a UX directive exists, Franco task-walks the journey as the target persona — confusion points keep the feature red until the user can complete it unaided), and **security** (Custodio).
```

- [ ] **Step 5: Add a "Gemini designs UX-first" paragraph to the Solo review section**

Using the Edit tool, find the end of the Franco-also-debugs paragraph:

```
The loop repeats up to 3 rounds and stops when his QA confirms the symptom is gone (or escalates with a per-round history). `/franco <file>` still runs a standard QA review.
```

Replace with that paragraph plus the Gemini paragraph:

```
The loop repeats up to 3 rounds and stops when his QA confirms the symptom is gone (or escalates with a per-round history). `/franco <file>` still runs a standard QA review.

**Gemini designs UX-first.** Give `/gemini` a *feature or system* instead of a file — e.g. `/gemini "build an onboarding flow"` — and it runs **UX Discovery & Direction**: first it asks **who the target user is** (a hard gate — no design happens until the user is known), maps the simplest journey for *those* people, directs Jazelei to build it, then has Franco run a **Simplicity QA** that task-walks the app as that persona and flags anything that would make the user stop and think. The loop repeats up to 3 rounds until the experience is the simplest possible. `/gemini <file>` still runs a standard UI/UX review.
```

- [ ] **Step 6: Bump the version in plugin.json**

In `.claude-plugin/plugin.json`, using the Edit tool, replace:

```
  "version": "1.3.0",
```

with:

```
  "version": "1.4.0",
```

- [ ] **Step 7: Verify**

Run:
- `grep -n "Gemini designs UX-first" README.md` — expect 1 match
- `grep -n "UX Discovery & Direction" README.md` — expect 1 match
- `grep -n "0. \*\*UX Discovery\*\*" README.md` — expect 1 match
- `grep -n "UX discovery, visual polish" README.md` — expect 1 match (team table)
- `grep -n "\"version\": \"1.4.0\"" .claude-plugin/plugin.json` — expect 1 match
- `grep -c "\"version\": \"1.3.0\"" .claude-plugin/plugin.json` — expect 0
- Validate JSON: `node -e "JSON.parse(require('fs').readFileSync('.claude-plugin/plugin.json','utf8')); console.log('valid')"` — expect `valid`.

If any fail, fix and re-verify.

- [ ] **Step 8: Commit both files together (one release unit)**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add README.md .claude-plugin/plugin.json
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Document UX-first discipline in README and bump plugin to 1.4.0"
```

---

## Task 8: Smoke check (manual, user-driven)

**Files:**
- None changed — verification only.

The feature is invoked through `/gemini` (standalone) and `/noxa-build` (pipeline). This check verifies mode-selection, the hard gate, the dispatch chain, and the loop end-to-end.

- [ ] **Step 1: Update the plugin / restart Claude Code**

In Claude Code: `/plugin` → Installed → noxadevteam → Update now. Confirm version reads `1.4.0`. If it doesn't roll over, fully exit Claude Code and reopen (persona/command files are re-read at session start).

- [ ] **Step 2: Verify `/gemini <file>` still reviews (no regression)**

In a project with UI code, run:
```
/gemini src/<some-component>.tsx
```
Expected: Gemini runs the standard UI/UX review (Mode A output). It should NOT ask the target-user intake or enter Mode D for a file path.

- [ ] **Step 3: Verify `/gemini "<build request>"` triggers Mode D + the hard gate**

Run:
```
/gemini "build an onboarding flow"
```
Expected:
- Gemini enters Mode D and **asks who the target user is first** (the five-field intake via AskUserQuestion) — it should NOT start designing or dispatch anyone before the profile is captured.
- If you answer partially, it asks for the missing fields rather than guessing.

- [ ] **Step 4: Verify the direct → QA → loop chain**

Continuing from Step 3, after you provide the target-user profile, expect:
- Gemini maps a journey (with a reference anchor) and **dispatches Jazelei** (subagent spawn) with a UX Directive.
- Gemini then **dispatches Franco** for a Simplicity QA (Franco task-walks as the persona if a dev server is available; static walk + a note if not).
- If Franco reports confusion points, Gemini **dispatches Jazelei again** (Mode C — Fix) and re-runs Franco.
- Final output is "Gemini's UX Direction Report" with `Verdict: SIMPLE ✓` (ideal) or `ESCALATE ⚠` / `BLOCKED ✗`.

If Gemini designs but never dispatches Jazelei/Franco, re-check Task 1 Step 3 (the dispatch prompts) and Task 4 (the command routing).

- [ ] **Step 5: Verify the `/noxa-build` Phase 0 (UI-facing)**

Run (in a runnable frontend project):
```
/noxa-build "add a profile settings page"
```
Expected: the orchestrator runs **STEP 0.5 — UX Discovery** first — asks the target-user intake, then writes `.noxa/<slug>/inputs/ux-directive.md` — before Bryl plans. Confirm the file exists and Bryl's plan references the target user/journey.

- [ ] **Step 6: Verify Phase 0 is skipped for backend-only work**

Run:
```
/noxa-build "add a cron job that purges stale sessions nightly"
```
Expected: no target-user intake; the pipeline goes straight to Bryl's plan (Phase 0 skipped, no `ux-directive.md` written). If it's ambiguous to the orchestrator, it asks once whether there's a UI — that's acceptable; a forced UX intake on a pure backend task is not.

- [ ] **Step 7: Document the smoke-check outcome**

Note in chat (no file needed):
- Did `/gemini <file>` still do a UI/UX review? Y/N
- Did `/gemini "<build>"` enter Mode D and ask the target user FIRST (hard gate held)? Y/N
- Did it dispatch Jazelei, then Franco, and loop on confusion points? Y/N
- Did `/noxa-build "<UI feature>"` run Phase 0 and write `ux-directive.md`? Y/N
- Did `/noxa-build "<backend feature>"` skip Phase 0? Y/N
- Any unexpected behavior?

If the dispatch or gate didn't fire, patch the specific gap (the dispatch prompts in Task 1 / the routing in Task 4 / the Phase 0 block in Task 5) rather than rewriting a whole mode.
