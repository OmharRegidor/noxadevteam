# `system-design-patterns` Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a `system-design-patterns` skill that lets Bryl pick a web/backend/data architecture from a project description, URL, screenshot, or named clone — with scaling roadmap, maintenance playbook, and anti-patterns.

**Architecture:** One new skill file (`skills/system-design-patterns.md`, ~450 lines) plus two small edits to Bryl (persona pointer + WebFetch grant on the solo command). Content is grounded in a research pass (WebSearch validation of patterns, reference projects, and cost shapes) committed as a persistent research artifact for future refresh cycles.

**Tech Stack:** Claude Code plugin (markdown skill + persona files + command frontmatter), WebSearch for research, WebFetch for the URL input mode at runtime.

**Spec reference:** `docs/superpowers/specs/2026-05-19-system-design-skill.md`

---

## File Structure

### New files (2)
- `docs/superpowers/research/2026-05-19-system-design-research.md` — research digest produced in Phase B; used by the skill writer; committed as a permanent reference
- `skills/system-design-patterns.md` — the skill itself

### Edited files (2)
- `commands/agents/bryl.md` — add `## Architectural decisions (system design)` section
- `commands/bryl.md` — add `WebFetch` to `allowed-tools`

### File responsibilities
- Research file = source of truth for pattern names, reference project architectures, and cost-shape numbers cited in the skill. The skill writer pulls from this file, not from web searches at write time.
- Skill file = standalone capability. Loadable by any agent that gets pointed at it; Bryl is the first.
- Persona edit on Bryl = the only pointer to the skill (for now).
- Command edit on `commands/bryl.md` = adds WebFetch so the URL input mode works when Bryl is invoked solo.

---

## Phase A — Pre-flight

### Task A1: Branch and verify

- [ ] **Step 1: Confirm working tree is clean and on main**

Run: `git status` then `git branch --show-current`
Expected: working tree clean; on `main`.

- [ ] **Step 2: Create feature branch**

Run: `git checkout -b feat/system-design-skill`
Expected: switched to a new branch.

- [ ] **Step 3: Create research directory if it doesn't exist**

Run: `mkdir -p docs/superpowers/research`
Expected: directory exists, no error.

---

## Phase B — Research

### Task B1: Compile system-design research digest (May 2026)

**Files:**
- Create: `docs/superpowers/research/2026-05-19-system-design-research.md`

This task does all research in one pass — patterns, reference projects, cost shapes — and writes a single structured digest. The Phase C skill-writer reads this file rather than re-searching at write time.

- [ ] **Step 1: Run pattern validation searches**

Use WebSearch for each of these queries (one per query, sequential):
- "modern system design patterns 2026 production architecture"
- "cell-based architecture vs microservices 2025 2026"
- "post-RSC frontend architecture 2025 2026"
- "edge compute serverless patterns 2026"
- "event sourcing CQRS adoption 2025"
- "modular monolith trend 2024 2025"

For each search, capture: any NEW pattern that should be in the catalog, any LEGACY pattern that's dying, any shift in when-to-pick guidance.

- [ ] **Step 2: Run reference project research**

For each of the 15 reference projects from the spec (Twitter/X, Reddit, Instagram, TikTok, Discord, Slack, Notion, Linear, Figma, GitHub, Stripe, Shopify, Uber, Airbnb, YouTube), WebSearch:
- "<project name> system architecture engineering blog"
- Goal: 1-3 confirmed facts about their stack/architecture per project (cite source).

Note that for 3-4 of the most-documented projects (Stripe, Twitter, Discord), sample 1-2 high-quality engineering blog posts via WebFetch to ground the description in real practice.

- [ ] **Step 3: Run cost-shape research**

WebSearch:
- "AWS cost estimate 100k users SaaS 2026"
- "cloud hosting cost 1M users web app 2025 2026"
- "Vercel Fly.io pricing comparison startup"

Capture rough monthly $ ranges for 10k / 100k / 1M user tiers across mainstream stacks. These become the "cost shape" entries in the skill.

- [ ] **Step 4: Write the research digest**

Write `docs/superpowers/research/2026-05-19-system-design-research.md` with this structure:

