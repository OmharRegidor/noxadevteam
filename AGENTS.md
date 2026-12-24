# Noxa's Dev Team — Agent Registry

Cross-tool discovery file. On **Claude Code**, this plugin runs natively — the slash
commands (`/noxadevteam`, `/noxa-build`, …) and the `Skill` / `Agent` tools drive everything.
On other `AGENTS.md`-aware assistants (Codex, Cursor, and similar), this file makes the team's
personas, commands, and skills **discoverable as instructions** so you can adopt a persona or
follow a pipeline manually.

> Scope note: full pipeline orchestration (parallel subagent dispatch, the verify-and-fix
> loop, model-per-persona routing) depends on Claude Code's `Agent`/`Skill` tools. On other
> tools, use the personas and skills below as structured guidance rather than automated steps.

## The team (9 personas)

Each persona is defined in `commands/agents/<name>.md` — read that file for the full
behavioral spec. All personas carry a "Cognitive standard": reason and execute at
the depth of the latest Opus — the whole team runs on the latest Opus.

| Persona | Role | Definition | Reasoning model (Claude Code) |
|---------|------|------------|-------------------------------|
| **Bryl** | Senior PM / Team Lead — scope, risk, planning, synthesis | `commands/agents/bryl.md` | opus when planning/orchestrating |
| **Jazelei** | Senior Frontend Engineer — React/TS/Tailwind/a11y, UI quality | `commands/agents/jazelei.md` | opus |
| **Omhar** | Senior Backend Engineer — API, DB, system design, caching, infra | `commands/agents/omhar.md` | opus |
| **Custodio** | Senior Security Engineer — OWASP, auth, data protection | `commands/agents/custodio.md` | opus |
| **Franco** | Senior QA Engineer — testing, edge cases, debug & fix | `commands/agents/franco.md` | opus |
| **Manny** | Senior Product Manager — UX, completeness, business value | `commands/agents/manny.md` | opus |
| **Gab** | Senior DevOps Engineer — CI/CD, Docker, monitoring, infra | `commands/agents/gab.md` | opus |
| **Gemini** | Senior UI/UX Designer — visual polish, design system, UX discovery | `commands/agents/gemini.md` | opus |
| **Android** | Senior Mobile Engineer — React Native, PWA, mobile UX | `commands/agents/android.md` | opus (excluded for web-only) |

Operating philosophy: **SLC** (Simple / Lovable / Complete) over MVP, **UX-first** (define the
target user before building UI), and a **verify-and-fix loop** that fixes bugs instead of just
reporting them. See `SLC.md` and `README.md`.

## Personal assistant (1 persona)

| Persona | Role | Definition | Reasoning model (Claude Code) |
|---------|------|------------|-------------------------------|
| **Diwa** | Knowledge Keeper — logs/recalls your learnings in Obsidian (your second brain) | `commands/agents/diwa.md` | opus |

