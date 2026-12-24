# Noxa's Dev Team

A Claude Code plugin that spawns **9 senior specialist personas** to build, verify-and-fix,
or review your code — together as a coordinated team or individually as focused solo reviewers.

The team doesn't just *find* bugs and hand them back. Its **verify-and-fix loop** detects
bugs (static + runtime + visual), **fixes them**, and re-verifies — up to 3 rounds — so a
feature reaches you green, not broken.

Built for Claude Code. Ships as an installable plugin, with an `AGENTS.md` registry so other
`AGENTS.md`-aware assistants can discover the team too.

## The Team

| # | Name | Role | Strength |
|---|------|------|---------|
| 1 | **Bryl** | Senior PM / Team Lead | Scope, risk, unified synthesis |
| 2 | **Jazelei** | Senior Frontend Engineer | React, TypeScript, Tailwind, a11y, UI quality |
| 3 | **Omhar** | Senior Backend Engineer | APIs, Postgres/Supabase, system design, caching |
| 4 | **Custodio** | Senior Security Engineer | OWASP Top 10, auth, data protection, DDoS layers |
| 5 | **Franco** | Senior QA Engineer | Testing, edge cases, coverage |
| 6 | **Manny** | Senior Product Manager | UX flows, feature completeness, business value |
| 7 | **Gab** | Senior DevOps Engineer | CI/CD, Docker, deployment, monitoring |
| 8 | **Gemini** | Senior UI/UX Designer | UX discovery, visual polish, design system, world-class aesthetics |
| 9 | **Android** | Senior Mobile Engineer | React Native, PWA, mobile UX/performance |

## Building Philosophy: SLC, not MVP

Noxa's Dev Team builds with **SLC (Simple, Lovable, Complete)** — Jason Cohen's alternative to MVP. We ship narrow scope, polished, and fully finished — not minimum-viable-and-rough.

- **Simple** — owned by **Bryl** (scope, ship gate)
- **Lovable** — owned by **Gemini** (polish, UX delight)
- **Complete** — owned by **Manny** (all states handled, no half-baked)

Reviews include an SLC pass. Lovable/Complete gaps escalate to **P1 (fix before ship)** instead of being dismissed as nice-to-haves. See [`SLC.md`](./SLC.md).

## Install

```sh
/plugin marketplace add OmharRegidor/noxadevteam
/plugin install noxadevteam@omhar
```

## Usage

Three commands cover the workflow. Two of them **fix** bugs; one is a read-only advisor.

| Command | When | Builds? | Edits your code? |
|---------|------|---------|------------------|
| `/noxa-build "<feature>"` | Build something new from scratch | Yes | **Yes** — writes + auto-fixes (loop baked in) |
| `/noxa-extend "<feature>"` | Add a feature to an EXISTING codebase | Yes | **Yes** — writes + auto-fixes (with strict reuse + regression sweep) |
| `/noxa-verify [target]` | QA code that already exists | No | **Yes** — auto-fixes only |
| `/noxadevteam [target]` | Want a second opinion, no edits | No | No — read-only |

`/noxa-build`, `/noxa-extend`, and `/noxa-verify` share one engine: the **`verify-and-fix-loop` skill**.
`/noxadevteam` is kept deliberately read-only — a safe "advisor that never touches my files."

### Build a new feature (Grill → Plan → Mockup → Execute → Verify & Fix)

~~~
/noxa-build "add Stripe checkout for premium users"
/noxa-build "build a settings page with profile + notifications tabs"
~~~

`/noxa-build` runs the pipeline:

**Grilled first.** Before anything is sized or planned, Bryl asks you rounds of plain questions, each with a recommended answer, until nothing about what to build is unclear. Facts come from your code, never from you; there is no question limit, and you can say "use your recommendations" at any time. It ends with a "Here's what I understood" you confirm, saved as `.noxa/<slug>/inputs/brief.md` for every later step. (`grill-me`)

