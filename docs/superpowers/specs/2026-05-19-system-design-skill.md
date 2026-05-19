# Design Spec: `system-design-patterns` Skill (baked into Bryl)

**Date:** 2026-05-19
**Status:** Approved (brainstorming sign-off)
**Topic:** A reusable skill that lets Bryl pick an appropriate web/backend/data architecture for a project, explain why, and lay out scaling + maintenance.

---

## Problem

Bryl currently plans features within an existing codebase (`/noxa-build` Phase 1). He has no help when the user wants:
- A clone of a known product ("clone Twitter")
- A site modeled after an existing one ("design like https://posthog.com" or a pasted screenshot)
- An architecture from a pure description ("recipe-sharing site with real-time chat")

Without a curated catalog and a decision rubric, Bryl reasons from first principles every time — inconsistent, slow, and easy to over- or under-engineer.

A standalone skill solves this without adding a new agent or a new top-level command. Bryl invokes the skill when needed; the user accesses it via solo `/bryl` or via `/noxa-build` Phase 1 when planning is architecturally novel.

---

## Goals

- One reusable skill file: `skills/system-design-patterns.md`.
- Bryl is the only persona that points to it (for now). Other agents can invoke it later if useful.
- Four input modes: named product, URL, screenshot, pure description.
- Decision rubric uses 4 dimensions (scale, team, consistency, budget). Bryl *infers* when explicit, *asks one focused question* only when a critical dimension is missing.
- Output is consistent every time: picked pattern + reference projects using it + architecture diagram + why it matters + scaling roadmap + maintenance playbook + anti-patterns + cost shape.
- Backwards-compatible — no behavior change to existing commands; Bryl gains a capability via persona addition and one solo-command tool grant.

## Non-goals

- Mobile, frontend-only, AI/ML, data-engineering patterns. (Web + backend + data only — keeps skill ~400-500 lines.)
- Live per-call WebSearch research — the catalog is baked in once during implementation.
- Auto-generating code from the architecture decision. The skill outputs guidance, not scaffolding.
- A separate `/system-design` slash command. Solo `/bryl` and `/noxa-build` Phase 1 cover all invocation paths.

---

## Architecture

### Skill file layout

`skills/system-design-patterns.md`, single file, ~450 lines, structured as:

1. **YAML frontmatter** — `name` + `description`.
2. **When to invoke** — solo `/bryl` for Q&A; `/noxa-build` Phase 1 when feature is architecturally novel.
3. **Step 0 — Input analysis** — the 4-mode logic (named product / URL / screenshot / description).
4. **Step 1 — Decision rubric** — 4 dimensions (target scale, team size, consistency needs, budget tier). Infer-or-ask-once.
5. **Step 2 — Pattern catalog** — 15-20 patterns, each with:
   - Definition
   - When to pick / when NOT to pick
   - Scaling path: 10k → 100k → 1M → 10M users
   - Maintenance gotchas
   - Anti-patterns specific to it
6. **Step 3 — Reference project map** — 15 named products with pre-mapped architectures.
7. **Step 4 — Output template** — fixed shape Bryl returns every time.

### Bryl persona pointer

Add a new section to `commands/agents/bryl.md`:

```
## Architectural decisions (system design)

When asked to design a new system, clone a known product, model after an
existing site, or make architectural decisions during /noxa-build Phase 1:

1. Identify the input mode (named product / URL / screenshot / description).
2. If URL or screenshot: load it (WebFetch for URL, vision for image),
   extract UX/feature signals.
3. Read the prompt for the 4 decision dimensions (scale, team, consistency,
   budget). Infer when explicit.
4. If a critical dimension is missing AND would change the answer,
   ask ONE focused question via AskUserQuestion (e.g. "Scale target?
   MVP/10k, growth/100k, or mature/1M+?"). Do not interrogate.
5. Invoke Skill("system-design-patterns").
6. Output per the skill's template.
```

### Bryl solo command tool grant

