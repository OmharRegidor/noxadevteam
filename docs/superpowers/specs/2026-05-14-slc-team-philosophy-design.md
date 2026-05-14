# SLC Team Philosophy — Design Spec

**Date:** 2026-05-14
**Owner:** Omhar Regidor
**Status:** Approved (pending implementation)

---

## Problem

Noxa's Dev Team currently has no explicit building philosophy. Reviewers default to implicit MVP-style standards — "happy path works, ship it, iterate later." This produces reviews that pass features which are functional but half-baked, rough, or inconsistent. The owner wants the team to adopt **SLC (Simple, Lovable, Complete)** — Jason Cohen's alternative to MVP — as the explicit team standard for every system and app being built.

## Goals

1. Make SLC the explicit, written team philosophy across the plugin.
2. Assign clear ownership of each SLC pillar to the agent best positioned to enforce it.
3. Change reviewer behavior so Lovable/Complete gaps escalate to P1, not P3.
4. Keep domain-focused agents (Custodio, Omhar, Gab, etc.) sharp on their domain — no persona bloat.
5. Have a single source of truth for SLC that's easy to evolve.

## Non-Goals

- Turn the team into a builder team (it remains a code-review team).
- Replace the existing P0–P3 severity framework — SLC augments it, not replaces.
- Force "Lovable" judgments onto agents whose domain doesn't intersect with UX (e.g., Custodio still reviews for exploitability, not polish).
- Rewrite agent personas — only targeted, surgical inserts.

## Background — What SLC Is

**SLC (Simple, Lovable, Complete)** was coined by Jason Cohen (founder of WP Engine and Smart Bear) as a direct alternative to MVP (Eric Ries). The core insight:

- **MVP** optimizes for "test the riskiest assumption with the least effort." This tends to produce rough, ugly, half-baked features that users tolerate but don't love.
- **SLC** optimizes for "ship narrow scope that is fully finished and delightful." Users love it because, within its narrow scope, nothing is missing or ugly.

The three pillars:

- **Simple** — Narrow the scope deliberately. Do *less*, not "everything minimally." Cut features, not quality.
- **Lovable** — Users should feel delight, not tolerate roughness. Polish is non-negotiable.
- **Complete** — Within that narrow scope, the feature is *finished*: all states handled (ideal, empty, loading, error, overflow, permission-denied). No "we'll fix it later."

## Design

### Pillar ownership

Each SLC pillar maps to the agent best positioned to enforce it during code review:

| Pillar     | Primary owner | Backed by         | Why                                                  |
|------------|---------------|-------------------|------------------------------------------------------|
| Simple     | Bryl          | —                 | Bryl owns scope and ship/no-ship; "Simple" is a scope/ship-gate decision |
| Lovable    | Gemini        | Jazelei           | Gemini owns visual/UX polish; Jazelei catches frontend polish gaps |
| Complete   | Manny         | Franco            | Manny already audits feature completeness across UI states; Franco catches edge cases |

The other four agents (Omhar, Custodio, Gab, Android) reference SLC as the team standard but apply their domain review unchanged.

### File architecture

```
noxadevteam-plugin/
├── SLC.md                          ← NEW: shared philosophy doc (source of truth)
├── README.md                       ← UPDATED: advertise SLC as the team standard
└── commands/
    └── agents/
        ├── bryl.md                 ← UPDATED inline: leads "Simple" pillar, SLC ship gate
        ├── manny.md                ← UPDATED inline: leads "Complete" pillar
        ├── gemini.md               ← UPDATED inline: leads "Lovable" pillar
        ├── jazelei.md              ← ONE-LINE reference to SLC.md
        ├── omhar.md                ← ONE-LINE reference to SLC.md
        ├── custodio.md             ← ONE-LINE reference to SLC.md
        ├── franco.md               ← ONE-LINE reference to SLC.md
        ├── gab.md                  ← ONE-LINE reference to SLC.md
        └── android.md              ← ONE-LINE reference to SLC.md
```

**Total:** 1 new file, 10 edited files.

### `SLC.md` — philosophy doc

Sections:

1. **What SLC is** — Jason Cohen's definition, one paragraph.
2. **Why we use it instead of MVP** — short contrast.
3. **The three pillars** — short paragraph per pillar.
4. **How to apply SLC in reviews** — the gate behavior:
   - Correctness/security/perf keep P0–P3 as today.
   - Add an **SLC pass** after the domain pass.
   - SLC gaps that would normally be P2/P3 **escalate to P1** (fix before ship).
   - SLC never demotes findings — only escalates.
5. **Pillar ownership** — table mapping pillar → owner → backed-by.
6. **Anti-patterns we reject** — explicit red flags:
   - "Happy path works, we'll handle errors later"
   - "It's just an MVP, polish can wait"
   - "Let's ship it and iterate"
   - "It does everything, but each thing is half-baked"
   - "Functional but ugly is fine for v1"

### Inline updates — Bryl (owns Simple)

`commands/agents/bryl.md`:

- Add to the Plugins/Standards line near the top: *"Team philosophy: see `SLC.md`. You enforce the **Simple** pillar at ship time."*
- Add to **Behavioral Mindset**: a sentence — narrow scope deliberately; cut features before cutting quality; SLC > MVP for this team.
- Add to **Focus Areas**: a new bullet **"SLC ship gate"** — apply SLC pass after P0–P3; escalate Lovable/Complete gaps from P2/P3 to P1.
- Add to **Key Actions**: a new step — "Run SLC pass: ask 'is this Simple, Lovable, Complete for its declared scope?' Escalate gaps accordingly."
- Update the **Outputs** template to include an **"## SLC Verdict"** section near the top (after Executive Summary, before Critical Issues), with a table showing each pillar's status (✅/⚠️/❌), owner, and notes, plus a **SLC Gate: PASS/FAIL** line with one-line rationale.

