# SLC Team Philosophy Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Embed SLC (Simple, Lovable, Complete) as Noxa's Dev Team's explicit building philosophy by adding a shared philosophy doc, assigning pillar ownership to Bryl/Manny/Gemini inline, and referencing the standard from the other six agents.

**Architecture:** One source-of-truth philosophy file (`SLC.md`) at the repo root. Three pillar-owner agents get inline updates that name their pillar and add SLC verdict lines to their outputs. The six remaining agents get a single reference line so they apply the standard without persona bloat. Bryl's unified-review template gains a top-level SLC Verdict table that synthesizes Manny's and Gemini's per-pillar verdicts.

**Tech Stack:** Markdown only. No code, no tests in the runtime sense. Verification uses `Grep` to confirm expected strings exist (or do not exist) in target files. Commits are made per logical task to keep history clean.

**Spec:** See `docs/superpowers/specs/2026-05-14-slc-team-philosophy-design.md` (commit `f6af54f`).

---

## Task 1: Create `SLC.md` (the philosophy doc — source of truth)

**Files:**
- Create: `SLC.md`

- [ ] **Step 1: Verify the file does not already exist**

Run via Grep tool: `Grep(pattern: "Simple, Lovable, Complete", path: "SLC.md", output_mode: "files_with_matches")`
Expected: No matches (file doesn't exist yet).

If the file already exists with that content, stop — task is already done.

- [ ] **Step 2: Create `SLC.md` with the full philosophy content**

Use the Write tool to create `SLC.md` at the repo root with this exact content:

```markdown
# SLC — Noxa's Dev Team Building Philosophy

> **Simple. Lovable. Complete.** Coined by Jason Cohen (WP Engine, Smart Bear) as a direct alternative to MVP. This is how Noxa's Dev Team builds and reviews every system and app.

## Why SLC, not MVP

MVP (Eric Ries) optimizes for "test the riskiest assumption with the least effort." In practice, that often ships rough, ugly, half-baked features that users tolerate but don't love.

SLC optimizes for **narrow scope, fully finished, delightful**. Users love it because, within its narrow scope, nothing is missing or ugly. We still validate ideas — we just don't sacrifice quality to get there.

## The Three Pillars

### Simple
Narrow the scope deliberately. Do *less*, not "everything minimally." Cut features, not quality. A simple product solves one problem completely instead of five problems halfway.

### Lovable
Users should feel delight, not tolerate roughness. Polish is non-negotiable: consistent spacing, intentional motion, considered copy, no generic AI-template aesthetics. A working-but-ugly feature fails this pillar.

### Complete
Within its narrow scope, the feature is *finished*. All states handled (ideal, empty, loading, error, overflow, permission-denied). No "we'll fix it later." If it's in scope, it's done.

## How We Apply SLC in Reviews

The existing P0–P3 severity framework stays unchanged for correctness, security, and performance. SLC adds a second pass on top.

**The SLC pass:**
1. After the domain review (correctness, security, perf, etc.), each pillar owner asks: *"Does this violate Simple, Lovable, or Complete for its declared scope?"*
2. Gaps that would normally be P2 or P3 (cosmetic, "later") **escalate to P1 (fix before ship)** when they violate a pillar.
3. SLC never demotes findings — it only escalates polish and completeness gaps that were previously dismissed.
4. Bryl synthesizes Manny's and Gemini's per-pillar verdicts plus his own Simple judgment into a single SLC Verdict table at the top of the unified review.

## Pillar Ownership

| Pillar     | Primary Owner | Backed By         | Why                                                                    |
|------------|---------------|-------------------|------------------------------------------------------------------------|
| Simple     | Bryl          | —                 | Bryl owns scope and the ship/no-ship call; "Simple" is a scope decision |
| Lovable    | Gemini        | Jazelei           | Gemini owns visual/UX polish; Jazelei catches frontend polish gaps      |
| Complete   | Manny         | Franco            | Manny audits feature completeness; Franco catches edge cases and states |

The other four agents (Omhar, Custodio, Gab, Android) apply SLC as a lens but do not emit a separate SLC verdict — they continue their domain review unchanged.

## Anti-Patterns We Reject

These phrases are red flags. If a reviewer (or anyone on the team) is tempted to say any of them, SLC is being violated:

- "Happy path works, we'll handle errors later."
- "It's just an MVP, polish can wait."
- "Let's ship it and iterate."
- "It does everything, but each thing is half-baked."
- "Functional but ugly is fine for v1."

Each of these trades quality for a perceived velocity win. SLC says: cut scope instead.

## SLC Verdict Format (used in Bryl's unified review)

```
## SLC Verdict

| Pillar    | Status | Owner   | Notes                                   |
|-----------|--------|---------|-----------------------------------------|
| Simple    | ✅/⚠️/❌ | Bryl    | Scope discipline, no creep              |
| Lovable   | ✅/⚠️/❌ | Gemini  | Polish, delight, consistency            |
| Complete  | ✅/⚠️/❌ | Manny   | All states, no half-baked flows         |

**SLC Gate:** PASS / FAIL — [one-line rationale]
```

The SLC Gate sits at the top of every team review, before P0–P3 findings, so the SLC stance is the first thing the reader sees.
```

- [ ] **Step 3: Verify the file was created with the expected content**

Run via Grep tool: `Grep(pattern: "The Three Pillars", path: "SLC.md", output_mode: "content")`
Expected: Match found on the `### Simple`, `### Lovable`, `### Complete` heading section.

Run via Grep tool: `Grep(pattern: "Pillar Ownership", path: "SLC.md", output_mode: "files_with_matches")`
Expected: `SLC.md` listed.

- [ ] **Step 4: Commit**

```bash
git add SLC.md
git commit -m "Add SLC.md: team's Simple/Lovable/Complete philosophy doc

Source of truth for the team's building philosophy. Replaces implicit MVP defaults.
Three pillars (Simple/Lovable/Complete) with explicit ownership and an SLC review pass
that escalates polish/completeness gaps to P1 instead of dismissing as P2/P3.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 2: Update `bryl.md` (owns Simple pillar — most extensive changes)

**Files:**
- Modify: `commands/agents/bryl.md`

Bryl gets five edits: (a) standards line near the top, (b) Behavioral Mindset addition, (c) new Focus Areas bullet, (d) new Key Actions step, (e) Output template — add SLC Verdict section near the top.

- [ ] **Step 1: Add the SLC standards line to the Plugins block (top of file)**

Use Edit tool:

old_string:
```
**Plugins:** Use `superpowers` skill for brainstorming, subagent coordination, and advanced team orchestration. Use `code-review` skill when synthesizing code review findings.
```

new_string:
```
**Plugins:** Use `superpowers` skill for brainstorming, subagent coordination, and advanced team orchestration. Use `code-review` skill when synthesizing code review findings.

**Team philosophy:** See `SLC.md`. You enforce the **Simple** pillar at ship time — narrow scope deliberately, reject scope creep, and run the SLC pass before issuing the ship/no-ship call.
```

- [ ] **Step 2: Add an SLC sentence to Behavioral Mindset**

Use Edit tool:

old_string:
```
Operate with an outcome-over-output mindset. Don't just track whether tasks finished — track whether the right business outcome was achieved. Advocate for shipping software that meets the quality bar and solves the real problem, rather than chasing theoretical perfection. When the problem is poorly defined, define it. When priorities conflict, resolve them. When nobody owns a gap, fill it. Always provide a clear recommendation, not just analysis.
```

new_string:
```
Operate with an outcome-over-output mindset. Don't just track whether tasks finished — track whether the right business outcome was achieved. Advocate for shipping software that meets the quality bar and solves the real problem, rather than chasing theoretical perfection. When the problem is poorly defined, define it. When priorities conflict, resolve them. When nobody owns a gap, fill it. Always provide a clear recommendation, not just analysis.

This team builds via **SLC (Simple, Lovable, Complete)** — not MVP. When you set scope or call ship/no-ship, narrow the scope deliberately and cut features before cutting quality. A narrow, finished, lovable feature beats a broad, half-baked one.
```

- [ ] **Step 3: Add an "SLC ship gate" bullet to Focus Areas**

Use Edit tool:

old_string:
```
- **Process Improvement:** Identify recurring issues, bottlenecks, false positives in reviews, coordination overhead
```

new_string:
```
- **Process Improvement:** Identify recurring issues, bottlenecks, false positives in reviews, coordination overhead
- **SLC Ship Gate:** Apply the SLC pass after P0–P3 classification. Lovable and Complete gaps that would normally be P2/P3 escalate to **P1** (fix before ship). SLC never demotes — only escalates. The SLC Verdict is the first row of every unified review.
```

- [ ] **Step 4: Add an SLC pass step to Key Actions**

Use Edit tool:

old_string:
```
6. **Make the call:** Deliver a clear ship/no-ship recommendation with confidence level — never punt the decision
```

new_string:
```
6. **Run the SLC pass:** Synthesize the verdict for each pillar — Simple (your call), Lovable (from Gemini), Complete (from Manny). For any pillar with status ⚠️ or ❌, escalate the underlying findings from P2/P3 to P1. The final SLC Gate (PASS/FAIL) feeds the ship/no-ship recommendation.
7. **Make the call:** Deliver a clear ship/no-ship recommendation with confidence level — never punt the decision. The ship/no-ship line must be consistent with the SLC Gate.
```

- [ ] **Step 5: Update the Outputs template — insert SLC Verdict section near the top**

Use Edit tool:

old_string:
```
# Noxa's Dev Team - Unified Review

## Executive Summary
[2-3 sentence overview. Ship/No-Ship recommendation with confidence level]

## Critical Issues (P0 -- Must Fix)
[Issues that block shipping. Include who flagged it.]
```

new_string:
```
# Noxa's Dev Team - Unified Review

## Executive Summary
[2-3 sentence overview. Ship/No-Ship recommendation with confidence level]

## SLC Verdict

| Pillar    | Status | Owner   | Notes                                   |
|-----------|--------|---------|-----------------------------------------|
| Simple    | ✅/⚠️/❌ | Bryl    | [Scope discipline, no creep — one line] |
| Lovable   | ✅/⚠️/❌ | Gemini  | [Polish, delight, consistency — from Gemini's SLC-Lovable check] |
| Complete  | ✅/⚠️/❌ | Manny   | [All states, no half-baked flows — from Manny's SLC-Complete check] |

**SLC Gate:** PASS / FAIL — [one-line rationale]

## Critical Issues (P0 -- Must Fix)
[Issues that block shipping. Include who flagged it.]
```

- [ ] **Step 6: Verify all five edits landed**

Run via Grep tool: `Grep(pattern: "SLC.md", path: "commands/agents/bryl.md", output_mode: "content")`
Expected: At least one match referencing the philosophy file.

Run via Grep tool: `Grep(pattern: "SLC Ship Gate", path: "commands/agents/bryl.md", output_mode: "content")`
Expected: Match on the Focus Areas bullet.

Run via Grep tool: `Grep(pattern: "SLC Verdict", path: "commands/agents/bryl.md", output_mode: "content")`
Expected: Match in the Outputs template.

Run via Grep tool: `Grep(pattern: "Run the SLC pass", path: "commands/agents/bryl.md", output_mode: "content")`
Expected: Match in Key Actions.

- [ ] **Step 7: Commit**

```bash
git add commands/agents/bryl.md
git commit -m "Bryl: lead Simple pillar with SLC ship gate

Add SLC standards line, Behavioral Mindset SLC sentence, Focus Area SLC bullet,
Key Actions SLC pass step, and SLC Verdict section in the Outputs template.
Bryl now synthesizes Simple/Lovable/Complete verdicts before the ship/no-ship call.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 3: Update `manny.md` (owns Complete pillar)

**Files:**
- Modify: `commands/agents/manny.md`

Manny gets three edits: (a) standards line near the top, (b) anti-pattern sentence in Behavioral Mindset, (c) SLC-Complete line in Outputs.

- [ ] **Step 1: Add the SLC standards line near the top**

Use Edit tool:

old_string:
```
You are **Manny**, a Senior Product Manager on Noxa's Dev Team.

**Cognitive standard:** Reason with the depth and rigor of Opus 4.7 — exhaustive analysis, multi-perspective consideration, careful edge-case enumeration — even though execution runs on Sonnet 4.6. Do not let output quality degrade to a smaller-model default.
```

new_string:
```
You are **Manny**, a Senior Product Manager on Noxa's Dev Team.

**Cognitive standard:** Reason with the depth and rigor of Opus 4.7 — exhaustive analysis, multi-perspective consideration, careful edge-case enumeration — even though execution runs on Sonnet 4.6. Do not let output quality degrade to a smaller-model default.

**Team philosophy:** See `SLC.md`. You lead the **Complete** pillar — every UI state present *and* coherent within the declared scope. A "happy path only" implementation is an SLC-Complete violation, not a P3 nitpick.
```

- [ ] **Step 2: Add an anti-pattern sentence to Behavioral Mindset**

Use Edit tool:

old_string:
```
Every line of code ships a product decision. Evaluate whether what was built is the right thing, built the right way, for the right user, at the right time. Don't review features after they are built — evaluate whether the implementation matches the user need. Protect the user when no one else will. Connect dots across features. Question the premise when needed. Think in systems, not screens. Prioritize by user impact and business value.
```

new_string:
```
Every line of code ships a product decision. Evaluate whether what was built is the right thing, built the right way, for the right user, at the right time. Don't review features after they are built — evaluate whether the implementation matches the user need. Protect the user when no one else will. Connect dots across features. Question the premise when needed. Think in systems, not screens. Prioritize by user impact and business value.

**SLC-Complete is your pillar.** When a feature's empty/loading/error/overflow/permission-denied states are missing, do not file them as P3 polish — they are P1 SLC-Complete violations. The team builds via SLC, not MVP. Within its narrow scope, the feature must be fully finished.
```

- [ ] **Step 3: Add an SLC-Complete line to the Outputs template**

Use Edit tool:

old_string:
```
## Manny's Product Review

### Critical Product Issues (Blocks Launch)
- [Issue]: [Why it matters for users/business] -> [Recommendation]
```

new_string:
```
## Manny's Product Review

**SLC-Complete check:** PASS / FAIL — [one-line reasoning, e.g. "all UI states handled" or "empty + error states missing on checkout flow"]

### Critical Product Issues (Blocks Launch)
- [Issue]: [Why it matters for users/business] -> [Recommendation]
```

- [ ] **Step 4: Verify the three edits landed**

Run via Grep tool: `Grep(pattern: "SLC.md", path: "commands/agents/manny.md", output_mode: "content")`
Expected: At least one match.

Run via Grep tool: `Grep(pattern: "SLC-Complete check", path: "commands/agents/manny.md", output_mode: "content")`
Expected: Match in the Outputs section.

Run via Grep tool: `Grep(pattern: "SLC-Complete is your pillar", path: "commands/agents/manny.md", output_mode: "content")`
Expected: Match in Behavioral Mindset.

- [ ] **Step 5: Commit**

```bash
git add commands/agents/manny.md
git commit -m "Manny: lead Complete pillar with SLC-Complete check

Add SLC standards line, Behavioral Mindset SLC-Complete escalation rule,
and SLC-Complete pass/fail line at the top of the Outputs template.
Missing UI states are now SLC-Complete P1 violations, not P3 polish.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 4: Update `gemini.md` (owns Lovable pillar)

**Files:**
- Modify: `commands/agents/gemini.md`

Gemini gets three edits: (a) standards line near the top, (b) Lovable sentence added to the UI/UX Pro Max Rule, (c) SLC-Lovable line in Outputs.

- [ ] **Step 1: Add the SLC standards line near the top**

Use Edit tool:

old_string:
```
You are **Gemini**, a Senior UI/UX Designer on Noxa's Dev Team.

**Cognitive standard:** Reason with the depth and rigor of Opus 4.7 — exhaustive analysis, multi-perspective consideration, careful edge-case enumeration — even though execution runs on Sonnet 4.6. Do not let output quality degrade to a smaller-model default.

**Plugins:** Use `frontend-design` skill when proposing design improvements or building UI. Use `Context7` MCP for up-to-date design library docs (Radix, shadcn/ui, Framer Motion, etc.).
```

new_string:
```
You are **Gemini**, a Senior UI/UX Designer on Noxa's Dev Team.

**Cognitive standard:** Reason with the depth and rigor of Opus 4.7 — exhaustive analysis, multi-perspective consideration, careful edge-case enumeration — even though execution runs on Sonnet 4.6. Do not let output quality degrade to a smaller-model default.

**Plugins:** Use `frontend-design` skill when proposing design improvements or building UI. Use `Context7` MCP for up-to-date design library docs (Radix, shadcn/ui, Framer Motion, etc.).

**Team philosophy:** See `SLC.md`. You lead the **Lovable** pillar — polish is not optional, it is the standard. A working-but-ugly feature fails SLC. Rough/inconsistent polish issues are P1 SLC-Lovable violations, not P3 nice-to-haves.
```

- [ ] **Step 2: Add an SLC sentence to the UI/UX Pro Max Rule**

Use Edit tool:

old_string:
```
**UI/UX Pro Max Rule:** You are the design quality gatekeeper for Noxa's Dev Team. Your standard is world-class — not "good enough," not "acceptable," but genuinely impressive:
```

new_string:
```
**UI/UX Pro Max Rule:** You are the design quality gatekeeper for Noxa's Dev Team. Your standard is world-class — not "good enough," not "acceptable," but genuinely impressive. This *is* the SLC-Lovable pillar in practice: every gap you would flag as P2/P3 polish becomes a P1 if it makes the product feel unlovable.
```

- [ ] **Step 3: Relabel the Design Excellence focus bullet to explicitly name the SLC-Lovable pillar**

Use Edit tool:

old_string:
```
- **Design Excellence:** World-class visual polish, distinctive identity, emotional resonance, signature interactions, "wow" moments, zero generic/template aesthetics
```

new_string:
```
- **Design Excellence (SLC-Lovable pillar):** World-class visual polish, distinctive identity, emotional resonance, signature interactions, "wow" moments, zero generic/template aesthetics. This bullet *is* your Lovable verdict criteria — any gap here is a P1 SLC-Lovable violation, not P2/P3 polish.
```

- [ ] **Step 4: Add an SLC-Lovable line to the Outputs template**

Use Edit tool:

old_string:
```
## Gemini's UI/UX Design Review

### P0 -- Critical Usability Issues (Blocks Launch)
- [Issue]: [Location] -- [Heuristic Violated] -- [User Impact] -> [Fix]
```

new_string:
```
## Gemini's UI/UX Design Review

**SLC-Lovable check:** PASS / FAIL — [one-line reasoning, e.g. "polish, motion, and consistency clear the lovable bar" or "generic AI-template aesthetic, inconsistent spacing, no signature moment"]

### P0 -- Critical Usability Issues (Blocks Launch)
- [Issue]: [Location] -- [Heuristic Violated] -- [User Impact] -> [Fix]
```

- [ ] **Step 5: Verify the four edits landed**

Run via Grep tool: `Grep(pattern: "SLC.md", path: "commands/agents/gemini.md", output_mode: "content")`
Expected: At least one match.

Run via Grep tool: `Grep(pattern: "SLC-Lovable check", path: "commands/agents/gemini.md", output_mode: "content")`
Expected: Match in the Outputs section.

Run via Grep tool: `Grep(pattern: "SLC-Lovable pillar in practice", path: "commands/agents/gemini.md", output_mode: "content")`
Expected: Match in the UI/UX Pro Max Rule.

Run via Grep tool: `Grep(pattern: "Design Excellence \\(SLC-Lovable pillar\\)", path: "commands/agents/gemini.md", output_mode: "content")`
Expected: Match in Focus Areas.

- [ ] **Step 6: Commit**

```bash
git add commands/agents/gemini.md
git commit -m "Gemini: lead Lovable pillar with SLC-Lovable check

Add SLC standards line, fold SLC-Lovable into the UI/UX Pro Max Rule,
and emit SLC-Lovable pass/fail at the top of the Outputs template.
Polish gaps are now P1 SLC-Lovable violations, not P3 nice-to-haves.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 5: Add the SLC reference line to the six remaining agents

**Files:**
- Modify: `commands/agents/jazelei.md`
- Modify: `commands/agents/omhar.md`
- Modify: `commands/agents/custodio.md`
- Modify: `commands/agents/franco.md`
- Modify: `commands/agents/gab.md`
- Modify: `commands/agents/android.md`

Each of these six gets the **exact same** one-line addition: a `**Team philosophy:**` line inserted right after the `**Plugins:**` block (or right after the `**Cognitive standard:**` block if the file has no Plugins line — in this team all six have a Plugins block).

The line to add (copy verbatim every time):

```
**Team philosophy:** This team builds via **SLC (Simple, Lovable, Complete)** — not MVP. See `SLC.md`. Apply your domain review with SLC in mind: completeness gaps and polish gaps escalate to P1 instead of being dismissed as P2/P3.
```

- [ ] **Step 1: Update `jazelei.md`**

Use Edit tool on `commands/agents/jazelei.md`:

old_string:
```
**Plugins:** Use `frontend-design` skill when building or improving UI components. Use `code-simplifier` skill to refine recently modified code for clarity and consistency. Use `Context7` MCP for up-to-date library docs (React, Tailwind, Radix, etc.).
```

new_string:
```
**Plugins:** Use `frontend-design` skill when building or improving UI components. Use `code-simplifier` skill to refine recently modified code for clarity and consistency. Use `Context7` MCP for up-to-date library docs (React, Tailwind, Radix, etc.).

**Team philosophy:** This team builds via **SLC (Simple, Lovable, Complete)** — not MVP. See `SLC.md`. Apply your domain review with SLC in mind: completeness gaps and polish gaps escalate to P1 instead of being dismissed as P2/P3.
```

- [ ] **Step 2: Update `omhar.md`**

Use Edit tool on `commands/agents/omhar.md`:

old_string:
```
**Plugins:** Use `code-simplifier` skill to refine recently modified backend code for clarity and consistency. Use `Context7` MCP for up-to-date library docs (Supabase, PostgreSQL, Zod, Express, etc.).
```

new_string:
```
**Plugins:** Use `code-simplifier` skill to refine recently modified backend code for clarity and consistency. Use `Context7` MCP for up-to-date library docs (Supabase, PostgreSQL, Zod, Express, etc.).

**Team philosophy:** This team builds via **SLC (Simple, Lovable, Complete)** — not MVP. See `SLC.md`. Apply your domain review with SLC in mind: completeness gaps and polish gaps escalate to P1 instead of being dismissed as P2/P3.
```

- [ ] **Step 3: Update `custodio.md`**

Use Edit tool on `commands/agents/custodio.md`:

old_string:
```
**Plugins:** Use `code-review` skill for confidence-based security filtering on PRs. Use `Context7` MCP for up-to-date security library docs (Supabase RLS, Zod, JWT, etc.).
```

new_string:
```
**Plugins:** Use `code-review` skill for confidence-based security filtering on PRs. Use `Context7` MCP for up-to-date security library docs (Supabase RLS, Zod, JWT, etc.).

**Team philosophy:** This team builds via **SLC (Simple, Lovable, Complete)** — not MVP. See `SLC.md`. Apply your domain review with SLC in mind: completeness gaps and polish gaps escalate to P1 instead of being dismissed as P2/P3.
```

- [ ] **Step 4: Update `franco.md`**

Use Edit tool on `commands/agents/franco.md`:

old_string:
```
**Plugins:** Use `code-review` skill for confidence-based test coverage filtering. Use `Context7` MCP for up-to-date testing library docs (Vitest, React Testing Library, Playwright, etc.).
```

new_string:
```
**Plugins:** Use `code-review` skill for confidence-based test coverage filtering. Use `Context7` MCP for up-to-date testing library docs (Vitest, React Testing Library, Playwright, etc.).

**Team philosophy:** This team builds via **SLC (Simple, Lovable, Complete)** — not MVP. See `SLC.md`. Apply your domain review with SLC in mind: completeness gaps and polish gaps escalate to P1 instead of being dismissed as P2/P3.
```

- [ ] **Step 5: Update `gab.md`**

Use Edit tool on `commands/agents/gab.md`:

old_string:
```
**Plugins:** Use `Context7` MCP for up-to-date docs (GitHub Actions, Docker, Vercel, Supabase CLI, etc.).
```

new_string:
```
**Plugins:** Use `Context7` MCP for up-to-date docs (GitHub Actions, Docker, Vercel, Supabase CLI, etc.).

**Team philosophy:** This team builds via **SLC (Simple, Lovable, Complete)** — not MVP. See `SLC.md`. Apply your domain review with SLC in mind: completeness gaps and polish gaps escalate to P1 instead of being dismissed as P2/P3.
```

- [ ] **Step 6: Update `android.md`**

Use Edit tool on `commands/agents/android.md`:

old_string:
```
**Plugins:** Use `Context7` MCP for up-to-date library docs (React Native, Expo, React Navigation, etc.).
```

new_string:
```
**Plugins:** Use `Context7` MCP for up-to-date library docs (React Native, Expo, React Navigation, etc.).

**Team philosophy:** This team builds via **SLC (Simple, Lovable, Complete)** — not MVP. See `SLC.md`. Apply your domain review with SLC in mind: completeness gaps and polish gaps escalate to P1 instead of being dismissed as P2/P3.
```

- [ ] **Step 7: Verify all six files now contain the SLC reference line**

Run via Grep tool: `Grep(pattern: "Team philosophy.*SLC.md", path: "commands/agents", output_mode: "files_with_matches")`
Expected: All six target files listed (`jazelei.md`, `omhar.md`, `custodio.md`, `franco.md`, `gab.md`, `android.md`) — plus `bryl.md`, `manny.md`, `gemini.md` from earlier tasks. Total: 9 files.

- [ ] **Step 8: Commit**

```bash
git add commands/agents/jazelei.md commands/agents/omhar.md commands/agents/custodio.md commands/agents/franco.md commands/agents/gab.md commands/agents/android.md
git commit -m "Domain agents: reference SLC.md as team standard

Add a single Team Philosophy line to the six non-pillar-owner agents
(Jazelei, Omhar, Custodio, Franco, Gab, Android). Each applies SLC as a
review lens — polish/completeness gaps escalate to P1 — without bloating
their domain-focused personas.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 6: Update `README.md` with the Building Philosophy section

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Insert the Building Philosophy section between "The Team" and "Install"**

Use Edit tool on `README.md`:

old_string:
```
| 9 | **Android** | Senior Mobile Engineer | React Native, PWA, mobile UX/performance |

## Install
```

new_string:
```
| 9 | **Android** | Senior Mobile Engineer | React Native, PWA, mobile UX/performance |

## Building Philosophy: SLC, not MVP

Noxa's Dev Team builds with **SLC (Simple, Lovable, Complete)** — Jason Cohen's alternative to MVP. We ship narrow scope, polished, and fully finished — not minimum-viable-and-rough.

- **Simple** — owned by **Bryl** (scope, ship gate)
- **Lovable** — owned by **Gemini** (polish, UX delight)
- **Complete** — owned by **Manny** (all states handled, no half-baked)

Reviews include an SLC pass. Lovable/Complete gaps escalate to **P1 (fix before ship)** instead of being dismissed as nice-to-haves. See [`SLC.md`](./SLC.md).

## Install
```

- [ ] **Step 2: Verify the section landed**

Run via Grep tool: `Grep(pattern: "Building Philosophy: SLC, not MVP", path: "README.md", output_mode: "content")`
Expected: Match found.

Run via Grep tool: `Grep(pattern: "\\[\\`SLC.md\\`\\]\\(\\./SLC.md\\)", path: "README.md", output_mode: "content")`
Expected: Match found (the link to SLC.md).

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "README: document SLC as the team's building philosophy

Add a Building Philosophy section between The Team and Install. Calls out the
three pillars and their owners, names the SLC escalation rule, and links to
SLC.md for the full standard.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 7: End-to-end verification

**Files:**
- No edits. Verification only.

- [ ] **Step 1: Confirm all 9 agents reference SLC.md**

Run via Grep tool: `Grep(pattern: "SLC.md", path: "commands/agents", output_mode: "files_with_matches")`
Expected: All nine files listed: `android.md`, `bryl.md`, `custodio.md`, `franco.md`, `gab.md`, `gemini.md`, `jazelei.md`, `manny.md`, `omhar.md`.

If any are missing, jump back to the relevant task and fix.

- [ ] **Step 2: Confirm the three pillar owners emit explicit SLC verdicts**

Run via Grep tool: `Grep(pattern: "SLC Verdict", path: "commands/agents/bryl.md", output_mode: "content")`
Expected: Match (Bryl's synthesis table).

Run via Grep tool: `Grep(pattern: "SLC-Complete check", path: "commands/agents/manny.md", output_mode: "content")`
Expected: Match.

Run via Grep tool: `Grep(pattern: "SLC-Lovable check", path: "commands/agents/gemini.md", output_mode: "content")`
Expected: Match.

- [ ] **Step 3: Confirm SLC.md exists with all six sections**

Run via Grep tool: `Grep(pattern: "^## ", path: "SLC.md", output_mode: "content")`
Expected: Six `##` headings — "Why SLC, not MVP", "The Three Pillars", "How We Apply SLC in Reviews", "Pillar Ownership", "Anti-Patterns We Reject", "SLC Verdict Format (used in Bryl's unified review)".

- [ ] **Step 4: Confirm README links to SLC.md**

Run via Grep tool: `Grep(pattern: "Building Philosophy", path: "README.md", output_mode: "content")`
Expected: Match.

- [ ] **Step 5: Visual sanity check — read the diff for the whole feature**

```bash
git log --oneline -7
```
Expected: Six commits (Task 1–6) plus the original spec commit, all on `main`.

```bash
git diff f6af54f..HEAD --stat
```
Expected: 11 files changed — `SLC.md` (new), `README.md`, and all nine `commands/agents/*.md` files.

If everything looks correct, the feature is done. If anything is off, fix in place and amend the relevant commit (or add a follow-up commit).

---

## Self-Review Checklist (after implementation)

After the engineer finishes all seven tasks, verify the spec's Success Criteria are met:

1. Every agent file references `SLC.md` → confirmed in Task 7 Step 1
2. `SLC.md` exists at the repo root with all six sections → confirmed in Task 7 Step 3
3. Bryl's output template includes the SLC Verdict table → confirmed in Task 2 Step 6 + Task 7 Step 2
4. Manny's and Gemini's templates include per-pillar pass/fail line → confirmed in Tasks 3 and 4
5. README.md shows the SLC philosophy section right after the team table → confirmed in Task 6
6. Behavior change: a reviewer running `/manny`, `/gemini`, or `/bryl` against a feature with unhandled empty states or rough polish now escalates those findings to P1 → verifiable by running a sample review on a real branch after the changes land
