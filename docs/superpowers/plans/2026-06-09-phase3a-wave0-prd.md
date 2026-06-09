# Phase 3A — Wave 0 (PRD + Diagrams) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the team spec-driven for the biggest features — a `write-prd` skill (Manny) and a reusable `diagram` skill (Mermaid), wired into a **T3-only** Wave 0 PRD step that Bryl's plan then builds on.

**Architecture:** Two new `skills/*.md` files plus targeted edits to the Manny and Bryl personas and the two orchestrators. Manny writes `.noxa/<slug>/inputs/prd.md` via the orchestrator's Wave 0 dispatch (gated `tier == T3`), pulling prior art from `noxa-memory` + Diwa `recall`; Bryl references the PRD's diagrams when present, else produces them inline via the same `diagram` skill. No execution or review changes (3B/3C).

**Tech Stack:** Claude Code plugin (Markdown commands/agents/skills + frontmatter); Node 18 validator. Spec: `docs/superpowers/specs/2026-06-09-phase3a-wave0-prd-design.md`.

---

## Conventions
- **Gate/test is the validator:** after every change run `node scripts/validate.mjs` → `0 errors`.
- **Branch:** continue on `feat/phase3a-wave0-prd`. Do not push (user pushes when ready).
- **Commit after each task.** **No `Co-Authored-By` trailers.**
- Tasks 1–9 are file changes; **Task 10 is a main-session dress-rehearsal**.
- For persona/orchestrator edits (Tasks 3–6): full insert blocks are given; locate by the stable `## …` / `### …` headings named in each step — read the region first, then insert.

## File structure
| File | Create/Modify | Responsibility |
|------|---------------|----------------|
| `skills/write-prd.md` | Create | Manny's PRD structure + discipline. |
| `skills/diagram.md` | Create | Mermaid flow/sequence/ERD authoring (reusable). |
| `commands/agents/manny.md` | Modify | PRD Mode (Wave 0). |
| `commands/agents/bryl.md` | Modify | Plan references `prd.md` diagrams when present; else inline. |
| `commands/noxa-build.md` | Modify | STEP 0.6 Wave 0 PRD (T3); plan reads `prd.md`. |
| `commands/noxa-extend.md` | Modify | Mirror (T3 PRD, brownfield). |
| `AGENTS.md` | Modify | Register `write-prd` + `diagram`. |
| `README.md` | Modify | Note the T3 PRD. |
| `.claude-plugin/plugin.json` | Modify | `1.7.0 → 1.8.0`. |

---

## Task 1: Create the `write-prd` skill

**Files:** Create `skills/write-prd.md`

- [ ] **Step 1: Write the file** with EXACTLY this content (between markers, exclude them):

BEGIN-FILE
---
name: write-prd
description: Manny's spec-driven PRD authoring. Writes .noxa/<slug>/inputs/prd.md for T3 features — problem, target users, user stories each with acceptance criteria (incl. an empty/error/edge state), scope & non-goals, Mermaid diagrams (via the diagram skill), prior art (from noxa-memory + Diwa recall), and success metrics. The PRD is the WHAT/WHY; it never prescribes file paths (that is Bryl's plan). Used by /noxa-build and /noxa-extend Wave 0 (T3 only).
---

# Write PRD

The product spec the team builds against. For the biggest (T3) features, a PRD exists before any
plan: it pins the problem, the users, the stories with acceptance criteria, and the shape of the
system (diagrams) — so the build is driven by an agreed spec, not assumptions.

## Inputs
- The feature description / `feature.md`.
- `.noxa/<slug>/inputs/ux-directive.md` if present (target user + journey — defer to it).
- Prior art: `.noxa/memory/` (project decisions + map) and a Diwa `recall` on the feature's domain.

## Output — write `.noxa/<slug>/inputs/prd.md`
~~~
# PRD — <feature>

## Problem & why now
<1–3 sentences: the user pain and why it matters now>

## Target users
<persona(s) + job-to-be-done; if ux-directive.md exists, summarize and link it>

## User stories
- As a <user>, I want <capability> so that <benefit>.
  - AC: <verifiable outcome>
  - AC: <verifiable outcome>
  - AC: <empty / error / edge state>
- ... (3–7 stories, each with acceptance criteria)

## Scope & non-goals
- In scope: <bullets>
- Non-goals (explicitly out): <bullets>

## Diagrams
<invoke Skill("diagram") — embed a Flow, a Sequence (if >= 2 components), and an ERD (if data changes)>

