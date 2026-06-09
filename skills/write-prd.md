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