`commands/bryl.md` — add `WebFetch` to `allowed-tools` so Bryl can load URLs when invoked solo. (Screenshots use Claude's built-in vision, no extra tool needed.)

### Integration with `/noxa-build`

`/noxa-build` Phase 1 already spawns Bryl. The existing Planning Mode in `commands/agents/bryl.md` lists Pre-flight skills (`react-best-practices`, `typescript-best-practices`). When the architecture is novel (not just adding a feature to an existing pattern), Bryl invokes `system-design-patterns` too. This is the SAME skill, just invoked from a different entry point — no orchestrator change needed.

---

## The 4 input modes (Step 0)

```
Mode A — Named product:
  Prompt example: "/bryl clone Twitter for 100k users"
  Action: match against the Reference project map. Use that entry directly.

Mode B — URL:
  Prompt example: "/bryl design like https://posthog.com"
  Action: WebFetch the URL. Extract:
    - What the product does (landing copy, feature list)
    - Load-bearing UX patterns (dashboard, infinite scroll, checkout, auth)
    - Architecture signals (live updates -> websockets/SSE, charts -> time-series DB,
      marketplace -> multi-tenant, etc.)
  Classify the product into a catalog category, then map to closest pattern
  or reference project.

Mode C — Screenshot:
  Prompt example: "/bryl [image] I want this"
  Action: Use vision to extract observable UX patterns. Lower confidence than
  URL — note the gap and ask ONE follow-up if needed (e.g. "Is this real-time
  or static?").

Mode D — Description:
  Prompt example: "/bryl recipe-sharing site with real-time chat"
  Action: No external source. Apply the decision rubric directly on described
  features.
```

---

## Decision rubric (Step 1)

The 4 dimensions Bryl reads from the prompt (or asks about if missing):

| Dimension | Inferable signals | Typical values |
|---|---|---|
| **Target scale** | "MVP", "1M users", "internal tool" | 10k / 100k / 1M / 10M |
| **Team size** | "solo project", "small team", "20 engineers" | 1-3 / 4-10 / 10+ |
| **Consistency** | "billing", "social feed", "chat" | eventual / strong / mixed |
| **Budget tier** | "lean", "side project", "VC-funded" | lean / standard / unconstrained |

If a critical dimension is missing AND would change the answer (e.g. monolith vs cell-based at different scales), Bryl asks ONE question. If it's not critical (e.g. budget tier when the choice is the same across budgets), Bryl proceeds with an assumption stated explicitly in the output.

---

## Pattern catalog (Step 2) — 15-20 patterns

Each entry follows the same template. The full list (subject to research validation during implementation):

1. Monolith
2. Modular monolith
3. Microservices
4. Serverless / FaaS
5. Event-driven (message queue + consumers)
6. CQRS
7. Event sourcing
8. Hexagonal / Clean architecture
9. Cell-based architecture
10. Read-replica scaling
11. Sharded data (horizontal partitioning)
12. CDN-cached delivery
13. Saga / orchestration
14. BFF (Backend-for-Frontend)
15. API gateway
16. Service mesh
17. Multi-tenant SaaS (single DB / per-tenant DB / hybrid)
18. Pub/Sub fan-out
19. Write-ahead log / Kafka-as-source-of-truth
20. Lakehouse / OLAP separation (data tier)

Pattern entries are TBD-validated against current 2026 practice during implementation.

### Per-pattern entry template

```
## <Pattern name>
**Definition:** <1-2 sentences>
**When to pick:** <conditions>
**When NOT to pick:** <conditions — equally important>
**Scaling path:**
- 10k users: <what to do, what NOT to add yet>
- 100k users: <changes>
- 1M users: <changes>
- 10M users: <changes>
**Maintenance gotchas:** <real ops problems this pattern creates>
**Anti-patterns specific to this:** <known traps>
```

---

## Reference project map (Step 3) — 15 named products

| Category | Project | Primary pattern |
|---|---|---|
| Social | Twitter / X | Event-driven + read-replicas + CDN-cached timeline |
| Social | Reddit | Read-heavy monolith → sharded by subreddit |
| Social | Instagram | Sharded photos + CDN + ML ranking pipeline |
| Social | TikTok | Event-driven + recommendation ML + CDN-heavy |
| Social | Discord | Pub/sub real-time + per-guild sharding |
| SaaS | Slack | Per-workspace sharding + websockets + search index |
| SaaS | Notion | Block-based CRDT + offline sync + multi-tenant |
| SaaS | Linear | Local-first + sync engine + GraphQL |
| SaaS | Figma | OT/CRDT collaborative + WebGL render + multi-tenant |
| SaaS | GitHub | Monorepo + Git LFS + event-driven actions |
| Fintech | Stripe | CQRS + event sourcing + saga for payments |
| Commerce | Shopify | Multi-tenant SaaS + modular monolith + queues |
| Marketplace | Uber | Geo-sharded dispatch + event-driven + multi-region |
| Marketplace | Airbnb | Monolith → microservices + search ML |
| Media | YouTube | CDN-heavy + transcoding pipeline + recommendation ML |

Each entry expands inside the skill with key components, scale-up moves, and pattern-specific anti-patterns. (Example given in brainstorming for Twitter.)

---

## Output template (Step 4)

Bryl returns this shape every time:

```
## Architecture Recommendation: <project>

**Picked pattern:** <pattern name>
**Reference projects using it:** <list>
**Inferred dimensions:**
- Scale: <10k / 100k / 1M / 10M>
- Team: <1-3 / 4-10 / 10+>
- Consistency: <eventual / strong / mixed>
- Budget: <lean / standard / unconstrained>
- Source: <named product | URL | screenshot | description>

### Architecture diagram
[Mermaid flowchart]

### Why this pattern matters here
[3-5 sentences: what problem it solves for your specific scale + needs]

### Scaling roadmap
- **10k users:** <stack, infra, what you DON'T need yet>
- **100k users:** <changes>
- **1M users:** <changes>
- **10M users:** <changes>

### Maintenance playbook
- **Watch:** <key metrics — p99 latency, error rate, queue depth, cache hit ratio>
- **Alert on:** <specific thresholds>
- **Monthly hygiene:** <log rotation, index review, dependency audit>
- **Quarterly:** <load test, capacity review, runbook update>

### Anti-patterns to avoid
- <pattern-specific traps>

### Estimated cost shape (rough monthly $)
- 10k: $X-Y
- 100k: $X-Y
- 1M: $X-Y
```

---

## Research plan (executed during implementation)

Before writing skill content, use WebSearch to validate:
1. **The 20 patterns are current as of May 2026** — recent shifts (post-RSC frontend, cell-based architecture mainstreaming, AI-augmented inference layers, edge compute patterns) should be reflected.
2. **The 15 reference projects' architectures are accurate** — sample 2-3 high-traffic ones (Stripe, Twitter, Discord) against their public engineering posts to ground the descriptions in real practice.
3. **Cost shapes are realistic** — sample 1-2 cloud calculator quotes for 100k/1M scale tiers.

Research is one task in the implementation plan, not in this spec.

---

## Token cost shape

- Solo `/bryl "clone Twitter for 100k"`: ~10-15k tokens (Bryl loads persona + skill file + outputs template).
- `/noxa-build` Phase 1 invocation: adds ~3-5k to Bryl's existing planning cost (skill loads on top of persona).
- WebFetch (Mode B): one extra ~5-10k tokens for the URL load.
- Vision (Mode C): no token surcharge — image goes in the user's input.

---

## Files to create or edit

### New (1)
- `skills/system-design-patterns.md` (~450 lines)

### Edited (2)
- `commands/agents/bryl.md` — add "## Architectural decisions (system design)" section
- `commands/bryl.md` — add `WebFetch` to `allowed-tools`

That is the entire surface.

---

## Coexistence with `/noxa-build`

The skill is one more capability Bryl gains. `/noxa-build` Phase 1 doesn't need orchestrator changes — Bryl's persona already includes a `Skill()` invocation step during planning, and the new architectural-decisions section adds `system-design-patterns` to the list Bryl considers loading.

Solo `/bryl` works for ad-hoc architecture Q&A without going through the full pipeline.

---

## Risks

1. **Pattern catalog goes stale.** May 2026 mainstream patterns drift over months. Mitigation: research-during-implementation grounds it accurately at write time; future skill-refresh task can re-validate against current practice in 6-12 months.
2. **Reference project map is opinionated.** Twitter's "real" architecture is partly public knowledge, partly inferred. Some entries (Linear local-first, Figma CRDT) are well-documented; others (TikTok ML pipeline specifics) are more rumor than spec. Mitigation: state in the skill that reference architectures are "best-known-public", not insider knowledge.
3. **URL-based mode (Mode B) can over-confidently classify.** Loading a landing page tells you marketing copy, not architecture. Bryl should treat URL-derived classification as a hypothesis, not a verdict — and state assumptions explicitly in the output.

---

## Out of scope (deferred)

- Mobile / frontend / AI / data-engineering patterns. Could be a separate skill (`mobile-architecture`, `ai-system-design`) if needed later.
- A standalone `/system-design` command. Solo `/bryl` and `/noxa-build` cover the entry points.
- Live per-call WebSearch validation. Could be added as a "freshness check" sub-skill if patterns rot.
- Auto-generating starter code from the picked pattern. Different concern from architecture selection.
