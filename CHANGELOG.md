# Changelog

All notable changes to the Noxa Dev Team plugin are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/); versioning is [SemVer](https://semver.org/).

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
