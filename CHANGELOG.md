# Changelog

All notable changes to the Noxa Dev Team plugin are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/); versioning is [SemVer](https://semver.org/).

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
