# Changelog

All notable changes to the Noxa Dev Team plugin are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/); versioning is [SemVer](https://semver.org/).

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
