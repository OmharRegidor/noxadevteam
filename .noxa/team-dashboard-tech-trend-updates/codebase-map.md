<!-- noxa-extend Phase 0, mapped at af2d7f4 (plugin 1.37.0), 2026-11-14. Starts from .noxa/memory/codebase-map.md; checked and extended for this feature. -->
# Codebase Map - team-dashboard-tech-trend-updates

This feature has two sides:
- **This repo (brownfield):** a Claude Code plugin made of Markdown files. It gets one new command and a small script that writes `team.json`.
- **New repo `~/Desktop/noxa-team-dashboard` (greenfield):** does not exist yet (checked: no folder). No code, schema, tokens or flows to reuse. Next.js on Vercel + Convex (data, cron, Convex Auth with GitHub) + Groq. Everything there is new; the rules below apply to this repo only.

## Stack
- Framework: Claude Code plugin (Markdown prompts). No app, no server, no `package.json`, no lockfile. Manifest `.claude-plugin/plugin.json` (`noxadevteam`, version `1.37.0`); marketplace `.claude-plugin/marketplace.json` (`omhar`, source = git URL of this repo).
- Database: none in this repo. The dashboard's data lives in Convex (new repo).
- Auth: none in this repo. Dashboard uses Convex Auth with GitHub, allowlist of one account (new repo).
- Styling: none in this repo. Generated pages carry their own CSS (`skills/plan-page/template.html`).
- Tests: no test runner. The only gate is `node scripts/validate.mjs` (zero dependencies, Node 18+; CI runs it on Node 20 in `.github/workflows/validate.yml` on push and PR to `main`). Checked today: `OK noxadevteam v1.37.0 - 137 files validated, 0 errors`.

## Existing schemas (DO NOT recreate)
- No database schemas in this repo.
- Command frontmatter (parsed by `scripts/validate.mjs` `parseFrontmatter`, one `key: value` per line between the first two `---`): `description` (required), `allowed-tools` (required), `model` (optional; must be in `VALID_MODELS`: `opus`, `claude-opus-4-8`, `claude-haiku-4-5-20251001`), `argument-hint` (optional). Source: `commands/log.md`, `commands/record.md`, `commands/plan.md`.
- Skill frontmatter: every `skills/<name>/SKILL.md` (105 of them) starts with `---` and has `name:` and a one-line `description:` (no block scalars; some descriptions are wrapped in double quotes, e.g. `skills/impeccable/SKILL.md`). Some add `version`, `license`, `user-invocable`, `argument-hint`.
- Persona files `commands/agents/*.md` have NO frontmatter. Line 1 is `# <Name> -- <Role>` (e.g. `# Omhar -- Senior Backend Engineer`). That line is the only parseable name and role.
- Zelix catalog: Markdown table in `commands/agents/zelix-add-skill.md` (rows start with `` | `skill-name` | ``).

