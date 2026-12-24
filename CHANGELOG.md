# Changelog

All notable changes to the Noxa Dev Team plugin are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/); versioning is [SemVer](https://semver.org/).

## [1.47.0] - 2026-12-24

### Added
- **`scaling-foundations` skill:** the system design basics the team did not have in one place:
  stateless servers, latency and throughput, sizing for the peak, scaling up or out, load balancing
  and health checks, single points of failure, known traffic spikes, and deploys without downtime.
  Bryl adds the peak and known spikes to the plan, Omhar builds to it, Gab runs deploys by it.
- **`app-blueprints` skill:** one recommended setup for each kind of app at each size: what to run now,
  what not to build yet and why, the rules it may never break, and what breaks first. Small apps get
  a small design. Includes a table for common choices and a list of failures by name. Based on
  [Designed to Scale](https://designed-to-scale.vercel.app) by @DilumSanjaya, in our own words.
- Backend skills gained the missing pieces: hold, pay, confirm; lock order; when an index is skipped;
  reading after a write; caching "not found"; retry budget; limits per provider; dropping extras under
  overload; resumable uploads; and chat messages saved before delivery.

### Changed
- Audit logs are also protected from Supabase's `service_role`, which skips RLS.
- Payments and stock movements are corrected with a new row, never edited.
- A retry with an idempotency key must send the same payload.
- Rate limits count and record in one atomic step.

## [1.46.0] - 2026-12-24

### Changed
- **Shorter agent files.** The old text was written for smaller models: each agent described the same
  job up to five times (traits, mindset, focus, actions, boundaries, deliverables) and repeated the
  same long rule paragraphs. Each agent now has one short set of shared rules, one "What you check"
  list, and its skills grouped by when they are needed. Every agent keeps its skills.
- **Shorter pipeline commands.** `/noxa-build`, `/noxa-extend`, `/noxa-verify` and `/noxadevteam` no
  longer retell what a skill already says. Steps, approvals, verdicts and reports are the same.

### Fixed
- Instructions that disagreed: Gemini and Jazelei were told to prefer gradients and layered shadows
  that `avoid-ai-tells` bans, accessibility was WCAG 2.1 in some lines and 2.2 in others, the build
  steps listed checks the 9-Gate already runs, and approving a mockup pointed past the tests-first step.

## [1.45.0] - 2026-12-23

### Changed
- **Comments only with an external URL.** `no-useless-comments` is now a hard rule for every agent:
  a comment in a code or Markdown file stays only when it contains an external URL. "Why" comments
  move into names, types, tests, commit messages or `decisions.md`. Lines a tool reads
  (`eslint-disable`, `#!`, licence headers) are not comments.
- **Markdown and instruction files:** no hidden comments, side notes or history; each rule once, in
  one line.
- Skills that told agents to add a comment (`ad-proposal-builder`, `analytics-tracking`,
  `multi-language`) now say to list it in the report.
- The plugin's own hooks, scripts and tests follow the rule.

### Added
- **`no-useless-comments/scripts/scan.py`** lists every comment that breaks the rule, with tests.

## [1.44.0] - 2026-12-23

Ideas adapted from Damola Akinleye's [interface-design](https://github.com/Dammyjay93/interface-design)
(MIT, credited in `design-system-and-handoff/NOTICE.md`) and, for charts, inspired by
[NTCoding's data-visualization skill](https://github.com/NTCoding/claude-skillz) (own words, no text used).

### Added
- **Design memory:** `.noxa/memory/design-system.md` keeps each product's exact component sizes,
  corner radius, depth style, density and dated design choices. `noxa-memory` writes it from the built
  code, Gemini and Jazelei read it before every screen, and the verify loop reports a silent
  difference as a P1.
- **App-screen rules** (`design-system-and-handoff` section 10): one main thing per screen, one depth
  style per project, quiet surfaces, four importance levels, nested corners, density in px with a
  reason, one story per screen.
- **Four quick tests** before the user sees a mockup (section 11): blur, swap, signature, memory.
- **Charts** (`dashboards-and-data-display`): maps, Sankey, tree, treemap and network charts with a
  proven library for each; SVG, Canvas or WebGL by amount of data; titles that say the point; overview
  before detail; arrow keys through points; no two unrelated scales on one chart.

### Changed
- **Problem or taste** (section 12): a design finding must say who is hurt and how, or it is dropped.

## [1.43.0] - 2026-12-22

Ideas adapted from Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack)
(MIT), credited in each new skill's `NOTICE.md`.

### Added
- **`make-it-impossible` skill.** When the same mistake shows up twice (in a run's findings, the
  user's corrections, reverts or review comments), the team stops adding instructions and changes
  the project so the mistake fails a check: code structure first, then types, then a lint whose
  error names the fix, then a test, written rules last. Franco proves each check fails on the real
  past mistake. Runs in the Completion Mandate (step 5b) and on request.
- **`no-useless-comments` skill.** A fresh-eyes pass deletes comments that repeat the code or
  narrate the change, clarifies the code a comment excuses, fixes the workaround a comment hides,
  and keeps comments that say why. Runs in the Completion Mandate (step 4b) on the run's files.

### Changed
- **Smallest change:** Omhar and Jazelei delete dead code before adding, add no layer or option
  the job does not need, and fix the first place it went wrong. Franco flags a diff much bigger
  than the job as a P2.
- **`test-first`:** "no test is better than a bad test". Each test must fail when the behaviour
  breaks and keep passing when only the internals change; a behaviour that cannot get a good unit
  test gets the closest real check instead, logged as a call.
- **`grill-me`:** Bryl says the user's goal and the problem back in his own words before the
  first question, and "Here's what I understood" opens with a "Problem" line.
- Solo Jazelei, Franco and Gemini start with one line: the user's goal and the smallest change
  that meets it.
- **Model text:** the plugin says "the latest Opus" instead of a version number, so it cannot go
  out of date. Agents already ran on the newest Opus through the `opus` alias; that is unchanged.
  The validator now fails on any numbered Opus in commands, personas and skills.

## [1.42.0] - 2026-12-17

### Added
- **`test-first` skill: test-driven development (TDD) before any code.** Every `/noxa-build`
  (STEP 2.9) and `/noxa-extend` (STEP 4.9) with logic now starts the build lock with Franco
  writing the plan's `## Tests first` lines as failing tests, each checked to fail for the right
  reason. Omhar and Jazelei then make them pass one at a time with the smallest code, run the whole
  suite each time, and tidy the code with the tests green (red, green, refactor). Builders never
  edit, skip or delete a test; a test they think is wrong is a `TEST DISPUTE` that Franco settles
  after the build. Covers frontend and backend logic; looks, layout and motion stay with
  screenshots and video. Skipped on T0, with no logic, or with no approved test runner.

### Changed
- Bryl's plan has a `## Tests first` section (runner plus one line per behaviour), shown on the
  plan page and approved with the plan, so nothing is asked during the build.
- `contract-authoring`: Franco owns the test files; each builder's DONE-WHEN starts with its
  tests passing.
- STEP 3.2 / 5.2 (`unit-tests`): confirms every test-first test is green, settles disputes, then
  adds tests for logic no test covered. The final report shows the Tests first count.
- Franco, Jazelei and Omhar carry a "Tests first" rule; solo Jazelei writes a failing test before
  changing logic.

## [1.41.0] - 2026-11-26

### Added
- **`section-playbook` skill: no house style, best practice per section.** On every product with
  screens the team writes the goal first (who, the one job, the feeling in your words), then
  applies the best practice for each section the product needs: navigation, first screen, proof,
  features, pricing, forms and checkout, onboarding, dashboards, lists and search, detail pages,
  empty/loading/error states, settings, AI screens, footer, phone navigation, colour, motion and
  speed, each pointing to the skill that holds it. Ten finish checks run on every build with
  screens (readable text, 44px labelled phone targets, no overlaps, total reduced motion, designed
  focus, right-sized media, no empty first screen, every state, own look, the goal reachable on a
  phone). Gemini plans the sections, Jazelei builds them, Franco checks them.
- **`quiet-premium` skill: one style recipe, used only when it fits.** The calm premium recipe
  studied from a top engineer-designer's portfolio and six product sites (restraint, one signature
  detail that means something, show-don't-tell clips, colour as the link signal, the CV as a
  table, object hero, motion tokens) with three extra checks (300 KB script budget, case studies
  with proof, one calm signature).

## [1.40.0] - 2026-11-25

### Added
- **`/ship` and `/steward` in the team.** Claude Code's new built-in commands that commit, push,
  open a pull request, review it, fix the real problems and watch it until you merge (`/steward`
  only watches). Only you can start them, so the team hands you the line: every GREEN run of
  `/noxa-build`, `/noxa-extend` and `/noxa-verify` ends with `/ship high` (T2, T3) or
  `/ship medium` (T0, T1), and Gab offers `/steward` instead of a `/loop` to watch an open pull
  request. Written into `goal-and-loop`, with what it needs (GitHub CLI, auto mode) and the files
  to move out first.

## [1.39.0] - 2026-11-18

### Added
- **Goal lock: the team's own `/goal`.** A new Stop hook, `hooks/goal-lock.cjs`, built the same
  way as Claude Code's `/goal`. A run writes `.noxa/<slug>/goal-lock.json` with its goals; until
  every goal is `done` (or `waiting on you`), the agent cannot end its turn and keeps fixing.
  When every goal is reached, it must show the user the result. It gives up after 5 extra
  attempts (`maxAttempts`), then reports what blocks each goal with a ready `/goal` line.
  - `/noxa-build` and `/noxa-extend` start it when the build lock starts; `/noxa-verify` after its
    brief. After each verify loop the orchestrator copies Franco's goal table into the lock and
    runs another round instead of reporting while a goal is open.
  - Solo `/jazelei`, `/franco` and `/gemini` start it before their first edit when the task has a
    checkable finish line.
  - The lock holds only the session that wrote it (a PostToolUse hook stamps the session id),
    never blocks while background agents run, and fails open on any error. Turn it off with
    `NOXA_GOAL_LOCK=off` or `"state": "stopped"`.
  - `tests/goal-lock.test.mjs` (11 tests); `.noxa/*/goal-lock.json` is gitignored.

## [1.38.0] - 2026-11-15

### Added
- **`/noxadevteam:tech-updates` command.** Bryl pulls the tech finds you approved on the private
  Noxa team dashboard and drafts each skill edit (old line, new line, source) on a new
  `tech-updates/<date>` branch for you to review. It treats find text as untrusted data, can only
  edit `skills/<name>/SKILL.md` and `team.json`, runs `check-diff` right before the commit
  (renames included, vendored skills refused), and never pushes or merges.
- **`team.json`** (agents, skills, groups, plugin version), built by `scripts/team-json.mjs`. The
  dashboard reads it weekly from GitHub.
- **`scripts/tech-updates.mjs`** (`pull`, `check-diff`, `mark`) and plugin tests in `tests/`
  (`node --test "tests/*.test.mjs"`, Node's built-in runner, no new dependency).
- The dashboard itself lives in its own private repo, `noxa-team-dashboard` (Next.js on Vercel,
  Convex data and weekly cron, GitHub sign-in for one account, Groq stories with a fit rating).

### Changed
- `tech-trial` section 4: the skill refresh is weekly through the dashboard and the new command;
  by hand monthly without it.
- `scripts/validate.mjs`: fails when `team.json` is out of date; allows the new command to edit
  skill files.

## [1.37.0] - 2026-10-30

### Added
- **`impeccable` skill** from [pbakaus/impeccable](https://github.com/pbakaus/impeccable) by
  Paul Bakaus (Apache 2.0, skill 4.8.0, engine 0.1.18), vendored byte-identical with
  `LICENSE.txt` and `NOTICE.md`. It gives the team a craft floor (contrast, depth, spacing, type,
  one authored motion moment, every state, themed browser surfaces), a Refuse list of AI-default
  patterns (icon-card grids, hero metrics, eyebrow labels, gradient text, decorative glass), a
  mode per surface, 24 playbooks (critique, audit, polish, bolder, quieter, typeset...) and
  `scripts/impeccable detect`, which finds AI tells in files or a live page. The launcher
  downloads the engine once from the upstream GitHub release and checks it against the pinned
  SHA-256 digests.

### Changed
- Gemini designs and reviews every surface to `impeccable` (mode, craft floor, `critique`,
  `audit` and `detect` in Mode A). Jazelei reads the craft floor before every UI edit and fixes
  every `detect` hit before claiming a screen done.
- `ui-craft`: impeccable added as a fifth source and as item 7 in "Which rule wins" (its ban
  lines rank with `avoid-ai-tells`), plus six clash rows: no `init` interview, PRODUCT.md or
  DESIGN.md writes, or hooks inside a pipeline; no eyebrow labels; extra motion properties only
  when measured smooth; `huashu-design` keeps the mockup; `font-and-palette` keeps the fonts.
- `avoid-ai-tells`: the scan step also runs the impeccable detector on UI files.

## [1.36.0] - 2026-10-27

### Added
- **Design interview in the grill.** For anything with screens, Bryl asks for 1 to 3 sites the
  user likes (and what exactly they like), one they dislike, 3 feeling words, three plain dials
  (boldness, motion, density), the scroll story section by section, motion effects by name,
  Must have and Never. Saved as `.noxa/<slug>/inputs/design-brief.md`, which binds the fonts and
  colours research, the mockup and the build.
- **`design-directions` skill.** When the user has no reference, Gemini builds one page with 3
  directions from 3 different design schools, using the user's real headline, fonts, colours
  and a motion sample; the user picks one or mixes two. 25 style recipes (Linear, Aesop, MUJI,
  Stripe Press, Pentagram...). Recipes and the school guide vendored from
  [ConardLi/garden-skills](https://github.com/ConardLi/garden-skills) (MIT).
- **Emil Kowalski's 14 skills** from [emilkowalski/skills](https://github.com/emilkowalski/skills)
  (MIT): `emil-design-eng`, `animate`, `review-animations`, `improve-animations`,
  `find-animation-opportunities`, `animation-vocabulary`, `animation-performance`,
  `apple-design`, `prototype`, `pick-ui-library`, `break-ui`, `mobile-native`, `animate-expo`,
  `write-swift`. `ask-sonner` left out. `disable-model-invocation` removed from three of them so
  agents can call them (noted in each NOTICE.md).
- **Meng To's 4 skills** from [MengTo/Skills](https://github.com/MengTo/Skills) (MIT):
  `cinematic-scroll-storytelling`, `scroll-world-storytelling`,
  `gsap-scrolltrigger-storytelling`, `video-to-superprompt`. Demo media (about 15 MB) left
  out; links point to the pinned upstream commit.

### Changed
- `/noxa-build` and `/noxa-extend` STEP 0.1 run the design interview and, when needed, the
  directions page before the "Here's what I understood" check.
- Gemini designs to `design-brief.md` (Mode D, F and E); the mockup shows every Must have and
  named motion effect. Jazelei builds motion with `animate` and checks it with
  `review-animations`; `mobile-native`, `pick-ui-library` and `break-ui` added to her build.
  Android uses `animate-expo` and `write-swift`. Franco runs `break-ui` and `review-animations`.
- `goal-check`: a design-match goal `D1 Looks and moves as agreed`; a miss is P1.
- `ui-craft`: three new "which rule wins" rows for the new skills against `avoid-ai-tells`.

## [1.35.0] - 2026-10-26

### Added
- **`growth-plan` skill.** Every project with a server or saved data gets one growth stage from
  the users expected in 12 months and the busiest moment: 1 Starter (up to 1,000 users),
  2 Growing (up to 10,000), 3 Busy (up to 100,000), 4 Large (above, its own plan).
  - Each stage lists what it uses and what it must not use yet (no cache server, queue,
    microservices or Kubernetes for a small app). Something above the stage without a written
    reason is a P2 "over-built for the stage".
  - A maintainability floor at every stage (README, migrations, CI, tested backups, error alerts)
    and cheap "open doors" so growing later is a settings change, not a rewrite.
  - Measured signs to move up (users above 70% of the stage, database busy above 70%, p95 over
    target), and the cheapest fix first.
  - Monthly cost ranges checked on live pricing pages, never from memory.

### Changed
- The grill's Size question asks users at launch and in 12 months, and the busiest moment.
- Bryl's plan has a "Growth stage" section; the plan page has a "How it grows" box in plain
  words (page limit 520 words).
- Omhar builds and reviews to the stage; Gab picks hosting and monitoring for it and alerts on
  the signs to move up; the pressure test checks over- and under-building.
- `system-design-patterns` reads the stage first; `noxa-memory` records it.

## [1.34.0] - 2026-10-24

### Added
- **`foldable-and-dual-screen` skill.** The seven lessons from Apple's iPhone Duo workshop
  (shared by a Filipino dev team), applied to every foldable: iPhone Duo, book-style Android
  foldables (Galaxy Z Fold, Pixel Fold), flip phones with a cover screen (Galaxy Z Flip, Motorola
  Razr) and the web on folding screens. Built from Apple's HIG page "Designing for iPhone Duo"
  (9 September 2026), Apple's developer docs (`ArrangementView`, `ReservedRegion`, side toolbars),
  and Android's foldable and window size class docs (checked 24 October 2026):
  - One adaptive layout sized by the window, never by device name; nothing in the fold; small
    changes when folding; the same functions in every pose; state kept on fold and unfold.
  - Native system components first; iPhone Duo side-toolbar order (Back or Close, then Done).
  - A pose matrix Franco tests on emulators and on a real foldable before release.

### Changed
- Gemini draws the outer, inner and part-way poses for every main screen; Android builds to the
  skill (mandatory); Jazelei uses it for web layouts; Franco runs the pose matrix; Bryl's plan
  lists foldables under supported devices.
- `responsive-layout-and-sizing` and `cross-platform-testing` point to the new skill.

## [1.33.0] - 2026-10-24

### Added
- **`avoid-ai-tells` skill, a hard rule for every agent.** Built from practitioner catalogs and
  Wikipedia's "Signs of AI writing" (checked 24 October 2026). Bans as defaults the patterns that
  make work look AI-made:
  - **Design:** purple/indigo gradients, gradient headline text, untouched shadcn/Tailwind
    defaults, the "tasteful" fallbacks (cream and terracotta, black and acid green), Inter and the
    second-wave AI fonts (Geist, Space Grotesk, Instrument Serif, Fraunces), the centered
    pill-badge hero, three icon cards, the stock section order, rounded-2xl + shadow + blur on
    everything, stock effects, the same fade-up everywhere, sparkle icons, placeholder avatars.
  - **Writing:** the AI word list (delve, seamless, elevate, unlock...), "it's not X, it's Y",
    reflexive threes, empty openers and closers, em dashes, bold-label bullets, emoji bullets.
  - **Code:** comments that restate code, swallowed errors, defensive checks the types already
    guarantee, single-use abstractions, `any`, placeholder data and TODOs.
  An item ships only when the brief or the user asks for it, with the reason in the report.
- **`skills/avoid-ai-tells/scripts/scan.py`**: finds 20 of these patterns in changed files
  (design, copy and code), with `ai-tell-ok: <rule> <reason>` to accept one on purpose. Tested:
  19 hits on a typical AI-style page, 0 on a clean component.

### Changed
- Every agent persona carries the hard rule; Franco runs the scan in the verify loop's QA lanes.
- `ui-craft`: `avoid-ai-tells` now ranks above everything except accessibility and the Truth Gate,
  and decides the clash with taste-skill's suggested fonts (Geist, Satoshi...).
- `font-and-palette`: AI-default fonts and palettes score at most 3 on "Stands out" and rank #1
  only with a written reason; the template's example no longer uses Satoshi + Inter.
- Fixed a missing comma in the verify loop's QA lanes text.

## [1.32.0] - 2026-10-24

### Added
Nine skills so Gemini designs like a senior UI/UX designer and works in step with Jazelei and
Android, plus a rule that keeps every agent on current technology (checked 24 October 2026):
- **`audience-design`**: settings per audience (kids 3 to 5, 6 to 8, 9 to 12; teens; adults;
  professionals; older adults; low reading levels; other cultures) for text, target size, density,
  words, icons, navigation, motion and errors, with safety rules for kids.
- **`color-system`**: a visual-weight budget (60-30-10 for marketing, mostly neutral for product
  UI), OKLCH scales, three token layers named by job, states, dark mode as its own palette, WCAG
  2.2 contrast with APCA as a second check in dark mode, colour meaning per culture.
- **`responsive-layout-and-sizing`**: target sizes (WCAG 24 px and 44 px, Apple 44 pt, Android
  48 dp), a button scale, 4/8 px spacing, fluid type with clamp(), mobile-first breakpoints set by
  content, container queries, thumb reach, safe areas, and layout patterns per screen size.
- **`design-system-and-handoff`**: W3C Design Tokens (2025.10) shared by mockup and code, every
  component state, a handoff spec Jazelei and Android build from, minimalism as a method, a trend
  check, Liquid Glass and Material 3 Expressive used correctly, motion rules, a heuristic review
  and a quick usability test.
- **`information-architecture`**: inventory and site map in the user's words, card sorting and
  tree tests, main tasks within 3 taps, navigation patterns per product, back behaviour, search,
  URLs, onboarding and empty states.
- **`ux-writing`**: verb-first buttons, errors that say how to fix, confirmations that name the
  action, one name per thing, numbers and dates, inclusive and translatable words.
- **`dashboards-and-data-display`**: decisions first, KPIs with context, the chart for each
  question, accessible chart colours, tables that work on phones, states, dates and filters.
- **`ai-interface-design`**: starting points, streaming and stop, honest progress, sources,
  edit and retry per part, confirmed AI actions with undo, limits and cost, feedback and privacy.
- **`tech-trial`**: every agent looks up the exact version in Context7 or the official docs before
  using a library; anything new or a major upgrade is tested outside the project, recorded, and
  added only with plan approval; skill files are refreshed through a reviewed monthly check.

### Changed
- Every agent persona carries the "current docs and new tech" rule; Context7 is pre-approved
  (`mcp__context7__*`) in every command.
- Gemini designs to the nine UI/UX skills; Jazelei builds from Gemini's handoff spec and returns
  missing states instead of inventing them; Android follows the platform design rules and sizes.

## [1.31.0] - 2026-10-24

### Added
Seven backend skills that turn Omhar's checklist into concrete build rules (checked against the
RFCs, Supabase, PostgreSQL, OpenTelemetry and Standard Webhooks docs on 24 October 2026):
- **`backend-structure`**: folders by feature, thin routes, services and repositories, an
  import-direction lint rule, typed boundaries from schemas, one error hierarchy, validated config
  (Twelve-Factor), size limits, README, decision records and a runbook.
- **`api-design-standard`**: names, methods and status codes; RFC 9457 problem details for every
  error; one schema for validation, types and OpenAPI 3.1; cursor pagination with a maximum;
  caching headers, ETags and `If-Match`; versioning; Deprecation (RFC 9745) and Sunset (RFC 8594).
- **`database-and-migrations`**: constraints, indexes proven with EXPLAIN ANALYZE, no N+1,
  transactions and atomic money/stock checks, Supavisor transaction mode (port 6543) with prepared
  statements off for serverless, and a safe migration playbook (lock_timeout, CONCURRENTLY,
  NOT VALID then VALIDATE, expand and contract, batched backfills).
- **`backend-latency`**: p95 budgets, function and database in one region, parallel calls,
  background jobs, layered caching with correct keys, invalidation and stampede protection, small
  responses, cold starts.
- **`backend-reliability`**: timeouts, safe retries with jitter, circuit breakers, the transactional
  outbox with idempotent consumers and a dead-letter queue, jobs and graceful shutdown, liveness
  and readiness checks, JSON logs with a request ID, OpenTelemetry traces and RED metrics (JS logs
  signal still in development), SLOs and alerts.
- **`integrations-and-webhooks`**: one client module per provider with test modes; inbound
  webhooks verified on the raw body, deduped and processed in a job; outbound webhooks to the
  Standard Webhooks spec; payments confirmed by webhook with idempotency keys, subscription
  lifecycle and reconciliation; email/SMS from jobs; signed upload URLs; outage plans.
- **`data-modeling-and-lifecycle`**: roles and permissions checked on the server, multi-tenant
  isolation in code and RLS, an append-only audit log, delete/soft-delete/archive and retention,
  scripted backfills, Postgres-first search, and permission-checked realtime and notifications.

### Changed
- Omhar builds and reviews to all seven; Bryl's Backend breakdown adds error codes, list limits,
  latency budget, outside calls and migration steps per endpoint; the grill asks about multiple
  businesses or teams and change history.

## [1.30.0] - 2026-10-24

### Added
Frontend skills so sites stay fast and never repeat, duplicate or show the wrong data (checked
against react.dev, nextjs.org, TanStack and MDN on 24 October 2026):
- **`frontend-data-safety`**: one server-data cache with keys per input, latest response wins
  (AbortController; TanStack Query cancels only when the query uses its signal), no double
  submits (pending state, React 19 Actions, idempotency keys), debounced search, bounded retries
  with backoff and jitter, safe polling and reconnects, optimistic updates that roll back, no
  effect loops, an offline queue, and Franco's tests for all of it.
- **`main-thread-performance`**: INP 200 ms, long tasks broken up with `scheduler.yield` (with a
  fallback, since it is not in every major browser), Web Workers, transitions, virtualization,
  `content-visibility`, transform/opacity animations, no layout thrashing or leaks, deferred
  third-party scripts, and real-user measurement with `web-vitals`.
- **`rendering-strategy`**: a rendering choice per route, Next.js 16 Cache Components (`use cache`
  with `cacheLife` and `cacheTag`, Suspense around request-time data, Partial Prerendering),
  server components first, no hydration mismatches or waterfalls, and image, font, bundle and
  prefetch rules.
- **`react-native-performance`**: New Architecture (default since 0.76), Hermes, FlashList v2,
  Reanimated on the UI thread, a free JavaScript thread, fast startup, memory checks, profiled on a
  real mid-range Android phone.

### Changed
- **`react-performance`**: a new Step 0 for React Compiler 1.0 (on for new projects; for existing
  ones, adopt incrementally and keep existing manual memoization, as react.dev advises), plus
  `<Activity>`.
- **`react-best-practices`**: rewritten for React 19: Actions, `useActionState`, `useFormStatus`,
  `useOptimistic`, `use`, `useEffectEvent`, `ref` as a prop, effects that survive Strict Mode,
  URL state, and loops and double-submit anti-patterns.
- Jazelei builds to the new skills; Android to `react-native-performance`; Bryl's plan names the
  rendering per route; Franco's QA lanes include the data-safety tests.

## [1.29.0] - 2026-10-24

### Added
Six QA skills, so Franco tests like a senior QA engineer across web, mobile, API and AI work
(sources checked 24 October 2026):
- **`test-strategy`**: a risk-ranked test plan with entry and exit criteria, the right mix of test
  types per kind of app, test data, factories, fakes (MSW) and real test databases, timed
  exploratory sessions, a standard bug report, and proof the tests are good (Stryker mutation
  testing and fast-check property tests on high-risk logic, a flaky-test rule).
- **`accessibility-testing`**: WCAG 2.2 Level AA with an axe scan in Playwright on every page and
  state, plus the manual checks automation misses (keyboard, screen reader, zoom and reflow,
  target size, motion, forms and logins). Notes the EU Accessibility Act and EN 301 549 status.
- **`performance-testing`**: Core Web Vitals budgets (LCP 2.5 s, INP 200 ms, CLS 0.1 at p75),
  Lighthouse, bundle and image budgets, API p95 and slow queries, and k6 load tests (smoke,
  average, stress, spike, soak, breakpoint) with pass/fail thresholds.
- **`cross-platform-testing`**: Chromium, Firefox and WebKit plus phone presets in Playwright,
  screenshot comparisons, a real-iPhone check before launch, offline and slow network, locales,
  right-to-left and time zones, and mobile end-to-end tests with Maestro or Detox.
- **`api-and-release-testing`**: per-endpoint API cases (validation, auth, permissions,
  idempotency, rate limits), Schemathesis fuzzing from the OpenAPI schema, contract tests (shared
  types, or Pact), webhook tests, a `@smoke` spec run after every deploy with rollback, and live
  uptime and journey checks.
- **`ai-feature-evals`**: golden sets with pass/fail rules, deterministic checks before AI judges,
  a CI gate on every prompt, model or tool change, cost and speed tracked, drift checks after
  launch.

### Changed
- Franco runs the QA lanes each build needs; the verify loop gains a QA lanes group.
- Bryl's plan adds the risk-ranked test plan, supported browsers and devices, performance targets
  and AI eval pass marks.
- Gab wires the smoke test into every deploy and runs load tests on staging; Android runs mobile
  end-to-end tests; Gemini designs to WCAG 2.2 AA.

## [1.28.0] - 2026-10-24

### Added
Five security skills, built from the current standards (checked 24 October 2026), so every
web, mobile, AI, cloud and pipeline project is checked against one baseline:
- **`appsec-baseline`** (every build): OWASP Top 10:2025 mapped to where each risk is handled,
  OWASP ASVS 5.0 (Level 1 for every app, Level 2 with logins, payments or personal data), a
  5-line threat check in every plan, browser protection (XSS, CSP and security headers, cookie
  flags, CSRF, SRI), logins to NIST SP 800-63B rev 4 (15-character passwords when used alone, no
  composition rules or forced changes, breached-password check, passkeys offered, email never a
  login factor, SMS restricted), sessions, JWT and OAuth with PKCE, file uploads, SSRF, path
  traversal, errors that fail closed, and security logging and alerts.
- **`supply-chain-security`**: checking a package before adding it (including AI-suggested names
  that may not exist), lockfiles, install scripts, scanning, SBOM, update bots, and the OWASP
  Top 10 CI/CD Security Risks for pipelines.
- **`ai-app-security`**: the OWASP Top 10 for LLM Applications (2025) and the Top 10 for Agentic
  Applications (December 2025): prompt injection from users and documents, tools that act with
  the user's permissions and confirm destructive actions, model output treated as untrusted,
  provider keys on the server, and cost and abuse limits.
- **`mobile-security`**: the OWASP Mobile Top 10 (2024), the MASVS control groups, PWA rules and a
  store-release checklist.
- **`cloud-and-privacy`**: least-privilege cloud access, private buckets, containers and the OWASP
  Kubernetes Top 10 (2025), tested backups, monitoring, an incident plan, SPF/DKIM/DMARC, privacy
  laws (GDPR, Singapore PDPA, Philippines Data Privacy Act) and card payments under PCI DSS 4.0.1
  (hosted checkout, the January 2025 SAQ A script rule).

### Changed
- Custodio runs the skills that apply on every full review, and his Quick security check grows to
  8 checks (baseline items, plus checks by kind of change). Gab builds pipelines and deploys to
  them, Android builds mobile apps to them, Omhar and Jazelei build to the baseline.
- Bryl's plan names the ASVS level, the threat check and the security skills that apply; the grill
  asks where users live and whether the app takes card payments.

## [1.27.0] - 2026-10-23

### Added
- **`final-security-scan` skill: every build ends with Claude Security.** Anthropic's Claude
  Security plugin (`claude-security@claude-plugins-official`) runs a verified "Scan codebase"
  at the end of `/noxa-build` (whole repository), `/noxa-extend` (the directories the run
  changed) and `/noxa-verify` (the directories it fixed), at an effort set by the tier (T0 and
  T1 `low`, T2 `medium`, T3 `high`). CRITICAL and HIGH findings are fixed the safe way without
  asking, re-gated and confirmed by Custodio; the rest are listed with his recommendation.
- Built around the plugin's own rules, read from its recipes (0.12.0): it runs only in the main
  session (never inside Custodio's subagent), it asks one fixed time-and-token question before
  each scan unless the user's own request already accepted that cost, and "Scan changes" sees
  committed code only, so the pipelines use a scoped "Scan codebase". Because of the question,
  it runs after the final report; a build whose request accepts the cost runs it inside the
  build, before the Completion Mandate. Missing plugin or Workflow tool: skipped with the
  setup line.
- `/custodio` can run it on request for a full security check.

## [1.26.0] - 2026-10-19

### Added
- **Build straight from a review.** `/noxadevteam` now saves its unified review and a
  structured `## Action plan for the build` (one row per item: severity, area, change, files,
  owner, done-when) to `.noxa/review-<date>-<target>/inputs/review.md`, and ends with the ready
  line `/noxadevteam:noxa-extend <slug>` (or `... <slug> only P0 and P1`). `/noxa-extend` uses
  the saved rows as the request: the grill only asks what they leave open, each row's
  "Done when" becomes a goal, and the plan page, mockup and hands-off build run as usual.
  `/noxa-build` points a review folder to `/noxa-extend`.

### Changed
- `/noxadevteam` pre-approves writes only under `.noxa/` (`Edit(.noxa/**)`); it never edits
  code. The validator allows that one path-scoped rule and still fails any other Edit/Write on a
  read-only command.
- **README corrected:** `allowed-tools` pre-approves tools and does not block others (Claude
  Code docs), so "read-only" means the advisor commands never edit code and never pre-approve
  edits; any edit would still ask the user. The old wording said "enforced".

## [1.25.0] - 2026-10-18

### Added
- **`codebase-graph` skill (Graphify).** When Graphify is installed, the pipelines build a local
  knowledge graph of the code at the start of each run (`graphify extract . --code-only`, then
  `graphify update .`; local, no model, no API key) and refresh it after each fix round. Bryl
  uses it to map and size changes, Omhar to see every caller before changing shared code,
  Franco for root causes and regression reach, Custodio to trace input to the database and find
  unguarded routes, Jazelei before changing shared components, and the `code-reuse-auditor` to
  find existing code by purpose. The graph is treated as a map: answers are confirmed in the
  code. Not installed: normal search, never an install mid-run. The hosted Graphify Cloud is not
  used unless the user set it up.
- **`strix-pentest` skill (Strix).** Custodio attack-tests the app with Strix, which runs it in
  a Docker sandbox and keeps only vulnerabilities it proves with a working exploit. Quick scan
  on changed code in the verify loop on T2 and above, standard before launch, deep on request.
  Only the user's own code and local dev server, or a deployed address the user approved in the
  grill; never production data by default; the model account is the user's own. Proven findings
  become verify-loop findings (a proven ship-blocker carries a veto), and `strix_runs/` is
  deleted afterwards. Missing Strix, Docker or a configured model: the lane runs without it.

### Changed
- **21st MCP:** Gemini now uses it directly (`get_inspiration`, `search`, themes as a palette
  source in Mode F, `search_logo`), and the Zelix Design Lead can use it for inspiration and
  logos. `ui-craft` documents the free inspiration and theme tools and the current SVG logo
  output. `/zelix` gains the 21st tools.
- The grill asks whether the team may attack-test the local app, and a deployed address.
- `.gitignore` setup adds `graphify-out/` and `strix_runs/`.

## [1.24.0] - 2026-10-17

### Added
- **Idempotency is Custodio's fifth pillar.** A request that arrives twice (double click,
  phone retry, resent webhook, redelivered job, replayed request) takes effect once. Rules:
  an `Idempotency-Key` per user action, claimed atomically in the same transaction (never
  check-then-insert), the stored response returned on a repeat (`422` for a reused key with a
  different body, `409` while the first is still running), a unique constraint on the natural
  business key, keys passed on to payment providers, webhooks and jobs deduped on their event
  or job id. Missing on money, stock or bookings is CRITICAL; on other creates or sends, HIGH.
  Six new checklist items (27 to 32), including a double-send test. Also the sixth item of the
  Quick security check, so every build is checked.
- **Builders build it:** Omhar adds idempotency to every write that creates, charges, books,
  uses up or sends, and marks each in the API contract; Jazelei sends one key per user action
  (reused on retries) and disables the button while the request runs.

### Fixed
- **Agent Skills standard:** 6 skill descriptions were over the 1,024-character limit
  (`plain-language-brief`, `seo-aeo`, `ad-proposal-builder`, `geo`,
  `whatsapp-playbook-generator`, `video-capture`); shortened, triggers kept. 4 descriptions had
  an unquoted `: ` that strict YAML parsers reject; now quoted. All 48 skills load in a strict
  YAML parser with names matching their folders.

## [1.23.0] - 2026-10-17

### Changed
- **Every build gets a security check.** Before, Custodio only ran on T2 and T3, so a small
  public form or API could ship unchecked. New **Quick security check** on T0 and T1, on the
  changed files: leaked keys (`secret-safety`), the 4 Hard Ship-Blockers, server-side input
  validation, raw HTML or SQL built from user input, and an audit of new packages. On T0 the
  same specialist fixes what it finds and Custodio re-checks (up to 2 rounds); on T1 it runs as
  the verify loop's security lane. T2 and T3 keep the full review.

## [1.22.0] - 2026-10-17

### Added
- **`font-and-palette` skill: the user picks fonts and colours from ranked options.** In every
  project with screens, Gemini (new Mode F) researches while Bryl plans: the real fonts and
  colours of 5 to 8 leading sites in the category (read from the browser, not guessed), a
  longlist of at least 12 fonts from Google Fonts and Fontshare, and at least 3 different
  palette directions with every role in light and dark. Everything is scored on one rubric
  (Fit 35, Readability 25, Stands out 20, Technical 20) and ranked. The user sees at least 3
  font pairs and 3 palettes on a page with the real fonts embedded and a "try them together"
  preview, and picks in one question. The pick is written to `.noxa/<slug>/look.md`.
- `scripts/fonts.py`: `catalog` searches both free catalogs (category, language subset,
  weights, variable, popularity, less-overused) and `embed` inlines the real fonts as base64
  woff2. `scripts/palette_check.py`: WCAG 2.2 contrast for every role pair and a
  colour-blindness simulation (Machado 2009). Standard library only. Tested on macOS: 5 fonts
  embedded at 98 KB; the page drew every font at 390 and 1280 with no sideways scroll.

### Changed
- `/noxa-build` STEP 2.3 and `/noxa-extend` STEP 4.3: the font and colour pick, after the plan
  and before the mockup. `/noxa-extend` runs it only for a new look or an app with none.
- The mockup embeds the chosen fonts instead of a system stand-in; Jazelei builds `look.md` as
  the design tokens; Gemini's visual lane reports any other font or colour as P1.
- The grill asks which fonts and colours are fixed and which colours to avoid.
- `WebSearch` added to `/gemini`, `/noxa-build`, `/noxa-extend` and `/noxadevteam:plan`.

## [1.21.0] - 2026-10-17

### Added
- **`hands-off-build` skill: ask everything first, then build without asking.** A run now has an
  ask window (grill, readiness sweep, map, pressure-test, plan page, mockup) and a build lock
  (build, tests, gates, verify loop, mandate, report). After the mockup is approved, nobody calls
  `AskUserQuestion` until the final report. An open question becomes a call the team makes in a
  fixed order (brief, plan, project conventions, team standards, safest option) and logs in
  `.noxa/<slug>/calls-made.md`. Nothing unapproved is added on its own (dependencies, paid
  services, migrations); a missing key builds behind a placeholder and the goal is marked
  "waiting on you".
- **`goal-check` skill: the build is checked against what the user asked for, on video.** Bryl
  writes `.noxa/<slug>/goals.md` from the brief's "Done means" (start, steps, what must be on
  screen). Franco writes them as a Playwright spec with video on, cuts the video into frames, and
  judges each goal `done`, `not done` or `waiting on you`. A missed goal is a P1 `goal` finding
  (P0 for the main journey) that the verify loop fixes; GREEN needs every goal done. The spec
  stays in the repo as an e2e test.

### Changed
- **Grill:** a readiness sweep before the summary (words on screen, images, sample data, limits,
  errors, keys, new tools, existing data), and "Done means" is always asked.
- **Bryl's plan:** new `Keys and accounts` and `Calls we'll make without asking` sections, a
  builder pre-mortem that returns every open question at once, and `goals.md`.
- **Plan page:** "How we'll know it's done" lists the goals; a new "Before we start" box shows the
  keys to add and the small calls.
- **Resuming an approved plan** (`/noxa-build <slug>`, `/noxa-extend <slug>`) no longer asks
  "Build from it?"; typing the slug is the yes.
- **Security veto no longer pauses the loop.** A vetoed finding becomes a P0 fixed the safe way;
  only Custodio can close it. `VETOED` now means the safe fix failed after 3 rounds, and the
  final report asks the user.
- **Unit tests** with no approved runner: no question; the tests are listed for later.
- Final reports lead with the goals and "Calls we made for you".

## [1.20.0] - 2026-10-10

### Added
- **`secret-safety` skill**, from the user's API security guidelines: where keys leak (built JS,
  public env-var prefixes, browser calls to paid APIs, browser storage, git), the backend-proxy
  pattern, and Custodio's pre-launch scan of the build output. A leaked secret is P0 and the key
  must be rotated. Wired into Custodio (mandatory), Omhar and Jazelei.
- **`/noxadevteam:demo-video <url>` and the `demo-video` skill: narrated demo videos.** Franco
  writes a short script (what to say, what to click), the user approves the words, then
  `skills/demo-video/scripts/demo.py` makes the voice first, records the browser doing each
  step while its voice plays (a drawn cursor glides to each target and shows a click ring;
  typing is visible), and joins voice, video and captions into one MP4 (H.264, AAC, a caption
  track, plus a `.srt`). It installs itself on first run, shares Chromium with
  `video-capture`, and deletes its working files.
- **Voices:** ElevenLabs or OpenAI when a key is set, otherwise the computer's own voice
  (macOS `say`, preferring a Premium voice if installed; Windows built-in; Linux espeak-ng).
  Kokoro and Piper were tested and left out: Kokoro needs Python 3.10+, and Piper's macOS
  package fails on Python 3.9.
- **Tested on macOS:** a 5-step demo of a sample booking site came out at 21 s and 0.7 MB in
  34 s, including the first-run install; audio, captions and the on-screen steps lined up.
  Windows and Linux voices are written but untested.
- The build reports' "Suggested next step" mentions the demo video on GREEN.

## [1.19.0] - 2026-10-09

### Added
- **`search-visibility` skill: every public website gets strong SEO, AEO and GEO.** Built from
  three research passes checked on 9 Oct 2026 against Google Search Central, the Bing Webmaster
  Guidelines, the OpenAI, Anthropic and Perplexity crawler docs, and published studies. The core
  finding: the three overlap, Google uses no special AI markup, and most AI crawlers cannot run
  JavaScript. Rules cover server rendering, `noindex`, canonical, robots.txt, sitemap, status
  codes, titles, structured data that still earns results, AI search bots versus training bots,
  answer-first content, checkable facts, freshness, and business identity. A myths list covers
  `llms.txt`, FAQ and HowTo markup, and "AI schema".
- **Who does what:** the grill asks the target searches, the area and the AI-training choice;
  Bryl's plan gains a `## Search visibility` section; Jazelei builds the pages and Omhar the
  server side; Franco runs a pre-launch search check (raw HTML without JavaScript, status codes,
  robots.txt, sitemap, JSON-LD), which the verify loop fixes like any finding.

### Changed
- The Zelix `seo-aeo` and `geo` skills no longer teach outdated advice: FAQPage is optional
  (Google ended FAQ rich results on 7 May 2026), `llms.txt` is dropped, the AI bot list now
  separates search bots from training bots, and an unsupported "1.8x more citations" schema
  claim is replaced. Where they disagree with `search-visibility`, that skill wins.

## [1.18.2] - 2026-10-06

### Changed
- **Franco owns code health.** After every task he finishes, he runs `/simplify`,
  `dead-code-detector`, `code-reuse-auditor` and `file-size-guard` on the changed files, then
  re-runs the tests and undoes any cleanup that broke something. In a review he reports what
  each would change, without changing it. Inside the pipelines, `completion-mandate` already
  does this at the end, so it is not run twice.
- **Franco checks whole flows on video.** His new "Flow check on video" runs a Playwright Test
  spec for the flow (sign-up, booking, checkout) that keeps a video only when the flow fails,
  with each action labeled. On a failure he reads the frames, writes the step and second it
  broke, sends it to the owner, and re-runs, up to 3 rounds. Used in the verify loop for the
  plan's main journey, in `/franco` debugging, and on request.
- **`unit-tests` skill: Franco writes unit tests.** Before, the quality gate ran unit tests only
  if a project already had some, and no agent wrote them. Now Franco tests the new logic after
  every build (new STEP 3.2 in `/noxa-build`, 5.2 in `/noxa-extend`, before the gate), adds a
  test that fails on the old code for every bug he fixes in `/franco`, and writes them on
  request. He uses the project's runner; with none, Bryl's plan proposes Vitest for the user
  to approve. Tests are fast and isolated, and each must be shown able to fail.
- **Recordings are deleted as soon as they are used.** After each round, only the frames cited
  as evidence are kept, in `.noxa/<slug>/artifacts/evidence/`; everything else is deleted
  right away, and the evidence goes when the loop ends. Before, recordings were kept until the
  final verdict.
- The validator accepts `Skill("name")` for skills built into Claude Code (`simplify`, `loop`).

## [1.18.1] - 2026-10-06

### Changed
- **Every agent now talks to the user in plain, short words.** Gemini, Jazelei, Omhar, Custodio,
  Franco, Manny, Gab, Android, Diwa and Zelix must invoke `plain-language-brief` before any
  message the user reads: layman's terms, answer first, short, no essays. Before, only Bryl had
  to. Their reports to Bryl keep their technical format, so the pipelines are unchanged.

## [1.18.0] - 2026-10-06

### Added
- **`grill-me` skill: Bryl asks until the team understands.** The first step of every new
  feature or system. Rounds of plain questions through `AskUserQuestion`, up to 4 at a time,
  each with Bryl's recommended answer first. A round asks every open decision whose earlier
  decisions are settled; questions that depend on an open answer wait. Facts come from the
  code and the project map, never from the user. No question limit; "use your
  recommendations" fills in the rest, marked as assumed. Ends with a "Here's what I
  understood" the user must confirm, saved as `.noxa/<slug>/inputs/brief.md`. The method is
  Matt Pocock's grilling skill (mattpocock/skills, MIT), credited in the skill.
- **`plan-page` skill: the plan as a web page for the user.** Bryl turns the agent-facing
  `plan.md` into `.noxa/<slug>/plan.html`: the short answer, who it's for, a flow diagram of
  the user's steps, a diagram of what happens behind the scenes, what gets made, who does what,
  risks, what saying yes costs, and how it will be checked. Plain words, no code names, word
  limits per box, 450 words of prose at most. A fixed `template.html` (light and dark mode,
  phone width, print, Mermaid from jsDelivr) keeps every plan looking the same. The page is
  opened in the browser and, when the Artifact tool is available, published as a private link.
- **A mockup step before any code is written** (Gemini's new Mode E). After the plan is
  approved, for features with screens, Gemini mocks up the main screens in one self-contained
  page, desktop and phone, with the states that matter, in the project's real look (the code
  map's tokens in `/noxa-extend`), with sample content marked. The user approves it, or asks
  for changes; a change that alters the plan goes back to Bryl first. One design by default,
  2 or 3 options on request.
- **`goal-and-loop` skill: the team uses Claude Code's `/goal` and `/loop`.** `/goal` keeps
  Claude working until a checkable finish line is true. Only the user can start it, so Bryl
  writes the exact line to paste: every run that ends `ESCALATE` now offers one, with the
  check, the scope, a way out and the rails. `/loop` watches something slow on a timer; Gab
  proposes it for deploys, CI runs, migrations and DNS, says what it checks, how often and
  when it stops, and the main session starts it only after the user agrees.
- **`/noxadevteam:plan <feature>`**: grill, plan page and mockup, each approved, then stop
  before any code. `/noxadevteam:noxa-build <slug>` (or `noxa-extend`) later finds the
  approved plan through `.noxa/<slug>/approved.md` and builds from it.

### Changed
- `/noxa-build` and `/noxa-extend`: new STEP 0.1 Grill, run by the orchestrator as Bryl,
  since subagents cannot ask the user; every later step reads `brief.md`, and Gemini's
  target-user intake skips what the grill settled. The plan checkpoint shows the plan page.
  New mockup gate (`/noxa-build` STEP 2.5, `/noxa-extend` STEP 4.5). Jazelei builds to the
  approved mockup, and Gemini's visual lane in the verify loop reports an unplanned difference
  from it as P1. Agents that hit an unanswered decision return `NEEDS ANSWER` instead of
  guessing; the orchestrator asks the user and re-dispatches.
- `plain-language-brief` covers the grill questions and the plan page; the plan checkpoint is
  no longer described as the only human gate.
- The validator allows `/plan` to write (only under `.noxa/<slug>/`, plus two `.gitignore` lines),
  and knows the built-in `loop` skill is not missing.

## [1.17.0] - 2026-10-06

### Added
- **`ui-craft` skill: one UI craft standard built from four outside sources.** Each answers one
  question, and the skill says where each applies:
  - **taste-skill** v2 ([Leonxlnx](https://github.com/Leonxlnx/taste-skill), MIT): will this
    look templated? Design Read, three dials, the AI-tell bans and a 62-box Pre-Flight.
    Marketing surfaces only, as taste-skill scopes itself.
  - **Web Interface Guidelines** ([Vercel](https://github.com/vercel-labs/web-interface-guidelines), MIT):
    is it built right? Accessibility, focus, forms, motion, performance, i18n, hydration. Every
    screen. Includes the desktop-overscroll rule Vercel added on 5 Oct 2026.
  - **awesome-design-md** ([VoltAgent](https://github.com/VoltAgent/awesome-design-md), MIT):
    what does the named brand really use? A catalog of 74 brand DESIGN.md files, fetched when
    needed with a tested verbatim WebFetch prompt, with rules for borrowing a system without
    copying the brand.
  - **21st MCP** ([21st.dev](https://github.com/21st-dev/magic-mcp), ISC; Magic MCP's successor):
    does a good component already exist? Optional. Used only when connected; paid generation
    and paid components need the user's go-ahead.
- **A "Which rule wins" order** for clashes between sources and with existing team skills,
  with 13 clashes decided up front. Examples: `ui-ux-psychology` beats taste-skill's advice to
  invent realistic names, testimonials and numbers, and its first-person CTAs ("Get My Quote")
  beat Vercel's second-person rule; Vercel's `transition: all` ban beats taste-skill's dial
  table; Zelix skills keep Google Fonts, `100svh` and a passive scroll listener on Zelix
  builds; inside `/noxa-build`, where Gemini may not ask, the Design Read records its
  assumptions instead. taste-skill's Pre-Flight counts an overridden box as a pass.
- Third-party notices in `skills/ui-craft/references/LICENSES.md` and the README.

### Changed
- **Jazelei** must invoke `ui-craft` before UI code: Design Read, 21st search before
  hand-building a standard block, a Web Interface Guidelines audit on every changed file, and
  the Pre-Flight on marketing pages. Reports carry a "UI Craft" block.
- **Gemini** must invoke `ui-craft` before a UX Directive, proposal or verdict. The UX
  Directive gains a "Design Read" section, and reference anchors load the brand's real
  DESIGN.md when one exists (6 of Gemini's 8 anchors have one).
- `/noxa-build` and `/noxa-extend` add `Skill('ui-craft')` to Jazelei's mandatory skill order.
- `/jazelei` and `/gemini` grant the 21st MCP tools; `/noxa-build` and `/noxa-extend` grant
  them plus WebFetch, so the DESIGN.md fetch works inside the pipelines. `/noxa-verify` and
  `/noxadevteam` grant WebFetch, since both dispatch Gemini reviews.
- **The validator now reads the skill files.** It used to look for `.md` files directly in
  `skills/`, but every skill is a folder, so no `SKILL.md` was ever checked (30 files then,
  67 now). It also now catches prose references written as "the `name` skill", not just
  `Skill("name")`. That prose form is how the missing `huashu-design` passed CI: Gemini
  referred to it in prose, in a file the validator already read. Skills that ship elsewhere
  (`frontend-design`, `code-review`, `superpowers`) are listed in `EXTERNAL_SKILLS`.

## [1.16.0] - 2026-09-24

### Added
- **`video-capture` skill: the team can now SEE motion.** An AI cannot watch a video; it can read
  images and numbers. `skills/video-capture/scripts/capture.py` (Python 3.9+, no Homebrew) drives
  Chromium with Playwright and films the page in real time, then FFmpeg cuts the film into contact
  sheets, key frames and detail strips, each tile labelled with its exact time. The browser also
  reports the timing the page's CSS declares for every transition and `@keyframes` animation,
  read from computed style. Subcommands: `record`, `frames` (any video the user made), `compare`
  (reference vs our build, side by side), `clean`, `setup`, and a user-only `screen`.
- **`/noxadevteam:record <url> [what to watch]`**. Franco records the effect you can't describe,
  then says back what moves, how far, how long and with what curve, and asks if it's the one you
  meant. The main reason the skill exists.
- **A motion lane in the verify-and-fix loop.** For any flow with a hover, scroll reveal,
  transition, preloader, menu or carousel, Franco records it at 1440 and a phone preset, with and
  without `--reduced-motion`, checks the declared timings against the plan, compares against a
  reference when one exists, and re-records in the next round to prove a fix. The orchestrator
  deletes the recordings at teardown, per the user's standing clean-up rule.
- **`/noxa-build` takes an optional motion reference** in the up-front intake. Gemini records it
  and writes a **Reference motion** section; you confirm it at the plan checkpoint.

### Tested (macOS, against known values)
- Declared timings matched the k2sd stylesheet (`scale`/`filter` 1000 ms ease, `translate` 300 ms
  ease, `width` 800 ms on hover and 300 ms back) and a custom `cubic-bezier(0.2, 0.8, 0.2, 1)`.
- Step-to-video sync: `action_s` within 0.02 s of the first changed frame across three recordings,
  drift under 0.04 s, on desktop and a phone preset. Allow about 0.1 s on real sites.
- Tile labels: every tile showed the frame on screen at its label on a frame-counter video (34 of
  34 sheet tiles; 20 of 20 detail tiles with a window starting between frames).
- Scrolling reached the real bottom on a normal page, an inner app panel, a page where `<body>`
  scrolls, and a page with a small scrolling code box mid-screen.
- Bot checks: a challenge page off localhost exits 5; a reCAPTCHA-protected form and an article
  about captchas do not. Our own dev server is never reported as blocked.
- Windows and Linux paths are written but **untested**.

### Changed
- **Playwright permissions actually match the installed server.** Franco, Gemini, Jazelei and
  Zelix granted `mcp__plugin_playwright_playwright__*`, but a Playwright MCP added with
  `claude mcp add` names its tools `mcp__playwright__*`, and `/noxa-build`, `/noxa-extend` and
  `/noxa-verify` granted no Playwright at all. The screenshots the personas call MANDATORY had no
  permission to run. All seven commands now grant both names plus `Bash(python3:*)`.
- **`huashu-design` Part 3 corrected.** It stated as universal fact that a step-driven browser
  "does not paint between calls", then recommended separate calls as the fix, which contradicts
  it. A reviewer's test showed the frozen reading does not always happen. It now says what is
  actually known and points at frozen frames, real-time recording, or a standalone script.

### Note
- **Built, then broken on purpose.** Four read-only reviewers and a skeptic per serious finding
  confirmed 22 defects before release, all fixed and re-tested. The ones that mattered most:
  `@keyframes` easing always reported `linear`; every sheet tile was labelled up to half a step
  early; the cookie-banner step could press any "OK" or "Reject" button in our own app; hover
  times were logged when the step began, not when the mouse arrived; and references were headed
  for a git-tracked folder, which would have committed other companies' sites into client repos.
- **Then broken again.** A second round of three reviewers and skeptics confirmed 19 more, many of
  them holes in the round-one fixes: the "never commit a reference" fix only held inside this
  plugin's repo, so every run folder now carries its own `.gitignore` and the pipelines add
  `.noxa/*/artifacts/` to the project's; a login page or a reCAPTCHA notice on our own dev server
  was reported as a bot check; a 404 page exited 0 (now `PAGE ERROR`, exit 8); detail tiles were a
  frame late when a window started between frames; and the start sync marker was often already on
  screen at frame 0, which made every time about 0.1 s late. All fixed and re-tested.

## [1.15.0] - 2026-08-31

### Added
- **`plain-language-brief` skill — Bryl now writes in plain English.** Bryl is the only persona
  who reports to the user; the other eight report to him. Every word the user reads passes
  through him, so he is the right chokepoint for a readability rule. The skill is MANDATORY for
  him in all six modes (unified review, triage, planning, quality gate and mandate, codebase
  mapping, architectural decisions).
- **The unified review, rewritten.** `Executive Summary` becomes `The short answer`.
  `SLC Verdict` becomes `Quality check`. `Critical Issues (P0 -- Must Fix)` becomes
  `Stop now (P0)`, and the other three buckets follow. Nothing is removed: the four severity
  groups keep their order, and every code stays in brackets so `verify-and-fix-loop`, which
  reports findings as `severity: P0`, still matches.
- **Rules with numbers instead of adjectives.** Sentences capped at 15 words, paragraphs at
  three sentences, one idea per sentence, a word ceiling per mode, and at most five issues shown
  per bucket with the rest written to `overflow-findings.md`. Idioms, metaphors, phrasal verbs
  and hedging are banned by name, because English may not be the reader's first language.
  A jargon table converts every term Bryl uses today.

### Changed
- **`commands/agents/bryl.md`** — the mandatory-plugins line plus a reminder in each of the six
  mode sections, stating for that mode what becomes plain and what stays frozen.
- **`commands/bryl.md`** — the solo review command now invokes the skill before responding.

### Note
- **The skill carries a hard boundary, and it is the point of the design.** `plan.md` and
  `codebase-map.md` are consumed by other agents: their skeletons, bold field labels, paths,
  type names, contract keys, gate names, status words, commands and error strings are
  load-bearing. Simplifying any of them breaks the pipeline. The skill rewrites only the prose
  a person reads and freezes everything an agent reads, with the boundary stated before any
  writing rule.
- **A finding about this repo's CI, surfaced while building the skill.** `scripts/validate.mjs`
  does not check skill files at all. Its scan list comes from `lsMd("commands")`,
  `lsMd("commands/agents")` and `lsMd("skills")`, and `lsMd()` returns only `.md` files sitting
  directly inside a directory. Since `skills/` holds only subdirectories, `lsMd("skills")`
  returns an empty list, so nothing under `skills/<name>/SKILL.md` is ever scanned. A dangling
  `Skill("...")` or a stale model string inside a skill file passes silently. That is how
  `huashu-design` stayed missing while every persona required it. Skill files must be checked by
  hand until the validator is widened.

## [1.14.0] - 2026-08-16

### Added
- **`huashu-design` skill — closes a dangling mandatory reference.** Gemini has been
  instructing agents to invoke `huashu-design` since before this release, in three persona
  files across five call sites, but the skill never existed. Every hi-fi prototype, design
  variant, mockup, deck, motion demo, or design grade was being produced against a skill
  that could not resolve. This makes those existing promises real, covering all eight
  declared capabilities: hi-fi HTML prototypes, interactive demos, app/iOS mockups,
  design-variant exploration, slide decks, motion/animation demos, design-direction
  advisory, and the 5-dimension expert review.
- **The 5-dimension design grade.** Named in four of the five call sites and previously
  undefined, now specified: **Hierarchy · Rhythm · Restraint · Motion · Finish**, 0-10 each
  for 50 total, each with observable anchors at 3 / 7 / 10 and a concrete test (blur to 8px;
  count unique spacing and type values; delete the most decorative element; 60- and
  300-character strings at 320px). A verdict ladder maps the total to a severity, so a grade
  lands as a real review finding rather than an opinion: below 30 is P0, 30-37 is a P1
  SLC-Lovable violation, and any single dimension at 4 or below caps the verdict at P1
  regardless of total.
- **The motion verification trap, encoded.** The repo's own hard-won lesson now lives in the
  skill: a browser driven through tooling does not paint between calls, so a transition
  triggered in one call and measured in the next reads as frozen at its start value. That
  previously produced three false readings and a false explanation written into a code
  comment. The skill mandates separate calls, `getAnimations().pause()` with `currentTime`
  for deterministic frames, or a standalone script — and states plainly that a screenshot
  never proves motion is correct. Also carries the Tailwind v4 `translate` vs `transform`
  trap.

### Changed
- **Zelix** craft-skills section rewritten: `huashu-design` now ships in this plugin rather
  than being sourced from the wider toolset, and `frontend-design` is marked as the external
  install it actually is.

## [1.13.0] - 2026-08-16

### Added
- **`ui-ux-psychology` skill — the conversion floor.** A shared standard (not Zelix-only)
  enforcing four mechanics on any surface where a user decides, completes, pays or stays:
  **Smart Defaults** (every field ships pre-answered, max 4 visible choices, keep the escape
  hatch), **Goal Gradient** (never render 0%, credit work already done, name every step),
  **Endowment / Loss Aversion** (name the user's own artifacts and quantify the loss; the
  decline option states what declining means), and **Contrast / Anchoring** (never show a
  cost in isolation; the anchor renders first, and every add-on is expressed both absolutely
  and relatively). Carries a decision matrix by surface type, a per-mechanic instrumentation
  table, an anti-pattern list, and a 31-item binary pre-ship checklist.
- **The Truth Gate.** These four mechanics are the machinery of dark patterns, so the skill
  makes the line testable rather than advisory. The **Receipt Test** requires every on-screen
  number, countdown, scarcity badge, "was" price and progress value to name the field, query
  or timestamp that produces it. A claim with no receipt is a **P0 that blocks ship** — it is
  a correctness bug (the UI asserts state the system does not implement), and for the
  regulated verticals this plugin builds for (dental, medical, aesthetic, financial) it is
  consumer-protection exposure carried by the client.

### Changed
- **Gemini** must invoke `ui-ux-psychology` before any UI proposal, UX Directive or Lovable
  verdict on a decision surface. Beautiful-but-converts-at-zero is now a FAIL, not a P3.
- **Jazelei** must invoke it before building any form, onboarding flow, progress indicator,
  paywall, pricing table, upsell or cart/checkout — same standing as `react-performance` —
  and its pre-ship checklist must pass before claiming a component done.
- **Manny** gains a mandatory-plugins block and **owns the Truth Gate verdict**, with standing
  to ask "show me the receipt" for any claim on screen.
- **Zelix** gains it as a second always-on floor beside `zeta-web-standards`: that one governs
  how a page looks, this one governs whether it converts. Added to the Zelix skill catalog and
  to the standard site-build layering as step 3.

## [1.12.0] - 2026-06-14

### Changed
- **Model pinning hardened to the `opus` alias.** Every command frontmatter now sets
  `model: opus` instead of the pinned `claude-opus-4-8`. The alias always resolves to the
  newest Opus the running CLI supports, so a command can no longer *silently* fall back to an
  older model (e.g. showing `claude-opus-4-7`) on a CLI that doesn't recognize a pinned id.
  `scripts/validate.mjs` now accepts `opus` as a valid model value.
- **Deeper reasoning by default.** Every persona's "Cognitive standard" is upgraded to an
  explicit ultrathink directive — reason at maximum depth and self-critique before answering,
  then return concise, high-signal output. The `noxadevteam` spawn template reinforces the same.

### Note
- Resolving to Opus 4.8 specifically still requires a Claude Code CLI new enough to know that
  model. The alias guarantees "newest available Opus" but cannot conjure a model an old CLI
  lacks — run `claude update` and refresh the installed plugin to pick this up.

## [1.5.0] - 2026-06-02

Harness upgrade. Five improvements drawn from a gap analysis against larger
spec-driven harnesses, while keeping Noxa a focused review-and-fix team.

### Added
- **CI + self-validation** — `scripts/validate.mjs` (zero-dep) and a GitHub Actions
  workflow that checks every command's model, every `@agents/*.md` and `Skill("…")`
  reference, manifest validity, and guards against stale model strings. Broken
  references and bad model ids can no longer ship silently.
- **Persistent project memory** — `noxa-memory` skill plus a durable `.noxa/memory/`
  convention. The team now writes a `codebase-map.md` once and refreshes it across
  runs instead of re-learning the repo from scratch every time.
- **Pre-plan pressure-test** — `predict-pressure-test` skill. Before Bryl plans, a
  fast multi-persona panel (Omhar, Custodio, Manny, Gemini) votes GO / CAUTION / STOP
  on the proposed approach, catching bad plans before execution.
- **Privacy guard hook** — `.claude/hooks/privacy-block.cjs` blocks the team from
  reading `.env`, secrets, and key material during any run, with an `APPROVED:` escape hatch.
- **Cross-tool discovery** — root `AGENTS.md` mirrors the team and commands so Codex,
  Cursor, and other `AGENTS.md`-aware tools can discover the personas.
- **Release tooling** — `RELEASING.md` checklist and a `version` bump guard in CI.

### Changed
- **Read-only enforcement** — the pure-review commands (`noxadevteam`, `bryl`, `omhar`,
  `custodio`, `gab`, `manny`, `android`) no longer carry `Edit`/`Write` in their
  `allowed-tools`. "Advisor that never touches your files" is now enforced, not just promised.
- All agent personas and pipeline references bumped from Opus 4.7 to **Opus 4.8**.

## [1.4.0] - 2026-05-29

### Added
- UX-first discipline: Phase 0 UX Discovery in `/noxa-build`, Gemini Mode D, Franco
  Mode E Simplicity QA, and clarity/simplicity gating in the verify-and-fix loop.