**Then hands-off.** Every question is asked up front: the grill ends with a readiness sweep (the questions a builder would otherwise stop on), Bryl checks the plan for anything a builder could still need, and the plan page shows your goals, the keys to add and the small calls the team will make on its own. Once you approve the mockup, nobody asks you anything until the final report. Open questions during the build become calls the team makes and logs in `calls-made.md`. Franco acts out each of your goals in the browser on video and judges it from the frames; a goal that is not met is fixed like a bug. (`hands-off-build`, `goal-check`)

**Then triage** — every run is scored into a tier (**T0 solo · T1 pair · T2 squad · T3 full**) that right-sizes the steps below; anything touching auth/payments/infra is forced to at least T2. **Every tier gets a security check:** Custodio's quick check (leaked keys, the 4 ship-blockers, server-side input checks, unsafe HTML or SQL, new-package audit, actions safe to receive twice) on T0 and T1, his full review on T2 and up. Tiers ≥ T1 also get **per-agent contracts** with exclusive file ownership, **enforced after the build** — any change a builder makes outside its lane is reverted. (`triage-tiers`, `contract-authoring`, `enforce-ownership`)

**T3 features also get a PRD** — Manny writes a product spec (user stories + acceptance criteria, Mermaid diagrams, and prior art) before Bryl plans, via `write-prd` and `diagram`.

0. **UX Discovery** *(UI-facing features only)* — Gemini asks **who the target user is** (a hard gate), then writes `.noxa/<slug>/inputs/ux-directive.md` (target user + simplest journey + acceptance criteria) that Bryl plans around and Jazelei builds to. Backend-only features skip this step.
1. **Pressure-test** *(non-trivial features)* — before investing in a full plan, a 4-lens panel (Omhar feasibility · Custodio security · Manny scope · Gemini UX) votes **GO / CAUTION / STOP** on the proposed approach. STOP pauses for you; CAUTION constraints become mandatory plan requirements. See `predict-pressure-test`.
2. **Plan** — Bryl (latest Opus) writes `.noxa/<slug>/plan.md` with scope, ERD (Mermaid), user flow, component spec, file-by-file tasks, and test scenarios. Bryl starts from the durable project map (`noxa-memory`) so it plans around what already exists. Then Bryl turns it into **a web page for you**: the same plan in plain words, with flow diagrams, who does what, the risks, and what saying yes costs. (`plan-page`)
3. **Plan checkpoint**: the page opens in your browser (and as a private claude.ai link when available); you approve, revise, or cancel.
4. **Fonts and colours** *(features with screens)*: while Bryl plans, Gemini researches the look. He reads the real fonts and colours of 5 to 8 leading sites in your category, searches the full Google Fonts and Fontshare catalogs, checks every palette for contrast and colour blindness with a script, and scores everything on one rubric. You get a page with **at least 3 ranked font pairs and 3 ranked palettes**, shown in the real fonts with a live preview, and you pick. Your pick (`look.md`) is used exactly by the mockup and the build. (`font-and-palette`)
   **Mockup** *(features with screens)*: Gemini mocks up the main screens, desktop and phone, in your project's real look, and you approve how it looks **before any code is written**. Jazelei builds to it, and the final visual review compares the real screens against it. (`huashu-design`, `ui-craft`)
5. **Tests first (TDD)** — before any app code, Franco writes the plan's `## Tests first` lines as failing tests (`test-first`), for frontend and backend logic.
6. **Execute** — Jazelei (frontend) + Omhar (backend) run in parallel on the latest Opus. Each invokes `code-reuse-auditor` before writing (no duplicate code). Jazelei also invokes `frontend-design` and `react-performance` per component (design quality + render-perf decisions). After writing: `dead-code-detector` and `file-size-guard` (no dead code, no >1000-line files). They make Franco's failing tests pass, then tidy the code with the tests green. Then Franco confirms every test passes and adds tests for any logic not yet covered (`unit-tests`).
7. **Verify & Fix** — the closed loop (max 3 rounds): detect → triage → fix → re-verify. On GREEN, the project map (`noxa-memory`) is refreshed so the next build starts smarter.

That last phase is the difference. Instead of reviewing the diff and halting, the team:

