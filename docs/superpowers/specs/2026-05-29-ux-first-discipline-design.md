# UX-First Discipline — Gemini-Led Target-User Discovery → Direction → Simplicity QA — Design Spec

**Date:** 2026-05-29
**Author:** OmharRegidor
**Status:** Draft — awaiting user review
**Related:** `commands/agents/gemini.md` (persona, primary change), `commands/agents/franco.md` (new Simplicity QA capability), `commands/agents/jazelei.md` (honors UX directive), `commands/gemini.md` (solo command, routing + tool), `commands/noxa-build.md` (Phase 0 + loop dimension)

---

## 1. Problem

The team has no upfront UX discipline. When the user sets out to build a system, nothing forces the question **"who is this for?"** before code is written. In `/noxa-build`, Bryl plans and Jazelei builds; Gemini (the UI/UX Designer) only appears at the *end* of the verify-and-fix loop as a visual reviewer — judging polish after the interaction model is already baked in. And "is this the simplest possible path for the user?" is never explicitly tested: Franco's QA covers test coverage and edge cases, not whether a real target user can accomplish their goal *without questioning what to do*.

The user wants the UI/UX agent to **own the front of the process**: pin down the target user, design the journey for *those* people, tell the frontend engineer exactly what to build, and have QA verify the result is the simplest possible experience — so users never have to ask "what do I do here?"

Decision: do NOT build a new command. Add a **UX Discovery & Direction** capability to **Gemini** (Senior UI/UX Designer) — invoked standalone via `/gemini` and wired as an upfront phase in `/noxa-build` — plus a **Simplicity QA** capability to **Franco**, and a small change so **Jazelei** honors the resulting directive.

---

## 2. Design choices (locked during brainstorming)

| Decision | Choice | Rationale |
|---|---|---|
| Where it lives | A new **Mode D** in Gemini's persona, invoked standalone via `/gemini` **and** wired as Phase 0 of `/noxa-build` | User chose "Gemini mode + pipeline" — most reusable, covers both ways they work |
| Intake rigor | **Hard gate + structured intake** — Gemini refuses to design or hand off until the target-user profile is captured; never guesses the user | User chose maximum strictness |
| Gemini's role in build | Gemini **directs**; Jazelei **implements**. In Mode D, Gemini does not write the UI itself — it dispatches Jazelei via the Agent tool | User: "it will tell the frontend engineer what to do" |
| Standalone flow shape | **Loop**: discover → map → direct (dispatch Jazelei) → Simplicity QA (dispatch Franco) → fix → re-verify | User wants the full UX→FE→QA loop, mirroring Franco's Mode D |
| Simplicity QA | Franco **task-walks the live app as the target persona via Playwright**, scored against a "Don't Make Me Think" clarity rubric; confusion points become findings | User chose live task-walk + rubric |
| Success exit | Franco's Simplicity QA reports zero P0/P1 confusion points (`SIMPLE ✓`) | User's stop condition: "user not to question what to do" |
| Failure exit (safety cap) | **3 rounds**, then `ESCALATE ⚠` with per-round history | Matches Franco Mode D and verify-and-fix-loop caps |
| Pipeline simplicity QA | **Folded into the existing verify-and-fix loop** as a clarity dimension of Franco's functional lane (choice A) — one loop, one gate | Avoids a second orchestration; reuses proven machinery |
| Pipeline trigger | Phase 0 runs **only when the feature is UI-facing**; backend-only features skip to Bryl | Avoids friction on non-UI work |
| Version bump | `1.3.0` → `1.4.0` | Backward-compatible feature addition |

---

## 3. Trigger — how Gemini picks Mode D vs. Review mode

The `/gemini` solo command currently routes to a UI/UX review (Mode A) or, on a build/improve request, produces UI code itself (Mode B). Mode D becomes the **new front door for generative work**:

- **Create / design / build intent → Mode D (UX Discovery & Direction).** Examples: "build a checkout flow", "design a dashboard for X", "I'm building a system to do Y", "make a signup page".
- **File path or explicit "review" intent → Mode A (existing UI/UX audit).** Examples: "/gemini src/Cart.tsx", "/gemini review the landing page".
- **Ambiguous → Gemini asks ONE disambiguating question:** "Do you want me to review existing UI, or design and build something new? If building, what's the system and who is it for?"

Mode B (Gemini writing UI code directly) is retained for the narrow case where the target user is *already* established and the user explicitly asks Gemini itself to produce a snippet/prototype — but the default generative path is now Mode D, which routes implementation to Jazelei.

---

## 4. The structured target-user intake (the hard gate)

Defined ONCE in Gemini's persona so both the standalone command and the pipeline orchestrator use the identical question set. Gemini **refuses to produce a journey, a directive, or any dispatch until every field is captured** — if the user skips a field, Gemini asks; it never invents the user.

Captured fields:

1. **Primary user persona** — who they are (role, familiarity with the domain).
2. **Primary job-to-be-done** — what they came to accomplish (the core goal).
3. **Usage context** — device(s), environment, frequency (e.g. "on mobile, in a warehouse, many times a day").
4. **Tech proficiency** — novice → power user; sets the bar for how self-evident the UI must be.
5. **Accessibility / constraints** — a11y needs, locale/language, low bandwidth, regulatory, etc.

Gemini may propose sensible defaults *as suggestions inside the question* (so the user can confirm quickly) but a confirmed answer is required — a proposed default is not an answer.

---

## 5. The Mode D loop (standalone `/gemini`)

Runs rounds `1..3` after discovery. Each round = DISPATCH BUILD/FIX → SIMPLICITY QA → ROUTE.

```
PRE-LOOP (once):

① DISCOVER (Gemini) — HARD GATE
   - Ask the structured intake (Section 4) via AskUserQuestion.
   - Refuse to continue until the target-user profile is complete. Never guess.

② MAP (Gemini)
   - Build the USER JOURNEY for that persona: the key flows, the goal of each,
     and the SIMPLEST possible path to each goal (minimal steps, obvious next action).
   - Name a reference anchor (Linear / Stripe / Vercel / …).
   - Define the success criterion per journey goal:
     "the target user completes this goal without instructions, hesitation, or recall."

③ DIRECT (Gemini)
   - Write the UX DIRECTIVE (Section 6) and dispatch Jazelei (Agent tool → Mode B — Build)
     to implement it.

LOOP — rounds 1..3:

④ SIMPLICITY QA (Gemini dispatches Franco, Agent tool → Franco Mode E)
   - Franco task-walks the live app as the persona; returns confusion points (Section 7).

⑤ ROUTE (Gemini)
   - Zero P0/P1 confusion points → exit SIMPLE ✓. Write the UX Direction Report.
   - Confusion points remain → dispatch Jazelei (Agent tool → Mode C — Fix) with each
     confusion point + the specific simplification, then re-run ④.

After round 3 still not simple → exit ESCALATE ⚠ with per-round history.
```

### Exit conditions