## Prior art
- Project (`noxa-memory`): <relevant past decisions / reusable pieces, or "none">
- Personal vault (Diwa `recall`): <relevant learnings, or "none logged">

## Success metrics
<how we'll know it worked — qualitative or quantitative>
~~~

## Discipline
- **Every story carries acceptance criteria**, including at least one empty/error/edge state.
- The PRD is the WHAT and WHY — never file paths, function names, or implementation (that is Bryl's
  plan, which builds on this).
- Keep it under ~150 lines. If the feature is too vague to write real stories, say so and ask the
  user to clarify before writing the PRD.
END-FILE

- [ ] **Step 2: Validate** — `node scripts/validate.mjs` → `0 errors`.
- [ ] **Step 3: Commit**
```bash
git add skills/write-prd.md
git commit -m "feat(prd): add write-prd skill (spec-driven PRD for T3)"
```

---

## Task 2: Create the `diagram` skill

**Files:** Create `skills/diagram.md`

- [ ] **Step 1: Write the file** with EXACTLY this content (between markers, exclude them):

BEGIN-FILE
---
name: diagram
description: Author focused Mermaid diagrams for a feature — a Flow (flowchart) for the user/decision path, a Sequence diagram when two or more components interact, and an ERD when persisted data is added or changed. Uses real entity and field names, labels edges, and stays scoped to the feature (not the whole system). Returns raw mermaid fenced blocks the caller embeds. Used inside a PRD (Manny) and for inline plan diagrams (Bryl).
---

# Diagram

Make the behavior visible before it is built. Produce only the diagram types that fit the feature.

## Which diagrams
- **Flow** — `flowchart TD`. The user/decision path. Include for any feature with a flow.
- **Sequence** — `sequenceDiagram`. Request/response across components. Include when >= 2 components
  (e.g. UI -> API -> DB) interact.
- **ERD** — `erDiagram`. The data model. Include when the feature adds or changes persisted data.

## Rules
- **Real names** — actual entities/fields/routes from the feature, never `Foo`/`Bar`/`Example`.
- **Label edges** — every arrow says what happens (`-->|submits|`, `User->>API: POST /x`).
- **Scoped** — diagram the feature, not the whole system. A focused 5–12 node diagram beats a sprawl.
- Output raw ```mermaid fenced blocks; the caller embeds them under a heading.

## Examples
~~~mermaid
flowchart TD
    Start --> Form[Settings form]
    Form -->|submit| Validate{Valid?}
    Validate -->|yes| Save[(Save settings)]
    Validate -->|no| Error[Show field errors]
    Save --> Toast[Success toast]
~~~

~~~mermaid
sequenceDiagram
    User->>SettingsPage: edit + submit
    SettingsPage->>API: PATCH /api/settings
    API->>DB: update user_settings
    DB-->>API: ok
    API-->>SettingsPage: 200 + new values
~~~

~~~mermaid
erDiagram
    USER ||--o| USER_SETTINGS : has
    USER_SETTINGS {
        uuid user_id PK
        boolean email_notifications
        boolean push_notifications
        string theme
    }
~~~
END-FILE

- [ ] **Step 2: Validate** — `node scripts/validate.mjs` → `0 errors`.
- [ ] **Step 3: Commit**
```bash
git add skills/diagram.md
git commit -m "feat(diagram): add diagram skill (mermaid flow/sequence/ERD)"
```

---

## Task 3: Add PRD Mode to Manny

**Files:** Modify `commands/agents/manny.md`

- [ ] **Step 1: Append the PRD Mode section.** Read `commands/agents/manny.md`, then append this block at the END of the file (after the last existing section):

```markdown

---

## PRD Mode (Wave 0 — invoked by /noxa-build & /noxa-extend, T3 only)

