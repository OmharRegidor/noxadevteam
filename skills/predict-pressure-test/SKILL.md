---
name: predict-pressure-test
description: A fast, cheap pre-plan gate. Before Bryl writes a full plan, a multi-persona panel (Omhar, Custodio, Manny, Gemini) pressure-tests the PROPOSED APPROACH from four lenses and votes GO / CAUTION / STOP. Catches doomed or risky approaches before the team invests in a detailed plan + build. Invoked by /noxa-build and /noxa-extend just before the Plan step. Intentionally lightweight — each panelist returns ≤150 words.
---

# Predict — Pre-Plan Pressure-Test

Planning errors cascade through execution and verification, so the cheapest place to catch a
bad approach is *before* the plan exists. This skill runs a 4-lens panel against a short
proposed approach and returns a verdict. It does not design or plan — it pressure-tests.

## When to invoke
- `/noxa-build` — right before STEP 1 (Plan), after the feature (and UX directive, if any)
  are known.
- `/noxa-extend` — right before the Plan step, after the codebase map exists.
- Skip for trivial changes (copy tweak, single-prop change, config bump) — the gate isn't
  worth the tokens. Run it whenever the feature adds a new flow, touches data/auth, or spans
  frontend + backend.

## Inputs the caller provides
- `feature` — the one-line feature description.
- `approach` — a 3–6 line proposed approach. The orchestrator drafts this from the feature +
  `.noxa/memory/codebase-map.md` (e.g. "Add a `/referrals` page; new `referrals` table FK to
  `users`; reuse existing `<DataTable>` and the auth guard; new POST `/api/referrals`").
- `context` — paths to `.noxa/<slug>/inputs/feature.md`, `.noxa/memory/codebase-map.md`, and
  `ux-directive.md` if present.

## The panel

Dispatch all four in a SINGLE message (parallel), each on `opus` — this is a quick risk
read, not a deep design. Each reads its persona file and votes from ONE lens, ≤150 words:

~~~
Agent({ description: "Omhar feasibility vote", model: "opus",
  prompt: "<read commands/agents/omhar.md and follow it> Pressure-test ONLY the technical/
           architecture feasibility of this APPROACH (not the whole feature), including whether
           it is over-built or under-built for the growth stage in brief.md (growth-plan skill). Approach: <approach>.
           Context: <context paths>. Return: VOTE (GO|CAUTION|STOP) + the single biggest
           backend/architecture risk + one must-address constraint. ≤150 words." })

Agent({ description: "Custodio risk vote", model: "opus",
  prompt: "<read commands/agents/custodio.md and follow it> Pressure-test ONLY the security/
           data-exposure risk of this APPROACH. Approach: <approach>. Context: <context paths>.
           Return: VOTE (GO|CAUTION|STOP) + the single biggest security risk + one
           must-address constraint. ≤150 words." })

Agent({ description: "Manny scope vote", model: "opus",
  prompt: "<read commands/agents/manny.md and follow it> Pressure-test ONLY scope and
           completeness of this APPROACH (missing states, edge cases, scope creep, does it
           actually solve the user's job). Approach: <approach>. Context: <context paths>.
           Return: VOTE (GO|CAUTION|STOP) + the single biggest completeness/scope risk + one
           must-address constraint. ≤150 words." })

Agent({ description: "Gemini UX risk vote", model: "opus",
  prompt: "<read commands/agents/gemini.md and follow it> Pressure-test ONLY the UX risk of
           this APPROACH for the target user (confusing flow, too many steps, wrong pattern).
           Approach: <approach>. Context: <context paths> (read ux-directive.md if present).
           Return: VOTE (GO|CAUTION|STOP) + the single biggest UX risk + one must-address
           constraint. ≤150 words." })
~~~

## Verdict (orchestrator aggregates)

| Panel result | Verdict | What the caller does |
|---|---|---|
| All GO (cautions allowed) | **GO** | Proceed to Plan. Pass every "must-address constraint" into Bryl's plan prompt as explicit requirements. |
| Any CAUTION, no STOP | **CAUTION** | Proceed to Plan, but the cautions become **mandatory plan requirements** — Bryl must show how each is handled. |
| Any **STOP** | **STOP** | Do NOT plan yet. Surface the STOP vote(s) + reason to the user via `AskUserQuestion`: revise the approach, override and proceed, or cancel. |

Write the result to `.noxa/<slug>/inputs/pressure-test.md`:

~~~
# Pre-Plan Pressure-Test — <slug>
**Verdict:** GO | CAUTION | STOP

| Lens | Panelist | Vote | Biggest risk | Must-address constraint |
|------|----------|------|--------------|--------------------------|
| Feasibility | Omhar | … | … | … |
| Security    | Custodio | … | … | … |
| Scope       | Manny | … | … | … |
| UX          | Gemini | … | … | … |

## Constraints carried into the plan
- [ ] <constraint 1>
- [ ] <constraint 2>
~~~

## Boundaries
- This is a gate, not a plan. Panelists return votes + one risk + one constraint — no designs,
  no file lists, no code.
- A single STOP is a hard pause; never silently downgrade it.
- Keep it tight: four calls on the latest Opus, ≤150 words each. If you find yourself running it on a
  one-line copy change, you're overusing it.