```
# System Design Research Digest — May 2026

## 1. Pattern catalog validation

For each of the 20 patterns from the spec:
- **<Pattern>:** STATUS = ACTIVE | DECLINING | STILL_MAINSTREAM
- One-line note on current adoption (May 2026 view).
- Citation: 1-2 search results that confirm the status.

Patterns to validate (from spec, in order):
1. Monolith
2. Modular monolith
3. Microservices
4. Serverless / FaaS
5. Event-driven
6. CQRS
7. Event sourcing
8. Hexagonal / Clean
9. Cell-based architecture
10. Read-replica scaling
11. Sharded data
12. CDN-cached delivery
13. Saga / orchestration
14. BFF
15. API gateway
16. Service mesh
17. Multi-tenant SaaS
18. Pub/Sub fan-out
19. Write-ahead log / Kafka-as-source-of-truth
20. Lakehouse / OLAP separation

## 2. Reference project architectures

For each of the 15 reference projects:
- **<Project>:** primary architecture pattern (one or two names)
- 2-4 bullet points of key technical decisions, ideally with engineering-blog citation
- Known scale milestones (if public)

## 3. Cost shapes by user tier

| Tier | Mainstream stack monthly $ range | Source |
|------|----------------------------------|--------|
| 10k users  | $X-Y | <citation> |
| 100k users | $X-Y | <citation> |
| 1M users   | $X-Y | <citation> |

Include rough breakdown per tier (compute, DB, CDN, observability).

## 4. New patterns / shifts to incorporate

Any pattern not in the original 20 that emerged in 2024-2026 and should be added or noted.

## 5. Anti-patterns surfaced by recent research

Common 2024-2026 architecture mistakes worth flagging in the skill (e.g. "premature microservices", "serverless without observability budget").
```

- [ ] **Step 5: Commit the research digest**

```
git add docs/superpowers/research/2026-05-19-system-design-research.md
git commit -m "$(cat <<'EOF'
Research digest: system-design patterns + reference architectures + cost shapes (May 2026)

Persistent reference used by skills/system-design-patterns.md.
Future skill refreshes re-validate against an updated version of this digest.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

Run `git log -1 --oneline` to confirm.

---

## Phase C — Write the skill file

### Task C1: Create `skills/system-design-patterns.md`

**Files:**
- Create: `skills/system-design-patterns.md`
- Read: `docs/superpowers/specs/2026-05-19-system-design-skill.md` (for structure)
- Read: `docs/superpowers/research/2026-05-19-system-design-research.md` (for content)

- [ ] **Step 1: Read the spec and the research digest**

Read both files fully. The spec defines the structure; the research digest fills the content. Do not search the web during this task — use only the research file.

- [ ] **Step 2: Write the skill file**

Create `skills/system-design-patterns.md` with this exact structure. Frontmatter and section headings are fixed; CONTENT within sections is grounded in the research digest.

```
---
name: system-design-patterns
description: Pick a web/backend/data architecture for a project. Returns selected pattern + reference projects + diagram + why it matters + scaling roadmap + maintenance playbook + anti-patterns + cost shape. Use when designing a new system, cloning a known product, modeling after an existing site (URL or screenshot), or making architectural decisions during /noxa-build Phase 1.
---

# System Design Patterns

## When to invoke
- Solo /bryl for architecture Q&A (e.g. "/bryl clone Twitter for 100k users")
- /noxa-build Phase 1 when the feature requires architectural decisions (not every feature needs this — only architecturally novel work)
- Anywhere Bryl is asked "what's the right architecture for X?"

---

## Step 0 — Identify the input mode

Four input modes. Identify which one applies BEFORE invoking the catalog:

### Mode A — Named product
Prompt example: `"clone Twitter for 100k users"`
Action: jump directly to the Reference project map (Step 3). Use the entry's primary pattern as the starting point; refine with the decision rubric (Step 1) for the user's specific scale/team/etc.

### Mode B — URL
Prompt example: `"design like https://posthog.com"` or any URL.
Action:
1. WebFetch the URL.
2. Extract signals from the page:
   - **What does the product do?** (landing copy, feature list)
   - **What are the load-bearing UX patterns?** (dashboard, real-time chart, infinite scroll, checkout, auth, video)
   - **Architecture signals from observable UX:**
     - Live data updates → websockets / SSE → event-driven candidate
     - Charts of time-series data → time-series DB
     - Multi-vendor marketplace → multi-tenant SaaS
     - Heavy media (video, audio, images) → CDN-heavy + transcoding pipeline
     - Collaborative editing → CRDT / OT
     - Geographic features (map, dispatch) → geo-sharding
3. Classify the product into a catalog category, then map to closest pattern OR closest reference project.
4. Continue to Step 1 (decision rubric).
**Caveat:** treat URL-derived classification as a hypothesis, not a verdict. State assumptions in the output.