- **SIMPLE ✓** — Franco's Simplicity QA finds zero P0/P1 confusion points across the journey. The defining success signal.
- **ESCALATE ⚠** — 3 rounds exhausted, confusion points persist. Gemini reports each round's findings, the simplification attempted, and why it didn't land.
- **BLOCKED ✗** — the app can't be started (no dev server / missing env), so the live task-walk can't run. Gemini falls back to a static directive + heuristic review and flags that live simplicity verification was unavailable (same graceful-degradation philosophy as the verify-and-fix loop's runtime lane).

### Why Gemini directs rather than codes

The user's model is "UX tells the frontend engineer what to do." Keeping Gemini as the **director** (and Jazelei as the **implementer**) keeps each agent in its lane, reuses Jazelei's Mode B/C, and means the simplicity loop is driven by the design authority while the code authority writes the code.

---

## 6. The UX Directive (Gemini → Jazelei handoff artifact)

The concrete instruction Gemini passes to Jazelei. Inline in the Agent prompt for standalone; written to `.noxa/<slug>/inputs/ux-directive.md` in the pipeline (alongside the existing `inputs/feature.md`).

```markdown
## UX Directive — <feature/system>

### Target user (locked)
- Persona: <who>
- Job-to-be-done: <core goal>
- Usage context: <device / environment / frequency>
- Tech proficiency: <novice … power user>
- Accessibility / constraints: <a11y, locale, bandwidth, …>

### Reference anchor
<Linear / Stripe / … + one-line why this fits this persona>

### User journey (simplest path)
1. <step> → goal: <…> → simplest path: <minimal actions>
2. …

### Interaction model
<the simplest model: what the user sees, the obvious next action at each step,
what is progressive-disclosed vs. shown upfront>

### Do / Don't
- DO: <self-evident affordances, recognition over recall, minimal choices>
- DON'T: <jargon the persona wouldn't know, dead ends, hidden actions, extra steps>

### States to cover
initial / loading / empty / error / success (+ first-time-user state)

### Acceptance criteria (per journey goal)
- The target user completes <goal> without instructions, hesitation, or recall.
- <per-goal measurable clarity criteria>
```

---

## 7. Franco's new capability — **Mode E — Simplicity QA**

Added to `commands/agents/franco.md`, parallel to Modes B/C/D. Distinct from Gemini's *design-craft* review (aesthetics, polish, design-system): Franco tests **behavioral clarity** — can the persona accomplish the journey *unaided*?

**Invoked by:** Gemini Mode D (standalone) and the verify-and-fix loop (pipeline).

**Inputs:** the locked target-user profile, the user journey + per-goal acceptance criteria, the base URL of the running app.

**Procedure:**
1. Role-play the target persona at their stated proficiency level (a novice does not "figure it out").
2. Drive the **live app via Playwright MCP** (`mcp__plugin_playwright_playwright__*`) through each journey step: `browser_navigate`, then `browser_click` / `browser_fill_form` / `browser_type` across states.
3. At each step, score against the **"Don't Make Me Think" clarity rubric**:
   - Obvious next step (the user knows what to do without reading instructions)
   - Minimal choices per step (no decision paralysis)
   - Minimal steps-to-goal (no unnecessary detours)
   - No unexplained jargon (terms the persona wouldn't know)
   - Recognition over recall (nothing the user must remember from a prior screen)
   - Self-evident affordances (clickable things look clickable)
   - Forgiving of errors (mistakes are recoverable, not dead ends)
   - No dead ends (every state has a way forward)
4. Flag each **confusion point** as a finding.

**Severity:** a confusion point that blocks a journey goal = P0/P1; friction that slows but doesn't block = P2/P3.

**Output (findings the caller can route to Jazelei):**

```markdown
## Franco's Simplicity QA — round <n>

**Persona walked:** <persona @ proficiency>
**Journey goals tested:** <list>
**Verdict:** SIMPLE ✓ | CONFUSING ✗ (<count> P0/P1 confusion points)

| severity | journey step | location (file:line, best guess) | what the persona would think/do | rubric item violated | suggested simplification |
|----------|--------------|----------------------------------|---------------------------------|----------------------|--------------------------|
| P0/P1/P2/P3 | <step> | src/...:NN | "<I don't know what to do here>" | <rubric item> | <concrete simpler approach> |

**What worked (clear, unaided):**
- <steps the persona completed without hesitation>
```

Keep it grounded in what was actually driven in the browser — a confusion point is only valid if observed during the task-walk (or, in static fallback, explicitly flagged as un-verified-live).

**Boundary note (added to Franco):** Simplicity QA tests *behavioral clarity / task-completion*, NOT visual design quality, aesthetics, or design-system compliance — those remain Gemini's domain. Franco answers "can the user do it unaided?"; Gemini answers "is it world-class craft?"

---

## 8. Jazelei change — honor an upstream UX Directive

Small, additive change to `commands/agents/jazelei.md`:

- A note in her Behavioral Mindset / Plugins area: **when a UX Directive is present** (passed inline or as `.noxa/<slug>/ux-directive.md`), it is the source of truth for the target user, the journey, and the simplest interaction model — build to it, and treat its per-journey acceptance criteria as **acceptance criteria** for the work.
- A line in **Mode B (Build)** and **Mode C (Fix)**: read the UX Directive first when one is supplied; the "simplest path for the persona" requirement overrides Jazelei's own interaction-model preferences. Confusion points routed from Franco's Simplicity QA are fixed as minimal, targeted simplifications (no scope creep), same as any Mode C finding.

No change to Jazelei's `allowed-tools`.

---

## 9. Command change — `commands/gemini.md`

Two changes:

1. **Add `AskUserQuestion` to `allowed-tools`.** The command currently has `Agent, Read, Grep, Glob, Bash(git:*), Bash(npm:*), Bash(npx:*), Bash(ls:*), Edit, Write, LSP, WebFetch, mcp__plugin_playwright_playwright__*` — it lacks `AskUserQuestion`, which Mode D's hard-gate intake requires. Add it.
2. **Add Mode-D routing instruction.** After the existing "Read @agents/gemini.md" line, add: if `$ARGUMENTS` describes a feature / system / "build" / "design" request (not a file path or a review request), run **Mode D — UX Discovery & Direction Loop**: capture the target-user profile (hard gate), map the journey, dispatch Jazelei with a UX directive, then dispatch Franco for Simplicity QA — looping up to 3 rounds until SIMPLE or escalating. A file path or "review" still runs Mode A.

`Agent` and the Playwright MCP are already present, so no other tool changes.

---

## 10. Pipeline change — `commands/noxa-build.md`

### 10a. New **Phase 0 — UX Discovery** (UI-facing only)

Inserted before STEP 1 (Bryl planning):

1. **Gate on UI-facing work.** Determine `is_ui_facing` from `$ARGUMENTS` (heuristic: mentions page/screen/component/form/flow/dashboard/UI/user-facing, or is plainly a user-facing feature). If clearly backend-only → skip Phase 0 and proceed to Bryl. If ambiguous → ask the user once.
2. **Orchestrator runs the intake.** Because subagents can't prompt the human, the `/noxa-build` orchestrator (which already has `AskUserQuestion`) asks Gemini's structured intake question set (Section 4) directly.
3. **Gemini synthesizes the directive.** Dispatch a Gemini subagent (opus) with the captured answers to produce the user journey + write `.noxa/<slug>/inputs/ux-directive.md` (Section 6 format). Gemini does not need to prompt the user — the answers are handed in.
4. **Downstream consumption:**
   - **Bryl** (STEP 1) reads `ux-directive.md` and incorporates the target user + journey into the plan.
   - **Jazelei** (STEP 3) reads `ux-directive.md` and builds to it.

### 10b. Verify-and-fix loop gains a **clarity dimension**

In STEP 4, Franco's functional lane additionally runs the **Simplicity QA task-walk** (Mode E) against the journey in `ux-directive.md`. Confusion points are merged into `findings.json` like any other finding and routed to Jazelei on the fix pass. The GREEN gate is extended: **GREEN now also requires zero P0/P1 confusion points** (in addition to the existing static/runtime/visual conditions). When `ux-directive.md` is absent (backend-only run, Phase 0 skipped), the clarity dimension is simply not run.

This is **choice A** from brainstorming — reuse the one loop and one gate rather than bolt on a second Gemini-orchestrated loop in the pipeline.

---

## 11. README change

- Document `/gemini <feature/system>` → triggers **UX Discovery & Direction**: Gemini asks who the target user is (hard gate), designs the journey, directs Jazelei to build it, and has Franco run a Simplicity QA — looping until the UX is the simplest possible. `/gemini <file>` still runs a UI/UX review.
- Note Franco's **Simplicity QA** as a QA capability (behavioral clarity / task-completion, distinct from Gemini's design review).
- Note `/noxa-build`'s new **Phase 0 — UX Discovery** for UI-facing features.

---

## 12. Files changed

| File | Status | Approx. lines |
|---|---|---|
| `commands/agents/gemini.md` | Modify | +~80 (Mode D section + intake + mode-selection) + 1 (Boundaries) |
| `commands/agents/franco.md` | Modify | +~55 (Mode E section) + 1 (Boundaries) |
| `commands/agents/jazelei.md` | Modify | +~6 (honor UX directive in mindset + Mode B/C) |
| `commands/gemini.md` | Modify | +1 (allowed-tools: AskUserQuestion) + ~3 (Mode-D routing) |
| `commands/noxa-build.md` | Modify | +~40 (Phase 0) + ~8 (clarity dimension in STEP 4) |
| `README.md` | Modify | +~6 |
| `.claude-plugin/plugin.json` | Modify | +1/-1 (version bump 1.3.0 → 1.4.0) |
| `docs/superpowers/specs/2026-05-29-ux-first-discipline-design.md` | Create | this file |

No new agents, no new commands, no new skills.

---

## 13. Out of scope

- A standalone `/noxa-ux` or `/ux` command (the capability lives in Gemini + the pipeline).
- Gemini writing production UI itself in Mode D (it directs Jazelei; Mode B is retained only for the explicit "already-know-the-user, just give me a snippet" case).
- Franco judging visual design / aesthetics / design-system compliance (stays Gemini's domain — Franco only tests behavioral clarity).
- More than 3 rounds (the cap).
- Persisting target-user profiles across sessions / a reusable persona library (single-invocation; the pipeline persists per-slug in `.noxa/<slug>/`).
- Real user research / live user testing (Franco *simulates* the persona; this is not a substitute for testing with real users).
- Forcing Phase 0 on backend-only `/noxa-build` runs.

---

## 14. Success criteria

When this is live:
1. `/gemini "build a <thing>"` triggers Mode D and **asks who the target user is before anything else** — and won't proceed until answered.
2. Gemini produces a user journey for that persona with a simplest-path definition and a reference anchor.
3. Gemini dispatches Jazelei with a UX Directive (Jazelei builds to it, not to her own guess of the user).
4. Gemini dispatches Franco, who **task-walks the live app as the persona** and returns confusion points scored against the clarity rubric.
5. Confusion points loop back to Jazelei; the loop continues until zero P0/P1 confusion points (`SIMPLE ✓`) or 3 rounds exhaust (`ESCALATE ⚠`).
6. `/gemini src/SomeFile.tsx` still runs the existing UI/UX review (no regression to Mode A).
7. `/noxa-build "<UI feature>"` runs Phase 0 (target-user intake → `ux-directive.md`), Bryl + Jazelei consume the directive, and the verify-and-fix loop's GREEN gate requires zero P0/P1 confusion points.
8. `/noxa-build "<backend-only feature>"` skips Phase 0 with no UX intake friction.

---

## 15. Risks

- **Loop cost:** standalone Mode D spawns Jazelei + Franco per round (up to 3). Mitigation: the 3-round cap; most journeys converge in 1–2 rounds.
- **Mode-detection ambiguity:** Gemini might read a "review" request as a "build" request. Mitigation: the one disambiguating question + clear examples in the persona.
- **Subagent can't prompt the user (pipeline):** the hard-gate intake must be interactive, but Phase 0's Gemini runs as a subagent. Mitigation: the orchestrator runs the intake (it has `AskUserQuestion`) and hands answers to the Gemini subagent for synthesis.
- **Domain overlap (Franco vs. Gemini):** "simplicity" could blur into "design quality." Mitigation: explicit boundary text — Franco tests behavioral clarity / task-completion; Gemini owns visual craft / heuristics.
- **Reproduction dependency:** Simplicity QA needs a running app. Mitigation: BLOCKED exit + static fallback that flags live verification was unavailable.
- **Over-questioning friction:** a strict 5-field intake could feel heavy for tiny tasks. Mitigation: Gemini proposes confirmable defaults inside the questions; pipeline gate skips backend-only work.
