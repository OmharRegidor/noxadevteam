---
name: triage-tiers
description: Score a build request into a tier (T0 solo, T1 pair, T2 squad, T3 full) that right-sizes the pipeline. Adds points for files touched, domains, and complexity keywords; a risk flag (auth, payments, PII, infra, migration, data-delete) forces a minimum of T2. Writes .noxa/<slug>/inputs/triage.md with the tier plus which steps and agents run. Auto-picked, shown with a one-line rationale, user-overridable. Used by /noxa-build and /noxa-extend at the start of a run.
---

# Triage Tiers

Right-size the run before investing in it. A copy tweak should not spin up a squad; an auth change
should never be a solo. This skill scores the request and picks a tier the orchestrator uses to
gate the rest of the pipeline.

## Inputs
- The feature description (the run's `$ARGUMENTS` / `feature.md`).
- `.noxa/memory/codebase-map.md` if it exists (to estimate files + domains touched).

## Score (additive)
| Signal | Points |
|---|---|
| Files touched (estimate) | 0–1 → 0 · 2–3 → 1 · 4–8 → 2 · 9+ → 3 |
| Domains (frontend, backend, data/db, infra, mobile) | 1 → 0 · 2 → 1 · 3+ → 2 |
| Complexity keywords (new flow/page, migration, integration, async, state machine, realtime) | +1 each, capped at +2 |

**Tier from total:** `0 → T0` · `1–2 → T1` · `3–5 → T2` · `6+ → T3`.

## Risk override
If the request touches any of — **auth/login/session, payments/money/billing, PII/personal data,
infra/deploy/CI, database migration, data deletion** — raise the tier to a **minimum of T2** (never
T0/T1), regardless of score. State the override when it fires. The override only raises, never lowers.

## Tier → pipeline plan
| Tier | UX discovery | Pressure-test | Plan + checkpoint | Builders | Review |
|---|---|---|---|---|---|
| T0 solo | no | no | no (inline) | 1 (dominant domain) | static + Custodio quick security check |
| T1 pair | if UI | no | yes | 1–2 + contracts | verify-fix light (Franco + static + Custodio quick security check) |
| T2 squad | if UI | yes | yes | 2 + contracts | Gemini · Franco · Custodio |
| T3 full | if UI | yes | yes | 2–3 + contracts | all reviewers; security always; +Manny, +Gab if infra, +Android if mobile |

Derived flags the orchestrator reads: `run_ux = tier ≥ T1 AND ui_facing`,
`run_pressure_test = tier ≥ T2`, `run_plan_and_checkpoint = tier ≥ T1`.

## Output — write `.noxa/<slug>/inputs/triage.md`
~~~
# Triage — <slug>
Tier: <T0|T1|T2|T3> (<solo|pair|squad|full>)
Score: <n>  (files: <n>, domains: <n>, complexity: <n>)
Risk flags: [<list or none>]  <"→ override applied (min T2)" if it fired>
Run: ux=<yes/no> · pressure-test=<yes/no> · plan+checkpoint=<yes/no>
Builders: <list>
Review lanes: <list>
Rationale: <one line>
~~~

## Banner + override
After writing `triage.md`, the orchestrator prints one line and proceeds (no blocking prompt):
`🧭 Triage: <tier> (<name>) — <n files · domains · risk> → proceeding. Reply 'tier T<n>' to override.`
If the user replies `tier T<n>` before the next gate, overwrite the tier in `triage.md`, recompute
the derived flags, and continue.

## Boundaries
- A tier sizes the run; it is an estimate, not a contract. When between two tiers, pick the higher.
- The risk override never lowers a tier — only raises it.
- This skill scores and routes only; it does not plan or build.