- **Detects** across lanes that all write one shared `findings.json`: static (typecheck/lint/build + dead-code/file-size), **runtime** (starts the app and drives it with Playwright — screenshots at 320/768/1440/2560 across loading/empty/error/success, plus console errors and failed requests), **visual** (Gemini reviews the rendered screenshots), **functional** (Franco), **clarity** (when a UX directive exists, Franco task-walks the journey as the target persona — confusion points keep the feature red until the user can complete it unaided), and **security** (Custodio).
- **Triages** — Bryl dedupes, sets severity with the SLC pass, and assigns an owner.
- **Fixes** — Jazelei (frontend) ∥ Omhar (backend) apply minimal targeted fixes, then the loop re-verifies. Repeats up to 3 rounds.
- **Delivers GREEN** — or, if a bug resists 3 rounds, **escalates** with a precise report of what's left and what was tried each round.
- **Governs security (Wave 2)** — the review pass is **Wave 2 — Independent Review**. Most security findings are auto-fixed like any bug, but Custodio can **VETO** a serious ship-blocking issue (RLS off, service key in client, no rate limiting, unauthenticated admin route) so it must be fixed the safe way and never ships as is (the loop does not stop to ask; it reaches you in the final report only if the safe fix fails), or **KILL** an approach that's unsafe by design so the loop halts for a re-plan. Bryl decides uphold vs. override; the loop's verdicts are `GREEN | VETOED | KILLED | ESCALATE | BLOCKED`.
- **Gates before review, cleans before ship (Waves 1→2→Mandate)** — after Build, a deterministic **9-Gate** (fmt·lint·tsc·unit·intg·build·e2e) must pass before Wave 2 runs (present gates hard-block; absent tooling is skipped). After a GREEN Wave 2, a blocking **Completion Mandate** runs `/simplify`, `/code-review`, reuse-audit, and dead-code removal, then **re-runs the 9-Gate** to prove the cleanups are safe and has Diwa log the run's learning. Finally the run **persists**: an ADR entry in `.noxa/memory/decisions.md` + a per-run `session.md`.

Artifacts land in `.noxa/<slug>/`. Screenshots, logs, and the working `findings.json` are gitignored (`.noxa/*/artifacts/`); the `.md` reports — including `verify-report.md` — are committed.

> **Runtime gracefully degrades.** If the app can't be started (backend-only, missing env), the loop skips the runtime + visual lanes, runs the rest, and clearly flags that runtime was not verified — it never hard-fails because the app couldn't run.

**Cost shape:** every persona runs on the latest Opus (no Sonnet tier), so quality is uniform but cost is higher than a mixed-model setup. The verify-and-fix loop can also run multiple rounds, so cost scales with how many bugs need fixing (clean features finish in one round, buggy ones cost more as they loop).

### Add to an existing codebase (Grill → Map → Plan → Mockup → Execute → Verify & Fix + Regression sweep)

~~~
/noxa-extend "add team invitations to the org settings page"
/noxa-extend "wire Stripe Connect into the existing payouts flow"
~~~

When you already have a working app and want to add a feature *into* it (not from scratch), `/noxa-extend` runs a 4-phase pipeline:

1. **Grill**: the same questions as `/noxa-build`, plus what must not change and what to reuse.
2. **Map** — Bryl (Opus) scans the codebase and writes `.noxa/<slug>/codebase-map.md`: stack, existing schemas, reusable components, design tokens, critical user flows, and protected files (middleware, auth, migrations).
3. **Gate #1** — you approve / revise / cancel the map. If Bryl misread something, fix it here before it taints planning.
4. **Plan** — Bryl writes `plan.md` (and the plan page) with two extra sections vs `/noxa-build`: a **Reuse plan** (what we will NOT build) and an **Extension contract** (new files, files-to-modify, files-not-touched). Protected files are blocked at this stage — if the plan tries to touch one, the orchestrator rejects it before you ever see it.
5. **Gate #2**: you approve, revise or cancel the plan page.
6. **Gate #3, the mockup**: Gemini mocks up the screens in the look of your existing app; you approve it before any code is written.
7. **Execute** — Jazelei + Omhar build with `code-reuse-auditor` running mandatorily before every file write. Bypassing the auditor or touching a Protected file is a halt condition.
8. **Verify & Fix** — the same loop as `/noxa-build`, plus a **regression sweep**: Franco drives the critical existing flows from the codebase map through Playwright. Any regression auto-escalates to P1 minimum severity. GREEN requires zero open regressions.