### Mode C — Screenshot
Prompt example: `"[image] I want a website like this"`
Action: Use vision to extract observable UX patterns from the image. Lower confidence than Mode B (can't see signup flow, network calls, DOM). If a critical pattern signal is ambiguous, ask ONE follow-up question (e.g. "Is the data updating in real-time, or only on page load?").

### Mode D — Description
Prompt example: `"a recipe-sharing site with real-time chat"`
Action: No external source. Apply the decision rubric (Step 1) directly on the described features.

---

## Step 1 — Decision rubric

Read the prompt for these 4 dimensions. INFER when explicit. ASK ONE focused question only if a critical dimension is missing AND would change the answer.

| Dimension | Inferable signals | Typical values |
|---|---|---|
| **Target scale** | "MVP", "1M users", "internal tool" | 10k / 100k / 1M / 10M |
| **Team size** | "solo project", "small team", "20 engineers" | 1-3 / 4-10 / 10+ |
| **Consistency** | "billing", "social feed", "chat" | eventual / strong / mixed |
| **Budget tier** | "lean", "side project", "VC-funded" | lean / standard / unconstrained |

If you have to ask, use AskUserQuestion with the most discriminating dimension first (almost always: target scale).

State the inferred dimensions explicitly in the output so the user can catch wrong assumptions.

---

## Step 2 — Pattern catalog

[Insert 20 pattern entries here, one per pattern from the research digest's Section 1.
Per-pattern template — use this for EACH pattern:]

### <Pattern name>
**Definition:** [1-2 sentences from the research digest]
**Status (May 2026):** ACTIVE | DECLINING | STILL_MAINSTREAM (from research)
**When to pick:** [conditions where this is the right call]
**When NOT to pick:** [conditions where this is the wrong call — equally important]
**Scaling path:**
- **10k users:** [what to do at this tier, what NOT to add yet]
- **100k users:** [changes from previous tier]
- **1M users:** [changes from previous tier]
- **10M users:** [changes from previous tier]
**Maintenance gotchas:** [real ops problems this pattern creates over time]
**Anti-patterns specific to this:** [known traps]
**Reference projects using it:** [list from Section 2 of research digest]

[Apply this template to all 20 patterns. Write content from the research digest, not from memory.]

---

## Step 3 — Reference project map

[Insert 15 reference project entries here, drawn from the research digest's Section 2.
Per-project template — use this for EACH project:]

### <Project name>
**Category:** [Social / SaaS / Fintech / Commerce / Marketplace / Media]
**Primary pattern(s):** [from research digest]
**Key components:** [3-5 bullet points, from research]
**Scale-up moves (known or inferred):**
- 10k users → [what they did/would do]
- 100k users → [changes]
- 1M users → [changes]
- 10M users → [changes]
**Anti-patterns specific to this kind of product:** [traps]
**Citations (where available):** [eng blog links from research]

[Apply this template to all 15 reference projects from the spec, using research digest content.]

---

## Step 4 — Output template

When Bryl returns his architecture recommendation, he uses EXACTLY this template:

~~~
## Architecture Recommendation: <project>

**Picked pattern:** <pattern name>
**Reference projects using it:** <list from Step 3>
**Inferred dimensions:**
- Scale: <10k / 100k / 1M / 10M>
- Team: <1-3 / 4-10 / 10+>
- Consistency: <eventual / strong / mixed>
- Budget: <lean / standard / unconstrained>
- Input source: <named product | URL | screenshot | description>

### Architecture diagram

```mermaid
[Mermaid flowchart or system diagram showing the components and data flow]
```

### Why this pattern matters here
[3-5 sentences: what specific problem it solves at the user's stated scale + needs.
Reference the decision rubric — explain which dimensions drove the pick.]

### Scaling roadmap
- **10k users:** <stack, infra, what you DON'T need yet>
- **100k users:** <changes — read replicas? cache layer? sharding?>
- **1M users:** <changes — CDN? geo-distribution? CQRS split?>
- **10M users:** <changes — cell-based? multi-region? data tier rewrite?>

### Maintenance playbook
- **Watch:** <key metrics — p99 latency, error rate, queue depth, cache hit ratio>
- **Alert on:** <specific thresholds>
- **Monthly hygiene:** <log rotation, index review, dependency audit>
- **Quarterly:** <load test, capacity review, runbook update>

### Anti-patterns to avoid for this architecture
- <pattern-specific traps, drawn from the catalog entry>

### Estimated cost shape (rough monthly $, from research digest)
- 10k:  $X-Y
- 100k: $X-Y
- 1M:   $X-Y
~~~

---

## Reminders for the agent invoking this skill

- The pattern catalog is grounded in May 2026 research. Status flags (ACTIVE / DECLINING / STILL_MAINSTREAM) reflect that point in time.
- For URL/screenshot inputs, classification is a HYPOTHESIS, not a verdict. State assumptions in the output.
- Cost shapes are rough — they reflect mainstream stack pricing, not specific cloud provider quotes. State the assumption "rough monthly $".
- If the user's project doesn't match any reference and isn't typical of any cataloged pattern, fall back to Mode D (pure description rubric) and explain that no close reference was found.
```

The skill writer's job:
1. Replace `[Insert 20 pattern entries here...]` with 20 fully-written entries, one per pattern in the research digest's Section 1, using the per-pattern template.
2. Replace `[Insert 15 reference project entries here...]` with 15 fully-written entries, one per project in research digest Section 2, using the per-project template.
3. Keep the surrounding scaffolding (frontmatter, Step 0, Step 1, Step 4, Reminders) verbatim from this plan.

- [ ] **Step 3: Verify file structure**

Read `skills/system-design-patterns.md` back. Confirm:
- YAML frontmatter is valid (open `---`, `name`, `description`, close `---`)
- All 4 input modes (A through D) present in Step 0
- Decision rubric table with 4 dimensions present in Step 1
- 20 pattern entries in Step 2, each with all template fields
- 15 reference project entries in Step 3, each with all template fields
- Output template in Step 4 with all required sections
- Reminders section at end
- File is ~400-500 lines (rough check, not exact)

- [ ] **Step 4: Commit**

```
git add skills/system-design-patterns.md
git commit -m "$(cat <<'EOF'
Add skills/system-design-patterns: architecture decision skill for Bryl

Four input modes (named product, URL, screenshot, description), four-dimension
decision rubric (scale, team, consistency, budget), 20-pattern catalog with
scaling paths and maintenance playbooks, 15-product reference map, and a
fixed output template. Content grounded in the May 2026 research digest.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

Run `git log -1 --oneline` to confirm.

---

## Phase D — Wire into Bryl

### Task D1: Add "Architectural decisions" section to Bryl's persona

**Files:**
- Modify: `commands/agents/bryl.md`

- [ ] **Step 1: Read the current file**

Read `commands/agents/bryl.md` fully. Locate the existing `## Planning Mode (invoked by /noxa-build Phase 1)` section (added in an earlier change). The new section should be inserted AFTER Planning Mode but at the same heading level (`##`).

- [ ] **Step 2: Append the new section**

Use Edit. Identify the last few lines of the Planning Mode section (likely ending with "Discipline rules" content). For `old_string` use those last lines for unique anchor; for `new_string` keep those lines + a blank line + the new section below.

The new section content:

```

---

## Architectural decisions (system design)

When asked to design a new system, clone a known product, model after an existing site, or make architectural decisions during /noxa-build Phase 1:

1. Identify the input mode:
   - **Named product** ("clone Twitter")
   - **URL** ("design like https://posthog.com") — use WebFetch to load
   - **Screenshot** ("[image] like this") — use vision to extract UX patterns
   - **Description** ("recipe-sharing site with chat") — no external source
2. Read the prompt for the 4 decision dimensions: target scale, team size, consistency needs, budget tier. Infer when explicit.
3. If a critical dimension is missing AND would change the answer, ask ONE focused question via AskUserQuestion (e.g. "Scale target? MVP/10k, growth/100k, or mature/1M+?"). Do not interrogate.
4. Invoke `Skill("system-design-patterns")`.
5. Output per the skill's template (picked pattern + reference projects + diagram + why + scaling roadmap + maintenance playbook + anti-patterns + cost shape).

This applies to BOTH solo /bryl invocations AND /noxa-build Phase 1 when the planning involves a genuinely novel architecture (not just adding a feature to an existing pattern).
```

- [ ] **Step 3: Verify**

Read the modified file back. Confirm:
- Original sections (Traits, Behavioral Mindset, Focus Areas, Key Actions, Outputs, Boundaries, Deliverables, Planning Mode) are ALL still present, intact.
- New `## Architectural decisions (system design)` section is present, after Planning Mode.
- The new section includes the 5 numbered steps and references `system-design-patterns` skill by exact name.

- [ ] **Step 4: Commit**

```
git add commands/agents/bryl.md
git commit -m "$(cat <<'EOF'
Bryl: add Architectural decisions (system design) section pointing to new skill

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

### Task D2: Add WebFetch to Bryl's solo command allowed-tools

**Files:**
- Modify: `commands/bryl.md`

- [ ] **Step 1: Read the file**

Read `commands/bryl.md` (the SOLO command file, NOT the persona at `commands/agents/bryl.md`). Capture the current `allowed-tools:` line verbatim.

- [ ] **Step 2: Replace the allowed-tools line**

Use Edit with `replace_all: false`. `old_string` = the current `allowed-tools:` line exactly as written. `new_string` = same line with `WebFetch` added.

Example (adapt to actual current value):

Current likely value:
```
allowed-tools: Agent, Read, Grep, Glob, Bash(git:*), Bash(npm:*), Bash(ls:*), Edit, Write, LSP
```

New value:
```
allowed-tools: Agent, Read, Grep, Glob, Bash(git:*), Bash(npm:*), Bash(ls:*), Edit, Write, LSP, WebFetch
```

If `WebFetch` is already in the list, this is a no-op — verify and skip.

- [ ] **Step 3: Verify**

Read the file back. Confirm:
- Frontmatter still valid (open `---`, fields, close `---`).
- `WebFetch` is in the `allowed-tools` list.
- All previously-listed tools are still present.
- No body content changed.

- [ ] **Step 4: Commit**

```
git add commands/bryl.md
git commit -m "$(cat <<'EOF'
Bryl solo command: allow WebFetch for URL input mode in system-design

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

---

## Phase E — Smoke test

### Task E1: Verify everything loads cleanly

**Files:** none modified — verification only.

- [ ] **Step 1: Confirm all new files exist**

Run: `ls skills/system-design-patterns.md docs/superpowers/research/2026-05-19-system-design-research.md`
Expected: both file paths print without "No such file" errors.

- [ ] **Step 2: Verify YAML frontmatter on the new skill**

Read the first 5 lines of `skills/system-design-patterns.md`. Confirm:
- Opens with `---`
- Has `name: system-design-patterns`
- Has `description:` field
- Closes with `---`

- [ ] **Step 3: Verify persona edits preserve originals**

Read `commands/agents/bryl.md`. Confirm:
- All original headings present: `## Traits`, `## Behavioral Mindset`, `## Focus Areas`, `## Key Actions`, `## Outputs`, `## Boundaries`, `## Deliverables`
- The previously-added `## Planning Mode (invoked by /noxa-build Phase 1)` is still present
- The NEW `## Architectural decisions (system design)` section is present

Read `commands/bryl.md`. Confirm:
- Frontmatter intact
- `WebFetch` is in `allowed-tools`
- Original body content unchanged

- [ ] **Step 4: Verify skill content shape (basic sanity)**

Read `skills/system-design-patterns.md` and confirm by counting heading occurrences:
- One `## Step 0 — Identify the input mode` section
- One `## Step 1 — Decision rubric` section
- One `## Step 2 — Pattern catalog` section
- Inside Step 2: 20 `### <pattern>` sub-headings
- One `## Step 3 — Reference project map` section
- Inside Step 3: 15 `### <project>` sub-headings
- One `## Step 4 — Output template` section

If the counts are off (e.g. only 18 patterns, only 13 projects), flag as a problem.

- [ ] **Step 5: No commit** — verification only.

---

## Verification summary

After all phases complete:
- **4 commits** on `feat/system-design-skill` (A1 no commit, B1 research, C1 skill, D1 Bryl persona, D2 Bryl command, E1 no commit)
- **2 new files:** `docs/superpowers/research/2026-05-19-system-design-research.md`, `skills/system-design-patterns.md`
- **2 edited files:** `commands/agents/bryl.md`, `commands/bryl.md`
- **Zero behavior changes** to existing commands (verified by Phase E smoke test)
- **Bryl can now answer architecture questions** via `/bryl "clone X"`, `/bryl "design like <URL>"`, `/bryl "[screenshot] like this"`, or `/bryl "description of system"`
- **Bryl can also invoke the skill during /noxa-build Phase 1** when planning is architecturally novel (no orchestrator change needed)

### Future enhancements (not in this plan)
- Refresh the research digest annually as the catalog drifts.
- Extend the skill to mobile / AI / data-engineering patterns (separate skill files per the spec's non-goals).
- Add other agents (Omhar, Custodio) as additional persona pointers if they would benefit.