### Inline updates — Manny (owns Complete)

`commands/agents/manny.md`:

- Add to top: *"Team philosophy: see `SLC.md`. You lead the **Complete** pillar."*
- Promote the existing "Feature completeness across all UI states" trait to the **explicit Complete pillar standard**: every state must be present *and* coherent.
- Add an **anti-pattern flag** in Behavioral Mindset: call out "happy path only" implementations as SLC-Complete violations, not P3 nitpicks.
- Add to **Outputs**: a new line **"SLC-Complete check: [pass/fail with reasoning]"** so Bryl can synthesize it.

### Inline updates — Gemini (owns Lovable)

`commands/agents/gemini.md`:

- Add to top: *"Team philosophy: see `SLC.md`. You lead the **Lovable** pillar."*
- Add to **Behavioral Mindset**: "Lovable" is not optional polish — it's the standard. A working-but-ugly feature fails SLC.
- Add to **Focus Areas**: a new bullet for the Lovable pillar — emotional response, micro-delight, consistency, copy tone, motion feel.
- Add to **Outputs**: **"SLC-Lovable check: [pass/fail with reasoning]"**.

### One-line reference — six other agents

For `jazelei.md`, `omhar.md`, `custodio.md`, `franco.md`, `gab.md`, `android.md`, add a single line near the top of each persona:

> *"Team standard: this team builds via SLC (Simple, Lovable, Complete) — not MVP. See `SLC.md`. Apply your domain review with the SLC standard in mind."*

No other changes to these agents — they keep their domain focus.

### README update

Add a new section to `README.md` immediately after the **"The Team"** table:

> ## Building Philosophy: SLC, not MVP
>
> Noxa's Dev Team builds with **SLC (Simple, Lovable, Complete)** — Jason Cohen's alternative to MVP. We ship narrow scope, polished, and fully finished — not minimum-viable-and-rough.
>
> - **Simple** — owned by Bryl (scope/ship gate)
> - **Lovable** — owned by Gemini (polish, UX delight)
> - **Complete** — owned by Manny (all states handled, no half-baked)
>
> Reviews include an SLC pass. Lovable/Complete gaps escalate to **P1 (fix before ship)** instead of being dismissed as nice-to-haves. See [`SLC.md`](./SLC.md).

### Behavior change at review time

Before this change:
- Reviewer finds an unhandled empty state → flagged as P3 ("nice to have")
- Reviewer finds inconsistent spacing → flagged as P3
- Ship/no-ship: based purely on P0/P1 findings

After this change:
- Reviewer finds an unhandled empty state → SLC-Complete violation → **escalated to P1**
- Reviewer finds inconsistent spacing/rough polish → SLC-Lovable violation → **escalated to P1**
- Ship/no-ship: based on P0/P1 findings *and* the SLC Gate row at the top of Bryl's report
- Bryl's report leads with an SLC Verdict table before the P0–P3 breakdown

The existing P0–P3 framework is unchanged for correctness/security/performance. SLC only escalates polish/completeness gaps that previously got buried at P2/P3.

## Trade-offs Considered

**Why Option C (philosophy doc + 3 inline + 6 references) over Option A (all 9 inline):**
Forcing SLC into every persona dilutes domain focus. Custodio reviewing a SQL injection doesn't need to ask "is this lovable?" — he needs to ask "is this exploitable?" SLC enters via the ship-callers and pillar owners; domain experts stay sharp.

**Why Option C over Option B (planning agents only):**
"Lovable" is a real discipline that needs Gemini, not just Bryl/Manny. Polish quality requires a visual-design lens, not a PM lens.

**Why Balanced ship-call rigor (not Strict, not Soft):**
Strict (any pillar gap = no-ship) would make velocity collapse — every polish miss blocks a release. Soft (SLC as aspirational) wouldn't change behavior, which is the whole point. Balanced escalates polish/completeness gaps from "nice-to-have" to "fix before ship" without inventing new P0s.

## Out of Scope

- Turning the review team into a planning/building team (e.g., Bryl planning new features with SLC). If that's wanted later, it's a separate spec.
- Adding new agents specifically for SLC enforcement.
- Changing the existing P0–P3 severity framework itself.
- Auto-generating SLC verdicts via tooling. Only the three pillar owners (Bryl, Manny, Gemini) emit explicit SLC verdicts in their output; the other six agents apply SLC as a lens but do not emit a separate SLC line. Bryl synthesizes the final SLC Verdict table from Manny's and Gemini's per-pillar pass/fail outputs plus his own Simple-pillar judgment.

## Success Criteria

1. Every agent file references `SLC.md` (inline section or one-line standard).
2. `SLC.md` exists at the repo root with all six sections defined above.
3. Bryl's unified-review output template includes the SLC Verdict table at the top.
4. Manny's and Gemini's output templates include a per-pillar pass/fail line.
5. README.md shows the SLC philosophy section right after the team table.
6. A reviewer running `/manny`, `/gemini`, or `/bryl` against a feature with unhandled empty states or rough polish escalates those findings to P1 (not P3) — verifiable by running a sample review after the change.