When dispatched for Wave 0, write the product spec the team will build against. Invoke
`Skill("write-prd")` and produce `.noxa/<slug>/inputs/prd.md`: problem, target users, user stories
**each with acceptance criteria** (including an empty/error/edge state), scope & non-goals, diagrams
(via `Skill("diagram")`), prior art (from `noxa-memory` + the Diwa `recall` output passed to you),
and success metrics. Read `ux-directive.md` if it exists and defer to its target user. The PRD is
the WHAT/WHY — never file paths or implementation (that is Bryl's plan). Return the path + a 5-line
summary.
```

- [ ] **Step 2: Validate** — `node scripts/validate.mjs` → `0 errors` (the two `Skill("…")` refs resolve to Tasks 1–2).
- [ ] **Step 3: Commit**
```bash
git add commands/agents/manny.md
git commit -m "feat(manny): add PRD Mode (Wave 0)"
```

---

## Task 4: Bryl references the PRD when present

**Files:** Modify `commands/agents/bryl.md`

- [ ] **Step 1: Insert a PRD-awareness note in Planning Mode.** Read `commands/agents/bryl.md`, find the line:
`### Output structure — produce `.noxa/<slug>/plan.md` with EXACTLY this skeleton:`
Insert this block immediately **before** that line:

```markdown
**If `.noxa/<slug>/inputs/prd.md` exists** (T3 runs), it is the source of scope + diagrams: align
the plan's Scope & Non-goals with the PRD, and make the ERD / User Flow sections **reference** the
PRD's diagrams (write "see `prd.md` Diagrams") instead of duplicating them. **Otherwise**, produce
the ERD + User Flow inline using `Skill("diagram")`.

```

- [ ] **Step 2: Validate** — `node scripts/validate.mjs` → `0 errors`.
- [ ] **Step 3: Commit**
```bash
git add commands/agents/bryl.md
git commit -m "feat(bryl): reference PRD diagrams when present, else inline via diagram skill"
```

---

## Task 5: Wire the Wave 0 PRD step into `/noxa-build`

**Files:** Modify `commands/noxa-build.md`

- [ ] **Step 1: Add STEP 0.6 to the vocabulary mapping.** Find:
`- STEP 0.5 UX Discovery (Gemini) — UI-facing only; writes ux-directive.md (pre-phase)`
Insert immediately **after** it:
```
- STEP 0.6 Wave 0 PRD (`write-prd`, Manny) — T3 only; writes prd.md (pre-phase)
```

- [ ] **Step 2: Insert the STEP 0.6 section.** Find the heading `## STEP 0.75 — Pressure-test the approach (predict-pressure-test)` and insert this block immediately **before** it:

```markdown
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
```

- [ ] **Step 3: Pass `prd.md` to Bryl's plan prompt.** In STEP 1, find this input line in Bryl's spawn prompt:
`                    .noxa/<slug>/inputs/ux-directive.md  (read it IF it exists — the locked target user + journey to plan around; fold it into scope and the User Flow)`
Insert immediately **after** it:
```
                    .noxa/<slug>/inputs/prd.md  (read it IF it exists — the T3 product spec: stories, acceptance criteria, scope, diagrams. Align scope with it; reference its diagrams instead of duplicating.)
```

- [ ] **Step 4: Validate** — `node scripts/validate.mjs` → `0 errors`.
- [ ] **Step 5: Commit**
```bash
git add commands/noxa-build.md
git commit -m "feat(noxa-build): Wave 0 PRD step (T3) wired to recall + memory"
```

---

## Task 6: Mirror the Wave 0 PRD into `/noxa-extend`

**Files:** Modify `commands/noxa-extend.md`

- [ ] **Step 1: Insert a Wave 0 PRD step before planning.** Read `commands/noxa-extend.md`. Find the heading `## STEP 3 — Phase 1: Plan (Bryl, opus, extend-aware)` and insert this block immediately **before** it:

```markdown
## STEP 2.7 — Wave 0 PRD (Manny, T3 only)

For T3 features, write a product spec before planning. **Gate:** run only if `tier == T3` (from the
STEP 0.5 triage). Gather prior art from `.noxa/<slug>/codebase-map.md` + `.noxa/memory/` and a Diwa
recall (`Skill("knowledge-vault")` mode=recall). Dispatch Manny in PRD Mode (read
`commands/agents/manny.md`) to write `.noxa/<slug>/inputs/prd.md` via `Skill("write-prd")` and
`Skill("diagram")`. Read it back; it feeds the pressure-test and Bryl's plan.

---
```

- [ ] **Step 2: Pass `prd.md` to the extend plan.** Find the plan-spawn input that references the codebase map (the line containing `Codebase map:  .noxa/<slug>/codebase-map.md   (read it FIRST`). Insert immediately **after** that line:
```
           PRD:           .noxa/<slug>/inputs/prd.md   (read it IF it exists — T3 product spec; align scope, reference its diagrams)
```

- [ ] **Step 3: Validate** — `node scripts/validate.mjs` → `0 errors`.
- [ ] **Step 4: Commit**
```bash
git add commands/noxa-extend.md
git commit -m "feat(noxa-extend): mirror Wave 0 PRD step (T3)"
```

---

## Task 7: Register the skills in `AGENTS.md`

**Files:** Modify `AGENTS.md`

- [ ] **Step 1: Add two Skills-table rows.** Read `AGENTS.md`, find this row:
`| `contract-authoring` | Per-builder contracts with disjoint exclusive file ownership, DONE-WHEN, DO-NOT, REPORT |`
Insert immediately **after** it:
```markdown
| `write-prd` | Manny's spec-driven PRD (stories + acceptance criteria, scope, diagrams, prior art) — Wave 0, T3 |
| `diagram` | Author focused Mermaid diagrams (flow / sequence / ERD) — used in the PRD and inline plans |
```

- [ ] **Step 2: Validate** — `node scripts/validate.mjs` → `0 errors`.
- [ ] **Step 3: Commit**
```bash
git add AGENTS.md
git commit -m "docs: register write-prd + diagram skills in AGENTS.md"
```

---

## Task 8: Note the PRD in `README.md`

**Files:** Modify `README.md`

- [ ] **Step 1: Add a sentence after the triage note.** Read `README.md`, find the paragraph that begins:
`**Triage first** — every run is scored into a tier`
…and ends with `(\`triage-tiers\`, \`contract-authoring\`)`. Insert immediately **after** that paragraph:
```markdown

**T3 features also get a PRD** — Manny writes a product spec (user stories + acceptance criteria, Mermaid diagrams, and prior art) before Bryl plans, via `write-prd` and `diagram`.
```

- [ ] **Step 2: Validate** — `node scripts/validate.mjs` → `0 errors`.
- [ ] **Step 3: Commit**
```bash
git add README.md
git commit -m "docs: note the T3 PRD (Wave 0) in README"
```

---

## Task 9: Bump version to 1.8.0

**Files:** Modify `.claude-plugin/plugin.json`

- [ ] **Step 1: Bump.** Read the file, change `  "version": "1.7.0",` to `  "version": "1.8.0",`.
- [ ] **Step 2: Validate** — `node scripts/validate.mjs` → `OK  noxadevteam v1.8.0 — N files validated, 0 errors`.
- [ ] **Step 3: Commit**
```bash
git add .claude-plugin/plugin.json
git commit -m "chore: bump noxadevteam to v1.8.0 (Wave 0 PRD + diagrams)"
```

---

## Task 10: Dress-rehearsal acceptance (MAIN session)

Behavioral verification by following the skills. No repo files written.

- [ ] **Step 1: T3 PRD.** For `"add multi-tenant org workspaces with billing + RBAC"` (a T3), follow `write-prd` + `diagram` and produce a sample `prd.md`. Confirm: 3–7 user stories **each with acceptance criteria** (including an empty/error/edge state), a Scope & Non-goals section, a **Flow + Sequence + ERD** (real names, labeled edges), a Prior art section, and Success metrics. Confirm a Bryl plan for this feature would write "see `prd.md` Diagrams" rather than duplicate them.
- [ ] **Step 2: T2 has no PRD.** For `"add a settings page with profile + notifications tabs"` (a T2), confirm the pipeline produces **no** PRD and Bryl plans **inline** (ERD + User Flow in `plan.md`) using `Skill("diagram")`.
- [ ] **Step 3 (optional, real run):** Once the plugin reloads, `/noxa-build "<a big T3 feature>"` and confirm the triage banner shows **T3** and a `prd.md` is written before the plan.

---

## Self-review (completed during planning)
- **Spec coverage:** `write-prd` (Task 1), `diagram` (Task 2), Manny PRD Mode (Task 3), Bryl PRD-reference (Task 4), `/noxa-build` Wave 0 + plan input (Task 5), `/noxa-extend` mirror (Task 6), AGENTS/README/version (Tasks 7–9), tests (Task 10). All spec sections map to a task.
- **Naming consistency:** skills `write-prd` / `diagram`; artifact `.noxa/<slug>/inputs/prd.md`; gate `tier == T3`; `Skill("knowledge-vault")` mode=recall for prior art — consistent across tasks.
- **No placeholders:** both skills' full content inline; every insert block given; `<…>` tokens are intentional template fields.

## Out of scope (Phase 3A)
Wave 1 worktree isolation (3B), the Wave 2 review wave (3C), a diagram persona, a separate
`diagram.md`, and PRDs below T3.