### Plan only, no building

```
/noxadevteam:plan "a booking system for a dental clinic"
```

Runs the front half of `/noxa-build` or `/noxa-extend` (whichever fits) and stops before any code is written: the grill, the plan page, and the mockup, each approved by you. To build it later, run `/noxadevteam:noxa-build <slug>` (or `noxa-extend`); it finds the approved plan and starts from there.

### Narrated demo video

```
/noxadevteam:demo-video http://localhost:3000 "the booking flow"
```

Franco writes a short script, you approve the words, then an AI voice explains each step while the browser shows it. You get one MP4 with captions. The free computer voice works with no setup; an OpenAI or ElevenLabs key gives a more human voice.

> **When to use which:** `/noxa-build` for empty/greenfield. `/noxa-extend` for "I have a working app, add this feature without breaking what's there." `/noxa-verify` for "I have code that already exists, just QA + fix it."

### Verify & fix existing code

```
/noxa-verify
/noxa-verify src/pages/CheckoutPage.tsx
/noxa-verify the settings feature
```

Runs the **same verify-and-fix loop** on code that already exists — handwritten, an older feature, or a branch that never went through `/noxa-build`. Detects bugs, fixes them, re-verifies, and hands you a green feature (or an escalation report). It edits your working tree but does **not** commit — review the diff and commit yourself.

### Team review — read-only second opinion (coordinated multi-agent)

```
/noxadevteam
/noxadevteam src/pages/CheckoutPage.tsx
/noxadevteam the new auth middleware
```