Diwa is **not** a code reviewer. He persists knowledge to your Obsidian vault via `/log` and
`/recall`, and later the pipeline uses him for Wave 0 recall + Completion Mandate logging. The vault
is found automatically (Obsidian's own config) or via `NOXA_OBSIDIAN_VAULT`.

## Commands

| Command | What it does | Edits files? |
|---------|--------------|--------------|
| `/noxadevteam` | Coordinated multi-persona review, synthesized by Bryl; saves its action plan so `/noxa-extend <review-slug>` can build it | Never edits code; writes only `.noxa/<review-slug>/inputs/review.md` |
| `/noxa-build` | Greenfield pipeline: Grill → UX Discovery → Pressure-test → Plan (+ plan page) → Mockup → Execute → Verify & Fix | Yes |
| `/noxa-extend` | Brownfield pipeline: Grill → map existing code → Pressure-test → Plan (strict reuse, + plan page) → Mockup → Execute → Verify & Fix + regression sweep. `/noxa-extend <review-slug>` builds a saved `/noxadevteam` action plan | Yes |
| `/plan` | Grill → plan page → mockup, each approved by you, then stops before any code. `/noxa-build <slug>` or `/noxa-extend <slug>` builds from it later | Writes only `.noxa/<slug>/` and two `.gitignore` lines |
| `/noxa-verify` | Verify-and-fix loop on existing code (no build phase) | Yes (fixes only) |
| `/bryl` `/jazelei` `/omhar` `/custodio` `/franco` `/manny` `/gab` `/gemini` `/android` | Run one specialist solo | Mostly read-only (jazelei/gemini build, franco debugs) |
| `/log` | Diwa logs a piece of knowledge to your Obsidian vault (auto-classified Dev/Life) | Writes to the vault, not the repo |
| `/record` | Franco records a website's motion on video and describes it back in words + numbers, so an effect you can't describe can be rebuilt | Writes only its own recordings (scratchpad or `.noxa/<slug>/artifacts/`) |
| `/demo-video` | Franco makes a narrated demo video of a website: a short script you approve, an AI voice explaining each step while the browser shows it, one MP4 with captions | Writes only its run folder (scratchpad or `.noxa/<slug>/artifacts/demo`) |
| `/tech-updates` | Bryl pulls the tech finds you approved on the Noxa team dashboard and drafts the skill edits (old line, new line, source) on a new `tech-updates/<date>` branch for you to review; never pushes or merges | Yes (`skills/**/SKILL.md` and `team.json`, on a new branch only) |
| `/recall` | Diwa recalls what you've logged about a topic | No (read-only) |

The read-only review commands (`/noxadevteam`, `/bryl`, `/omhar`, `/custodio`, `/gab`,
`/manny`, `/android`) never edit the working tree and never pre-approve `Edit`/`Write` in their
`allowed-tools` (the validator checks this). `allowed-tools` pre-approves; it does not block, so
any edit would still ask the user. `/noxadevteam` may save its review under `.noxa/` only.

## Skills (`skills/`)

| Skill | Purpose |
|-------|---------|
| `verify-and-fix-loop` | The core engine (**Wave 2 — Independent Review**): detect → triage → fix → re-verify until GREEN (max 3 rounds). Custodio can **VETO** (must be fixed the safe way; reaches the user only if that fails) or **KILL** (halt + re-plan) a ship-blocking security issue; verdicts `GREEN \| VETOED \| KILLED \| ESCALATE \| BLOCKED`. |
| `noxa-memory` | Durable cross-run project memory (`.noxa/memory/codebase-map.md` + `decisions.md`), plus the design memory `design-system.md`: exact component sizes, depth style, density and dated design choices, so new screens match old ones |
| `predict-pressure-test` | Pre-plan 4-lens panel that votes GO / CAUTION / STOP on an approach |
| `triage-tiers` | Score a request → tier T0–T3 (with risk override) that right-sizes the run |
| `contract-authoring` | Per-builder contracts with disjoint exclusive file ownership, DONE-WHEN, DO-NOT, REPORT |
| `enforce-ownership` | After Wave 1, revert any file a builder changed outside its contract's Owns lane (hard ownership) |
| `nine-gate-quality` | Wave 1 deterministic gate (fmt·lint·tsc·unit·intg·build·e2e); present gates hard-block, absent tooling skips; FAIL → fix → re-run (cap 3); gates 8–9 → Wave 2. PASS/BLOCKED |
| `completion-mandate` | Blocking finish on GREEN: /simplify · /code-review · reuse-audit · dead-code · re-gate · Diwa learning. COMPLETE/BLOCKED |
| `write-prd` | Manny's spec-driven PRD (stories + acceptance criteria, scope, diagrams, prior art) — Wave 0, T3 |
| `diagram` | Author focused Mermaid diagrams (flow / sequence / ERD) — used in the PRD and inline plans |
| `code-reuse-auditor` | Search for existing reusable artifacts before writing new code |
| `dead-code-detector` | Find/remove unused exports, imports, params, dead blocks after a write |
| `file-size-guard` | Enforce file-size limits (500 warn / 1000 block) |
| `playwright-e2e` | Author + run Playwright E2E specs across all states |
| `react-best-practices` | Hooks correctness, state patterns, RSC guidance |
| `react-performance` | Re-render causes + memoization decision tree |
| `typescript-best-practices` | Strict TS rules (no `any`, discriminated unions, branded IDs) |
| `system-design-patterns` | 20 architecture patterns + 15 reference-project map |
| `knowledge-vault` | Diwa's Obsidian second-brain — `log` (classify Dev/Life + write/append) and `recall` (search + answer) |
| `ui-ux-psychology` | Conversion floor: smart defaults, goal gradient, loss aversion, anchoring, plus the Truth Gate |
| `huashu-design` | Show-don't-describe design artifacts (prototypes, variants, decks, motion) + the 5-dimension grade |
| `plain-language-brief` | Bryl's plain-English rule for every report a human reads; freezes everything agents read |
| `video-capture` | Records motion on video, cuts it into frames an AI can read, and reports the timing the page's CSS declares. Franco's motion lane in the verify loop |
| `grill-me` | Bryl asks the user rounds of plain questions, each with a recommended answer, until nothing is unclear; facts are looked up, never asked; ends with a confirmed "Here's what I understood" saved as `brief.md`. The first step of every new feature or system |
| `plan-page` | Bryl turns `plan.md` into a plain-words web page with flow diagrams for the user to approve (`template.html`); opened in the browser and, when available, a private claude.ai link |
| `secret-safety` | Keeps API keys out of the browser and git: backend proxy, server-only env vars, `HttpOnly` cookies, a build-output key scan. Custodio checks it (leak = P0 + rotate the key); Omhar and Jazelei build to it. From the user's API security guidelines |
| `demo-video` | Script + AI voice + browser recording = one narrated MP4 with captions. Free computer voice by default; OpenAI or ElevenLabs when a key is set. Installs itself on first run. Franco |
| `search-visibility` | Every public website gets strong SEO, AEO and GEO, from research checked on 9 Oct 2026: server-rendered pages, clean titles, canonical, sitemap and status codes; answer-first content; AI search bots allowed (training bots per client); structured data that matches the page. Bryl plans it, Jazelei and Omhar build it, Franco checks it before launch |
| `test-first` | TDD on every build with logic, front and back: right after the build lock starts and before any app code, Franco writes the plan's `## Tests first` lines as failing tests; Omhar and Jazelei make them pass one at a time, then tidy with the tests green; they never edit a test (a wrong test is a `TEST DISPUTE` Franco settles). Looks, layout and motion stay with screenshots and video |
| `make-it-impossible` | When the same mistake shows up twice, the team changes the project so it cannot happen again: code structure first, then types, then a lint whose error names the fix, then a test, written rules last; each check proven to fail on the real past mistake. Runs in the Completion Mandate. Adapted from Lauren Tan's pstack (MIT) |
| `no-useless-comments` | HARD RULE for every agent: a comment in a code or Markdown file is allowed only when it contains an external URL. The rest goes into names, types, tests or the commit message; lines a tool reads (`eslint-disable`, licence headers) stay. `scripts/scan.py` lists every comment that breaks the rule. First adapted from Lauren Tan's pstack (MIT) |
| `unit-tests` | Franco writes unit tests with the project's runner (Vitest or Jest): the new logic after each build, a test for every bug he fixes, and on request. Fast, isolated, edge cases included; a new runner needs your approval |
| `goal-and-loop` | The **goal lock** (`hooks/goal-lock.cjs`, a Stop hook like `/goal`): every build, extend and verify run, and solo Jazelei, Franco and Gemini, keep working until every goal in `.noxa/<slug>/goal-lock.json` is done, then show you the result. Also when to use Claude Code's `/goal` (keep working until a checkable finish line is true; only the user can start it, so Bryl writes the line to paste, e.g. after an `ESCALATE`) `/loop` (Gab watches a deploy, CI run, migration or DNS on a timer, after the user agrees), and `/ship` and `/steward` (user-only: a GREEN run ends with the `/ship` line to type; Gab offers `/steward` to watch an open pull request) |
| `hands-off-build` | Every question is asked before the build (grill + readiness sweep, Bryl's pre-mortem, plan page with goals, mockup). After the mockup is approved, nobody asks the user anything until the final report; open questions become calls logged in `calls-made.md` |
| `goal-check` | Bryl turns "done means" into `goals.md`; Franco acts out each goal in the browser on video, judges it from the frames, and a missed goal is a P1 the verify loop fixes. GREEN needs every goal done |
| `font-and-palette` | Gemini (Mode F) researches the category's real fonts and colours, searches Google Fonts and Fontshare (`scripts/fonts.py`), checks palettes for contrast and colour blindness (`scripts/palette_check.py`), and ranks at least 3 font pairs and 3 palettes on one rubric. The user picks on a page that shows the real fonts; the pick (`look.md`) binds the mockup and the build |
| `codebase-graph` | Graphify: a local, code-only knowledge graph built at the start of a run and refreshed after fixes. Bryl, Omhar, Franco, Custodio, Jazelei and the reuse auditor query it (structure, callers, paths, impact) and confirm answers in the code. Optional; normal search when it is not installed |
| `avoid-ai-tells` | HARD RULE for every agent: no AI-default design (purple gradients, gradient text, Inter and second-wave AI fonts, pill-badge hero, three icon cards, blur cards, sparkle icons), writing (delve, seamless, elevate, "it's not X, it's Y", em dashes) or code habits (restating comments, swallowed errors, `any`) unless the brief asks; `scripts/scan.py` finds them |
| `audience-design` | Gemini: text size, target size, density, words, navigation and safety per audience (kids by age, teens, adults, professionals, older adults) |
| `color-system` | Gemini and Jazelei: visual-weight budget, OKLCH scales, semantic tokens, states, dark mode, contrast (WCAG 2.2, APCA second check), colour meaning |
| `responsive-layout-and-sizing` | Gemini and Jazelei: targets (WCAG 24/44 px, Apple 44 pt, Android 48 dp), button scale, spacing and fluid type, mobile-first breakpoints, container queries, patterns per size |
| `design-system-and-handoff` | Gemini to Jazelei and Android: W3C design tokens, every component state, handoff spec, minimalism, trend check, Liquid Glass and Material 3 Expressive, motion, heuristic review; app-screen rules (one main thing, one depth style, importance levels, one story), four quick tests, and "problem or taste" for reviews (adapted from interface-design, MIT) |
| `information-architecture` | Gemini with Bryl: site/app map in the user's words, main tasks within 3 taps, navigation per platform, search, URLs, onboarding, empty states |
| `ux-writing` | Gemini and Jazelei: verb-first buttons, errors that say how to fix, confirmations, word list, translatable text |
| `dashboards-and-data-display` | Gemini and Jazelei: decisions first, KPIs with context, the right chart (maps, flows, trees and networks included), SVG, Canvas or WebGL by data size, one scale per chart, keyboard, accessible colours, tables on phones, states |
| `ai-interface-design` | Gemini and Jazelei: AI screens with streaming, stop, sources, edit and retry, confirmed actions, limits, feedback, privacy |
| `tech-trial` | Every agent: look up the exact version in Context7 or the official docs before using a library; trial anything new outside the project; monthly reviewed skill refresh |
| `backend-structure` | Omhar: folders by feature, thin routes, services and repositories, an import-direction lint rule, typed boundaries, one error hierarchy, validated config, README, decision records, runbook |
| `api-design-standard` | Omhar: status codes, RFC 9457 problem details, one schema for validation, types and OpenAPI, cursor pagination, caching headers and ETags, versioning, Deprecation and Sunset |
| `database-and-migrations` | Omhar: constraints, indexes proven with EXPLAIN ANALYZE, no N+1, transactions, Supavisor transaction mode for serverless, safe migration playbook |
| `backend-latency` | Omhar: p95 budgets, function and database in one region, parallel calls, background jobs, layered caching, cold starts |
| `backend-reliability` | Omhar and Gab: timeouts, safe retries, circuit breakers, outbox and idempotent consumers, dead letters, health checks, JSON logs, OpenTelemetry, SLOs |
| `integrations-and-webhooks` | Omhar: provider clients, verified inbound webhooks, Standard Webhooks outbound, payments by webhook, reconciliation, email/SMS, signed uploads |
| `data-modeling-and-lifecycle` | Omhar and Bryl: roles and permissions, multi-tenant isolation with RLS, audit log, soft delete and retention, backfills, search, realtime |
| `frontend-data-safety` | Jazelei and Android: one server-data cache, latest response wins, no double submits, debounced search, bounded retries, safe polling, optimistic updates that roll back, no effect loops, offline queue; Franco tests it |
| `main-thread-performance` | Jazelei: INP 200 ms with short tasks (`scheduler.yield` + fallback), workers, virtualization, transform/opacity animations, no leaks, deferred third-party scripts, real-user web-vitals |
| `rendering-strategy` | Bryl picks and Jazelei builds the rendering per route: static, cached (Next.js 16 `use cache`), shell + streamed, or per request; server components first; no hydration mismatches or waterfalls |
| `design-directions` | Gemini: when the user has no reference, one page with 3 directions from 3 different design schools (with the user's real headline, fonts, colours, motion); the user picks; 25 style recipes. From ConardLi/garden-skills (MIT) |
| `emil-design-eng`, `animate`, `review-animations`, `improve-animations`, `find-animation-opportunities`, `animation-vocabulary`, `animation-performance`, `apple-design`, `prototype`, `pick-ui-library`, `break-ui`, `mobile-native`, `animate-expo`, `write-swift` | Emil Kowalski's design-engineering skills (MIT, vendored with NOTICE.md): motion built and reviewed to a strict bar, exact names for effects, Apple's motion principles, live variant switcher, library picks, worst-case data tests, phone-web fixes, Expo motion, modern Swift. Gemini, Jazelei, Android, Franco |
| `cinematic-scroll-storytelling`, `scroll-world-storytelling`, `gsap-scrolltrigger-storytelling`, `video-to-superprompt` | Meng To's scroll storytelling (MIT, vendored without demos): pages that tell a story section by section with GSAP and Lenis, and reference videos turned into section-by-section build prompts. Gemini and Jazelei when the brief asks for cinematic motion |
| `growth-plan` | Bryl, Omhar and Gab: one growth stage per project (Starter up to 1k users, Growing up to 10k, Busy up to 100k, Large above), what it uses and must not use yet, cheap open doors, measured signs to move up, monthly cost; explained in plain words on the plan page |
| `app-blueprints` | Bryl, Omhar and Gab: the best setup for each kind of app (public site, booking or internal tool, SaaS, shop, marketplace, mobile, photo or video, chat or live, AI) at each growth stage: what to run, what not to build yet, the rules it may never break, what breaks first; plus a which-one-to-pick table and failures by name. Based on Designed to Scale by @DilumSanjaya, in our own words |
| `scaling-foundations` | Bryl, Omhar and Gab: the system design basics: stateless servers, latency and throughput, sizing for the peak, scaling up or out, load balancing and health checks, no single point of failure, known spikes, rolling, blue-green and gradual deploys |
| `foldable-and-dual-screen` | Gemini, Android, Jazelei and Franco: iPhone Duo, Android Fold and Flip phones, folding web screens. One adaptive layout, nothing in the fold, same functions in every pose, state kept on fold, native components first, real-device test |
| `react-native-performance` | Android: New Architecture, Hermes, FlashList v2, Reanimated, free JS thread, startup and memory on a real device |
| `test-strategy` | Franco, every build with a plan: risk-ranked test plan with entry and exit criteria, test data and fakes, integration tests, exploratory sessions, bug report format, mutation and property-based tests on high-risk logic, flaky-test rule |
| `accessibility-testing` | WCAG 2.2 AA: axe scan in Playwright on every page and state plus manual keyboard, screen reader, zoom, target size and motion checks. Franco tests; Gemini and Jazelei build to it |
| `performance-testing` | Core Web Vitals budgets (LCP 2.5 s, INP 200 ms, CLS 0.1), Lighthouse, API p95, k6 load tests with thresholds. Franco measures; Gab load-tests staging |
| `cross-platform-testing` | Chromium, Firefox, WebKit and phone presets, screenshot comparisons, offline, locales, time zones; mobile E2E with Maestro or Detox. Franco and Android |
| `api-and-release-testing` | Per-endpoint API cases, Schemathesis, contract tests, webhook tests, the `@smoke` spec after every deploy, live uptime and journey checks. Franco and Gab |
| `ai-feature-evals` | Golden sets, deterministic checks before AI judges, a CI gate on prompt or model changes, cost tracking. Franco |
| `appsec-baseline` | Every build: OWASP Top 10:2025, ASVS 5.0 (L1 every app, L2 with logins/payments/personal data), threat check in the plan, browser protection, logins to NIST SP 800-63B rev 4, uploads, SSRF, errors, security logging. Omhar and Jazelei build to it; Custodio checks it |
| `supply-chain-security` | Safe package choice, lockfiles, scanning, SBOM, update bots, and the OWASP Top 10 CI/CD Security Risks. Gab builds the pipeline side; Custodio checks |
| `ai-app-security` | Any AI model feature: OWASP LLM Top 10 (2025) and Agentic Top 10 (Dec 2025). Omhar builds; Custodio checks |
| `mobile-security` | OWASP Mobile Top 10 (2024), MASVS groups, PWA rules, store-release checklist. Android builds and reviews; Custodio checks the API side |
| `cloud-and-privacy` | Cloud access, containers and the OWASP Kubernetes Top 10 (2025), backups, monitoring, email domain records, privacy laws, PCI DSS 4.0.1. Gab builds; Custodio checks before launch |
| `final-security-scan` | Every build ends with Anthropic's Claude Security plugin (`/claude-security`): a verified, scoped "Scan codebase" in the main session after the final report (or inside the build when the user's request accepted its time and token cost). CRITICAL and HIGH findings are fixed and confirmed by Custodio |
| `strix-pentest` | Custodio runs Strix, an AI pentester that proves vulnerabilities with working exploits in a Docker sandbox: quick scan in the verify loop (T2+), standard before launch. Only the user's own app or an approved address; optional |
| `ui-craft` | The UI craft standard from four sources: taste-skill (anti-slop rules for marketing pages), Vercel's Web Interface Guidelines (every screen), awesome-design-md (74 brand DESIGN.md files), and the 21st MCP (component catalog, optional). Sets which rule wins on a clash. Jazelei and Gemini |
| `impeccable` | Paul Bakaus's design skill (Apache 2.0, vendored with NOTICE.md): the craft floor (checks and a Refuse list of AI-default patterns), a mode per surface (Persuade, Operate, Read, Experience), critique and audit playbooks, and `scripts/impeccable detect`, a scanner for AI tells in CSS and rendered pages. Gemini designs and reviews to it; Jazelei builds to it and fixes every detector hit. Never runs its interview or hooks inside a pipeline |
| `section-playbook` | No house style: goal first (who, the one job, the feeling), then the best practice for each section the product needs (navigation, first screen, proof, pricing, forms, onboarding, dashboards, lists, states, settings, AI screens, phone nav, motion, speed), each pointing to its skill; finish checks F1 to F10 on every build with screens. Gemini plans, Jazelei builds, Franco checks |
| `quiet-premium` | One style recipe, used only when the goal calls for a calm premium portfolio or small product site: restraint, one signature detail that means something, show-don't-tell clips, colour as the link signal, the CV as a table, object hero, motion tokens; extra checks Q1 to Q3 |

## Memory & privacy (cross-run conventions)

- **Memory:** durable project knowledge lives in `.noxa/memory/` (tracked in git). Pipelines
  read it at the start and refresh it after a GREEN run. See `skills/noxa-memory.md`.
- **Privacy:** on Claude Code a PreToolUse hook (`hooks/privacy-block.cjs`) blocks reads of
  `.env` / keys / credentials during a run (override: `NOXA_ALLOW_SECRETS=1`). On other tools,
  honor the same rule manually: do not pull secrets into context while reviewing or fixing.

## Install (Claude Code)

```
/plugin marketplace add OmharRegidor/noxadevteam
/plugin install noxadevteam@omhar
```
