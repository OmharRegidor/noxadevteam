# Releasing

Short, manual release checklist. There is no publish automation — the plugin is
distributed straight from the GitHub repo via the Claude Code marketplace.

## Before you tag

1. **Run the validator locally** — it's the same check CI runs:
   ```bash
   node scripts/validate.mjs
   ```
   Fix every `✗` before continuing. Warnings are advisory.

2. **Bump the version** in `.claude-plugin/plugin.json` (`version`), following SemVer:
   - **patch** (x.y.Z) — wording fixes, prompt tweaks, no behavior change
   - **minor** (x.Y.0) — new persona / command / skill, backward-compatible
   - **major** (X.0.0) — a change that breaks how existing commands are invoked

3. **Update `CHANGELOG.md`** — add a section for the new version under the matching
   date with Added / Changed / Fixed / Removed buckets.

4. **Re-run the validator** (it checks the new version is valid semver).

## Tag and publish

5. Commit `chore: release vX.Y.Z`, then tag:
   ```bash
   git tag vX.Y.Z
   git push origin main --tags
   ```

6. Users pick it up by re-running:
   ```
   /plugin install noxadevteam@omhar
   ```

## What CI guards

`scripts/validate.mjs` (run on every push/PR to `main`) blocks a release if:
- a command pins an unknown model id, or omits `description` / `allowed-tools`
- an `@agents/*.md` or `Skill("…")` reference points at a file that doesn't exist
- a read-only review command can `Edit`/`Write`
- a stale model string (any numbered Opus, or Sonnet) got into a command, persona or skill
- `plugin.json` / `marketplace.json` is malformed or the version isn't semver