Bryl picks only the relevant specialists for the change, spawns them in parallel, then synthesizes a unified P0–P3 prioritized review with a ship/no-ship call. **Read-only by design** — it never edits your code. Reach for this when you want findings without changes (e.g. reviewing a PR, or deciding whether something's worth fixing). Want it to *also* fix? Use `/noxa-verify` instead.

### Solo review (any single specialist)

```
/jazelei src/components/Header.tsx
/omhar supabase/migrations/2026_user_tokens.sql
/custodio the login flow
/franco tests/auth.spec.ts
/gemini src/pages/HomePage.tsx
/gab .github/workflows/deploy.yml
/manny the new onboarding feature
/android src/mobile/
/bryl the release readiness
```

Each solo command runs just that specialist against the target and reports findings concisely.

**Franco also debugs.** Give `/franco` a *symptom* instead of a file — e.g. `/franco "the Save button does nothing"` — and he runs a **Debug & Fix Loop**: diagnose the root cause (reproducing UI bugs with Playwright), auto-dispatch Jazelei (UI) or Omhar (backend) to apply the fix, then re-verify with his QA. The loop repeats up to 3 rounds and stops when his QA confirms the symptom is gone (or escalates with a per-round history). `/franco <file>` still runs a standard QA review.

**Gemini designs UX-first.** Give `/gemini` a *feature or system* instead of a file — e.g. `/gemini "build an onboarding flow"` — and it runs **UX Discovery & Direction**: first it asks **who the target user is** (a hard gate — no design happens until the user is known), maps the simplest journey for *those* people, directs Jazelei to build it, then has Franco run a **Simplicity QA** that task-walks the app as that persona and flags anything that would make the user stop and think. The loop repeats up to 3 rounds until the experience is the simplest possible. `/gemini <file>` still runs a standard UI/UX review.

## How it works

- The team command (`/noxadevteam`) selects relevant agents based on what changed, spawns them in parallel via the Agent tool (all teammates run on the latest Opus), then Bryl synthesizes a unified review.
- Each specialist has a detailed persona file under `commands/agents/` describing their traits, focus areas, key actions, boundaries, and deliverables.
- Solo commands (`/jazelei`, `/omhar`, etc.) load the same persona file for a focused one-agent review.

### Diwa — your knowledge keeper (Obsidian)

Diwa logs what you learn straight into your Obsidian vault. `/log "<knowledge>"` auto-classifies it
(**Dev** vs **Life**), lightly polishes it, and files it as a note in `Learnings/` — creating a new
note or appending to the existing related one (no duplicates). `/recall "<topic>"` searches the
vault and tells you what you've already logged, with `[[links]]`. The vault is found automatically
(Obsidian's own config) or set explicitly via `NOXA_OBSIDIAN_VAULT`.

~~~
/log "finer espresso grind = slower, more bitter extraction"
/recall "espresso"
~~~

### Memory, privacy & guarantees

- **Project memory** — the team keeps a durable map of your repo in `.noxa/memory/` (stack,
  reusable components, design tokens, conventions, critical flows) plus an append-only
  `decisions.md`, plus `design-system.md` (exact component sizes and design choices, so new
  screens match old ones). Pipelines read it at the start and refresh it after a GREEN run, so the team
  stops re-learning your codebase from scratch every time. See `skills/noxa-memory.md`.
- **Privacy guard** — a PreToolUse hook (`hooks/privacy-block.cjs`) blocks the team from reading
  `.env`, private keys, and credentials during a run. Override deliberately with
  `NOXA_ALLOW_SECRETS=1`.
- **Read-only means read-only** — the advisor commands (`/noxadevteam`, `/bryl`, `/omhar`,
  `/custodio`, `/gab`, `/manny`, `/android`) never edit your code, and none of them pre-approves
  `Edit`/`Write` (the validator checks this on every push). `allowed-tools` pre-approves tools; it
  does not block others, so any edit would still need your OK. The one exception: `/noxadevteam`
  may save its report and action plan under `.noxa/` (`Edit(.noxa/**)`), so
  `/noxadevteam:noxa-extend <review-slug>` can build it.
- **Self-validation** — `node scripts/validate.mjs` (run in CI on every push/PR) checks every
  command's model, every `@agents/*.md` and `Skill("…")` reference, manifest validity, hook
  wiring, and guards against stale model strings. Broken references can't ship silently.
- **Cross-tool discovery** — `AGENTS.md` mirrors the team so `AGENTS.md`-aware assistants
  (Codex, Cursor, …) can discover the personas, commands, and skills as structured guidance.

## Structure

```
.claude-plugin/
  plugin.json           # Plugin manifest (+ hooks wiring)
  marketplace.json      # Single-plugin marketplace (for /plugin install)
AGENTS.md               # Cross-tool agent registry (Codex/Cursor discovery)
CHANGELOG.md            # Versioned change history
RELEASING.md            # Release checklist
commands/
  noxa-build.md         # Greenfield pipeline: UX → Pressure-test → Plan → Execute → Verify & Fix
  noxa-extend.md        # Brownfield pipeline: Map → Pressure-test → Plan → Execute → Verify & Fix + regression
  noxa-verify.md        # Verify & fix existing code (same loop, no build)
  noxadevteam.md        # Team coordinator (read-only review)
  log.md                # Diwa: log a learning to your Obsidian vault (write)
  recall.md             # Diwa: recall what you've logged about a topic (read-only)
  record.md             # Franco: record a site's motion on video → frames + declared timings
  plan.md               # Grill → plan page → mockup, then stop before any code (write)
  demo-video.md         # Franco: narrated demo video of a website (script + AI voice + browser)
  tech-updates.md       # Bryl: draft approved dashboard tech finds as skill edits on a branch
  {name}.md             # Solo-review wrapper for each specialist
  agents/
    {name}.md           # Full persona definition for each specialist
skills/
  nine-gate-quality.md    # Wave 1 deterministic gate (fmt·lint·tsc·unit·intg·build·e2e)
  completion-mandate.md   # Blocking finish: simplify · code-review · reuse · dead-code · re-gate · learn
  verify-and-fix-loop.md  # Wave 2 judgment review engine (detect → fix → re-verify)
  noxa-memory.md          # Durable cross-run project memory (+ ADR decisions log, design memory)
  predict-pressure-test.md # Pre-plan GO/CAUTION/STOP panel
  code-reuse-auditor.md   # Pre-write dedup check
  dead-code-detector.md   # Post-write dead-code scan
  file-size-guard.md      # Post-write file-size guard
  playwright-e2e.md       # E2E spec authoring
  system-design-patterns.md  # Architecture decisions (Bryl)
  knowledge-vault.md      # Diwa's Obsidian second-brain (log + recall)
  ui-ux-psychology.md     # Conversion floor: defaults · goal gradient · loss · anchoring + Truth Gate
  huashu-design.md        # Show-don't-describe: prototypes · variants · decks · motion + 5-dim grade
  plain-language-brief.md # Bryl's plain-English rule for every report a human reads
  video-capture/         # Record motion on video → frames an AI can read + declared CSS timings (Python + FFmpeg)
  ui-craft/              # UI craft standard: taste-skill + Vercel Web Interface Guidelines + DESIGN.md brands + 21st MCP + impeccable
  impeccable/            # Paul Bakaus's anti-slop design skill: craft floor, critique, audit, AI-tell detector (Apache 2.0, see NOTICE.md)
  section-playbook/      # No house style: goal first, best practice per section, 10 finish checks on every build
  quiet-premium/         # One style recipe: calm premium portfolios and small product sites (used only when it fits)
  grill-me/              # Bryl asks rounds of questions until the feature is clear → brief.md
  plan-page/             # Bryl's plan as a plain-words web page with flow diagrams (template.html)
  goal-and-loop/         # Goal lock (agents keep going until every goal is done), /goal, /loop, /ship and /steward
  test-first/            # TDD: Franco writes failing tests before any code; builders make them pass
  make-it-impossible/    # a mistake made twice becomes a lint, type or test (from Lauren Tan's pstack)
  no-useless-comments/   # only comments with an external URL are allowed; scan.py finds the rest
  unit-tests/            # Franco writes unit tests: new logic after builds, one per bug fixed
  hands-off-build/       # Ask everything before the build; no questions after; calls logged in calls-made.md
  goal-check/            # Your goals in goals.md, each acted out on video and judged from the frames
  codebase-graph/        # Graphify: a local knowledge graph of the code for mapping, impact, root cause and security tracing
  avoid-ai-tells/        # HARD RULE: no AI-default fonts, gradients, layouts, words or code habits (scan.py)
  audience-design/       # Design settings per audience: kids by age, teens, adults, professionals, older adults
  color-system/          # Visual-weight budget, OKLCH scales, semantic tokens, dark mode, contrast, colour meaning
  responsive-layout-and-sizing/ # Target sizes per platform, button/spacing/type scales, mobile-first, patterns
  design-system-and-handoff/ # W3C tokens, every state, handoff spec, minimalism, trends, Liquid Glass, Material 3, app-screen rules, quick tests
  information-architecture/ # Site/app map, navigation, 3-tap rule, search, URLs, onboarding
  ux-writing/            # Buttons, errors, empty states, confirmations, one name per thing
  dashboards-and-data-display/ # KPIs with context, the right chart (maps, flows, networks), large data, tables on phones, states
  ai-interface-design/   # Streaming, sources, edit/retry, confirmed AI actions, limits, feedback
  tech-trial/            # Check current docs (Context7) every time; trial anything new outside the project
  backend-structure/     # Folders by feature, thin routes, services, repositories, enforced imports, config
  api-design-standard/   # RFC 9457 errors, one schema -> validation + types + OpenAPI, pagination, versioning
  database-and-migrations/ # Constraints, indexes via EXPLAIN, transactions, serverless pooling, safe migrations
  backend-latency/       # p95 budgets, same region, parallel calls, jobs, layered caching
  backend-reliability/   # Timeouts, safe retries, circuit breakers, outbox, DLQ, health checks, OTel, SLOs
  integrations-and-webhooks/ # Provider clients, verified webhooks, Standard Webhooks out, payments, email, files
  data-modeling-and-lifecycle/ # Roles, tenants + RLS, audit log, soft delete, retention, search, realtime
  frontend-data-safety/  # Latest response wins, no double submits, one data cache, safe retries, no effect loops
  main-thread-performance/ # INP 200 ms: short tasks, workers, virtualization, smooth animations, no leaks
  rendering-strategy/    # Static, cached or streamed per route; Next.js 16 Cache Components; no hydration errors
  design-directions/     # 3 directions from 3 design schools on one page; you pick; 25 style recipes (ConardLi, MIT)
  emil-design-eng/ animate/ review-animations/ improve-animations/ find-animation-opportunities/
  animation-vocabulary/ animation-performance/ apple-design/ prototype/ pick-ui-library/
  break-ui/ mobile-native/ animate-expo/ write-swift/   # Emil Kowalski's skills (MIT, see each NOTICE.md)
  cinematic-scroll-storytelling/ scroll-world-storytelling/ gsap-scrolltrigger-storytelling/
  video-to-superprompt/  # Meng To's scroll storytelling (MIT, see each NOTICE.md)
  growth-plan/           # Build for the real size (1k / 10k / 100k users), no over-engineering, signs to grow, plain words
  app-blueprints/        # Best setup per kind of app and size, what not to build yet, what breaks first
  scaling-foundations/   # Stateless servers, load balancing, sizing for the peak, known spikes, deploys without downtime
  foldable-and-dual-screen/ # iPhone Duo, Galaxy Z Fold/Flip, Pixel Fold, folding web: poses, fold-safe layout, real-device tests
  react-native-performance/ # New Architecture, FlashList v2, Reanimated, fast startup
  test-strategy/         # Risk-ranked test plan, test data, exploratory sessions, bug reports, mutation tests
  accessibility-testing/ # WCAG 2.2 AA: axe scan in Playwright + keyboard, screen reader, zoom checks
  performance-testing/   # Core Web Vitals budgets, Lighthouse, API p95, k6 load tests
  cross-platform-testing/ # Chromium/Firefox/WebKit + phones, screenshot diffs, locales, Maestro/Detox
  api-and-release-testing/ # API cases, Schemathesis, contracts, @smoke after deploy, live checks
  ai-feature-evals/      # Golden sets, pass marks and a CI gate for AI features
  appsec-baseline/       # OWASP Top 10:2025 + ASVS 5.0 + headers, logins (NIST 800-63B r4), uploads, SSRF, logging
  supply-chain-security/ # Safe packages, lockfiles, SBOM, and the OWASP CI/CD Top 10 for pipelines
  ai-app-security/       # OWASP LLM Top 10 (2025) + Agentic Top 10: prompt injection, tool limits, cost caps
  mobile-security/       # OWASP Mobile Top 10 (2024) + MASVS, PWA rules, store-release checklist
  cloud-and-privacy/     # Cloud access, containers, backups, SPF/DKIM/DMARC, GDPR/PDPA/PH DPA, PCI DSS
  final-security-scan/   # Every build ends with Anthropic's Claude Security plugin; serious findings fixed
  strix-pentest/         # Custodio attack-tests the app with Strix (Docker sandbox, proven exploits only)
  font-and-palette/      # Gemini researches and ranks 3+ font pairs and 3+ palettes; you pick → look.md (Python, template.html)
  search-visibility/     # SEO + AEO + GEO for every public site: plan, build, and a pre-launch check
  secret-safety/         # Keep API keys out of the browser and git; Custodio's leak scan
  demo-video/            # Narrated demo video: script + AI voice + Playwright recording → MP4 (Python)
  {react,typescript}-best-practices.md, react-performance.md
hooks/
  hooks.json            # PreToolUse registration
  privacy-block.cjs     # Blocks reading secrets during a run
scripts/
  validate.mjs          # Structural validator (run in CI)
.github/workflows/
  validate.yml          # CI: runs the validator on every push/PR
```

## License

MIT © Omhar Regidor

`skills/ui-craft/` includes material from [taste-skill](https://github.com/Leonxlnx/taste-skill) (MIT),
Vercel's [Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines) (MIT),
[awesome-design-md](https://github.com/VoltAgent/awesome-design-md) (MIT) and
[21st-dev/magic-mcp](https://github.com/21st-dev/magic-mcp) (ISC). Their notices are in
`skills/ui-craft/references/LICENSES.md`.

`skills/impeccable/` is [pbakaus/impeccable](https://github.com/pbakaus/impeccable) by Paul Bakaus,
under the Apache License 2.0 (`skills/impeccable/LICENSE.txt`, `skills/impeccable/NOTICE.md`).