## Existing patterns (FOLLOW these)
- Commands: `commands/<name>.md` = frontmatter + a short body that names the persona (`You are running as **Diwa**...`), reads `@agents/<persona>.md`, and calls `Skill("<skill>")`. `$ARGUMENTS` carries the user's input. Empty input is handled with `AskUserQuestion`. Examples: `commands/log.md` (thin wrapper), `commands/record.md` and `commands/demo-video.md` (Franco + one skill), `commands/plan.md` (orchestrator, no `model` line).
- Model line: use `model: opus` (alias). The word "sonnet" anywhere in a command, persona or skill fails the validator (`STALE_PATTERNS`), as do "Opus 4.7" and `claude-opus-4-7`.
- Write access: a command that lists `Edit` or `Write` in `allowed-tools` must be in `WRITE_ALLOWED` in `scripts/validate.mjs`, with a one-line reason comment. The new command edits skill files, so it needs this entry. Bash access is scoped per tool, e.g. `Bash(git:*)`, `Bash(ls:*)`, `Bash(python3:*)`; a network call would need `Bash(curl:*)` or `WebFetch`.
- References: every `Skill("x")` and every prose `` `x` skill `` in commands, personas and skills must resolve to `skills/x/SKILL.md` or be in `EXTERNAL_SKILLS`. Every `@agents/x.md` must exist.
- The reviewed refresh this feature automates: `skills/tech-trial/SKILL.md` section 4 "Keeping skill files current (monthly, reviewed)": (1) check release notes of a fixed list (React, Next.js, React Native/Expo, Supabase, Tailwind, TanStack Query, Playwright, OWASP, WCAG, NIST 800-63, PCI DSS, Apple HIG, Material, Core Web Vitals, OpenTelemetry, Context7); (2) per change, draft old line / new line / source; (3) user approves, apply only approved edits, bump version + CHANGELOG. It says it "can run as a scheduled routine (`/schedule`)". The new command should follow these 3 steps and section 4 should be updated to point to it (and to say weekly via the dashboard).
- Release (`RELEASING.md`): run validator, bump `plugin.json` version (new command = minor, so `1.38.0`), add a `CHANGELOG.md` section `## [x.y.z] - YYYY-MM-DD` with Added / Changed / Fixed / Removed, re-run validator, commit `chore: release vX.Y.Z`, tag `vX.Y.Z`, push with tags. A new command also needs a row in the `AGENTS.md` Commands table and a line in the `README.md` tree under `commands/`.
- Commits: conventional style (`feat(scope): ...`), normally straight to `main`. This feature's command is the exception by design: it drafts edits on a new branch for review.
- Secrets: `hooks/privacy-block.cjs` blocks reading `.env`, `.env.*`, keys and credentials during a run (override `NOXA_ALLOW_SECRETS=1`). So the command must take any dashboard token from a shell environment variable, never from a `.env` file. Existing env vars: `NOXA_OBSIDIAN_VAULT`, `NOXA_ALLOW_SECRETS`, `IMPECCABLE_BIN`. A new one (e.g. `NOXA_DASHBOARD_URL` + `NOXA_DASHBOARD_TOKEN`) follows that `NOXA_` naming.

## Reusable components (USE these, don't rebuild)
- `parseFrontmatter` - `scripts/validate.mjs` (not exported; the team.json script copies the same 10-line logic or the validator is changed to export it; either is fine, the validator is "extend only").
- `skills/tech-trial/SKILL.md` section 4 - the refresh steps and the old line / new line / source draft format.
- `skills/plain-language-brief` - wording for every story and the command's report.
- `skills/avoid-ai-tells` - hard rule for the dashboard UI and the Groq story prompt.
- `skills/ai-app-security` - Groq output is untrusted; feed text is untrusted (prompt injection from release notes or HN titles).
- `skills/secret-safety` - Groq key and GitHub token stay server-side in Convex env vars.
- `skills/integrations-and-webhooks`, `skills/backend-reliability` - feed clients, timeouts, retries for the weekly cron.
- `skills/goal-and-loop` - `/loop` and `/schedule` guidance (not needed for the cron, which runs in Convex).
- `skills/plan-page/template.html` - plan page for the user.

### How the dashboard should read the team (recommendation)
What is machine-readable today, checked:
1. Skill list with name + description: reliable (all 105 `SKILL.md` have both).
2. Persona name + role: line 1 of each persona file (reliable, simple regex).
3. Persona to skill links: the `Skill("x")` and `` `x` skill `` mentions inside each persona file (the same patterns the validator already parses). This links 88 of 105 skills to at least one persona.
   - Noise: `tech-trial`, `plain-language-brief` and `avoid-ai-tells` appear in all 11 persona files; show them once as "used by everyone".
   - 13 of the remaining 17 are Zelix skills (from `commands/agents/zelix-add-skill.md` and `commands/zelix.md`): `ad-proposal-builder`, `analytics-tracking`, `animated-components`, `dark-light-toggle`, `design-system-selector`, `geo`, `multi-language`, `preloader`, `respondio-agent-builder`, `seo-aeo`, `sticky-footer-bar`, `web-performance`, `zeta-web-standards`.
   - Pipeline-only, used by commands not personas: `enforce-ownership`, `hands-off-build`, `predict-pressure-test`. Unlinked anywhere: `improve-animations` (part of the Emil set).
