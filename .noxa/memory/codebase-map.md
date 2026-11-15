<!-- noxa-memory: generated af2d7f4 (refreshed 2026-11-15 for 1.38.0) -->
# Codebase map: noxadevteam

## Stack & versions
- A Claude Code plugin made of Markdown prompts. No app, no server, no package.json, no lockfile.
- Plugin manifest: `.claude-plugin/plugin.json` (name `noxadevteam`, version 1.38.0, MIT). Published as `noxadevteam@omhar` straight from GitHub main.
- Node only for tooling: `scripts/validate.mjs` (CI uses Node 20; local Node 24) and `hooks/privacy-block.cjs`.
- Python 3 scripts inside some skills (`skills/avoid-ai-tells/scripts/scan.py`, `skills/font-and-palette/scripts/*.py`).

## Repo structure
- `commands/*.md`: slash commands (`noxadevteam`, `noxa-build`, `noxa-extend`, `noxa-verify`, `plan`, one per persona, `log`, `recall`, `record`, `demo-video`, `zelix`).
- `commands/agents/*.md`: persona specs (bryl, jazelei, omhar, custodio, franco, manny, gab, gemini, android, diwa, zelix, zelix-add-skill catalog).
- `skills/<name>/SKILL.md`: 105 skills; some carry `scripts/`, `references/`, and `LICENSE.txt` + `NOTICE.md` when vendored.
- `hooks/hooks.json` + `hooks/privacy-block.cjs`: PreToolUse privacy guard.
- `scripts/validate.mjs`: structure validator (same as CI); also fails when `team.json` is out of date.
- `scripts/team-json.mjs`: builds `team.json` (agents, skills, groups, plugin version); `--check` verifies it.
- `scripts/tech-updates.mjs`: `pull | check-diff | mark` for `/tech-updates` (exit codes 0, 2, 3, 4, 5, 6).
- `tests/*.test.mjs`: plugin tests with Node's built-in runner (`node --test "tests/*.test.mjs"`).
- `team.json`: generated, committed; read weekly by the private dashboard repo `OmharRegidor/noxa-team-dashboard`.
- `.github/workflows/validate.yml`: runs the validator on push and PR to main.
- `docs/superpowers/{plans,research,specs}`: design docs.
- Root docs: README.md (skills tree), AGENTS.md (registry tables), CHANGELOG.md, RELEASING.md, SLC.md.

## Reusable artifacts
- `skills/tech-trial/SKILL.md` section 4: monthly, reviewed skill refresh (check release notes, draft old line / new line / source, user approves, bump version). Says it can run as a `/schedule` routine once the user agrees.
- `skills/goal-and-loop/SKILL.md`: when to use `/loop` and `/goal`.
- `skills/plan-page/template.html`: plain-words page template, published as a private claude.ai Artifact.
- `skills/plain-language-brief`: wording rules for anything the user reads.
- `scripts/validate.mjs`: `EXTERNAL_SKILLS` set, Skill("x") resolution, persona refs, model-string checks.

## Design tokens / theme
- None in the repo. Generated pages (plan page, mockups) carry their own CSS.

## Critical flows
- validate: `node scripts/validate.mjs` exits 0.
- plugin-install: `/plugin install noxadevteam@omhar` loads commands, agents and skills from main.
- pipelines: `/noxa-build`, `/noxa-extend`, `/noxa-verify`, `/noxadevteam` resolve every Skill() and persona file.
- privacy-guard: `hooks/privacy-block.cjs` keeps blocking reads of secret files.
- team-json: `node scripts/team-json.mjs --check` exits 0 (regenerate after any skill description, persona or version change).
- plugin-tests: `node --test "tests/*.test.mjs"` passes.
- tech-updates: `/noxadevteam:tech-updates` with `NOXA_DASHBOARD_URL` and `NOXA_DASHBOARD_TOKEN` set.

## Conventions
- New skill = minor bump in plugin.json + CHANGELOG section + README skills tree row + AGENTS.md row; run the validator before commit.
- Vendored skills: byte-identical, with LICENSE.txt and NOTICE.md (upstream commit, local modifications).
- Personas live in `commands/agents/`; Zelix-routed skills also go in `commands/agents/zelix-add-skill.md`.
- No em dashes in shipped client copy (not enforced in internal SKILL.md prose).
- Commits go straight to main, conventional style (`feat(scope): ...`).

## Env & config
- `NOXA_DASHBOARD_URL`, `NOXA_DASHBOARD_TOKEN` (shell variables for `/tech-updates`; never in a file the team reads).
- `NOXA_OBSIDIAN_VAULT` (Diwa vault path), `NOXA_ALLOW_SECRETS` (privacy guard override), `IMPECCABLE_BIN` (optional engine path).

## Growth stage
- Plugin: none (no server). The dashboard repo is Starter (one user), set 2026-11-15.

## Protected files
- `.claude-plugin/plugin.json` (version changes only through the release steps)
- `hooks/privacy-block.cjs`, `hooks/hooks.json`
- `scripts/validate.mjs` (extend only, never weaken)
- `.github/workflows/validate.yml`
- Vendored skill folders that hold a NOTICE.md (byte-identical to upstream)