4. `AGENTS.md` Skills table: owners are named in free prose ("Omhar and Jazelei build to it; Custodio checks it"). Good for people, not reliable for a parser. Use it only as a fallback hint.

Most reliable source: a new zero-dependency script in this repo, `scripts/team-json.mjs`, that builds `team.json` from (1) + (2) + (3), groups the rest as `everyone`, `zelix` and `pipeline`, adds `version` from `.claude-plugin/plugin.json`, and lists any skill it could not place. Commit the output (e.g. `team.json` at the root) and have the validator fail when it is out of date, so it can never drift. Note: the repo is **private** (raw.githubusercontent.com returned 404 today; `HANDOFF.md` says the same), so a plain raw URL will not work. See open question 1.

## Design tokens (USE these - no hardcoded values)
- Color tokens: none in this repo. The dashboard's look comes from `.noxa/team-dashboard-tech-trend-updates/inputs/design-brief.md` (Instrument panel, Braun) and is built fresh in the new repo.
- Spacing scale: none in this repo.
- Radius scale: none in this repo.

## Critical existing flows (regression-test these)
1. **validate**: `node scripts/validate.mjs` exits 0 (today: 137 files, 0 errors). The new command, the `WRITE_ALLOWED` entry, the team.json check and every new `Skill()` reference must keep it green, locally and in CI.
2. **plugin-install**: `/plugin install noxadevteam@omhar` loads all commands, personas and skills from `main`. A broken frontmatter or a stray file in `commands/` (every `.md` there becomes a command) breaks it.
3. **pipelines and solo commands**: `/noxa-build`, `/noxa-extend`, `/noxa-verify`, `/noxadevteam`, `/plan` and each persona command still resolve every `Skill()` and `@agents/` link. Edits to `skills/tech-trial/SKILL.md` must keep its sections 1-3 and 5 unchanged (every persona calls it).
4. **privacy-guard**: `hooks/privacy-block.cjs` still blocks `.env` reads while the new command runs; the command must work without reading secret files.
5. **git working tree safety**: the new command creates a branch and commits drafted edits. `HANDOFF.md` and `UI _ UX Psychology.pdf` are untracked on purpose and must never be committed; `.gitignore` has uncommitted lines. The command must stage only the skill files it edited (never `git add -A` or `git add .`), refuse to run on a dirty tree or explain why, and never push or merge on its own.

## Protected files (DO NOT modify without permission)
- `.claude-plugin/plugin.json` (version changes only through the release steps)
- `.claude-plugin/marketplace.json`
- `hooks/privacy-block.cjs`, `hooks/hooks.json`
- `scripts/validate.mjs` (extend only, never weaken; this feature needs a `WRITE_ALLOWED` entry and may add a team.json freshness check)
- `.github/workflows/validate.yml`
- Vendored skill folders with a `NOTICE.md` (byte-identical to upstream, e.g. `skills/impeccable/`, the Emil and Meng To skills). The drafting command must never propose edits inside them; changes there come from upstream.
- `commands/agents/*.md` persona files (the command drafts skill edits only, not persona edits, unless the user approves a find that names one)
- `HANDOFF.md`, `UI _ UX Psychology.pdf` (untracked, private, never commit)

## Open questions for the human
- NEEDS ANSWER 1: Your plugin repo on GitHub is private, so the dashboard cannot read the team list from a public link. Which way should the dashboard get it? (a) Recommended: Convex reads `team.json` once a week with a GitHub token that can only read this one repo (one more setup step for you: create a fine-grained token, read-only, this repo only). (b) The new command sends `team.json` to the dashboard each time you run it (no extra token, but the list only updates when you run the command). (c) Make the repo public.
- NEEDS ANSWER 2 (Bryl's default if not answered: yes): The new command pulls approved finds with a dashboard link and a personal token kept in your shell settings (`NOXA_DASHBOARD_URL`, `NOXA_DASHBOARD_TOKEN`), not in a `.env` file, because the plugin's privacy guard blocks `.env` files. Is that OK?
- Default calls (no answer needed, change them on the plan page if you want): command name `/noxadevteam:tech-updates`; it never edits vendored skills; it marks finds as "drafted" in the dashboard after making the branch; release as `1.38.0`.
