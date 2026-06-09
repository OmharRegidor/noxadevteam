# Diwa — Obsidian Knowledge Keeper (Phase 1)

**Status:** Design approved — ready for implementation plan.
**Date:** 2026-06-09
**Part of:** `2026-06-09-team-architecture-roadmap-design.md` (Phase 1, the dependency leaf).

Diwa is a new persona on Noxa's Dev Team: a personal **second-brain knowledge keeper** that
logs what you learn into your Obsidian vault and recalls it on demand. Standalone he runs via
`/log` and `/recall`; inside the team pipeline he is the **vault** node (Wave 0 recall feeds
specs; the Completion Mandate logs the run's key learning).

---

## 1. Goal & non-goals

**Goal (v1):**
- `/log "<knowledge>"` → Diwa classifies it (Dev vs Life), polishes it lightly, and files it as
  a note in the Obsidian vault — **creating a new note, or appending to the existing related
  note** if the topic is already known.
- `/recall "<topic>"` → Diwa searches the vault and answers "what do I already know about X?"
  with links to the source notes. Also callable by the pipeline via `Skill("knowledge-vault")`.

**Non-goals (v1):**
- Rich expansion (adding the agent's own research/context). Light polish only.
- Multi-vault picker UI, vault sync, or editing Obsidian config.
- Auto-moving daily-note "keepers" into `Learnings/` (stays the user's manual end-of-day habit).
- Building the Wave 0 / Mandate integrations themselves (Phases 3–4). Phase 1 only defines the
  **interface** they will call.

---

## 2. Components

Mirrors the plugin's existing architecture (persona + command + skill, all auto-discovered).

| File | Purpose |
|---|---|
| `skills/knowledge-vault.md` | **The skill.** Modes `log` and `recall`: vault resolution, Dev/Life classification, polish rules, note format, dedupe/append, recall search. |
| `commands/agents/diwa.md` | **The persona.** Diwa's character + how he uses the skill. Carries the Opus 4.8 "Cognitive standard" line like the rest of the team. |
| `commands/log.md` | **`/log`** — entry point that runs Diwa in `log` mode (writes). |
| `commands/recall.md` | **`/recall`** — thin entry point that runs Diwa in `recall` mode (read-only). |

**Integration changes:**
- `scripts/validate.mjs` — add `log` to `WRITE_ALLOWED` (it writes files). `recall` stays
  read-only (must NOT list Edit/Write). Diwa is a 10th persona; **do not** add him to
  `EXPECTED_PERSONAS` (that is the 9-member dev-squad count). Give Diwa a "Cognitive standard"
  line and a reference in `AGENTS.md` so the cross-ref checks stay clean.
- `AGENTS.md` — add a short **"Personal"** section registering Diwa + the `knowledge-vault` skill.
- `README.md` — document `/log` and `/recall`.
- `.claude-plugin/plugin.json` — bump version `1.5.0 → 1.6.0` (new feature) and optionally add
  keywords `obsidian`, `knowledge`, `notes`.

---

## 3. Vault resolution (portable — not hardcoded)

Diwa resolves the vault path in order, so the plugin stays publishable:

1. **`NOXA_OBSIDIAN_VAULT` env var** — explicit override; use it if set.
2. **Obsidian's own config** — read and parse `obsidian.json`, pick the vault with
   `"open": true`; if exactly one vault exists, use it; if several and none open, ask which.
   - Windows: `%APPDATA%\obsidian\obsidian.json`
   - macOS: `~/Library/Application Support/obsidian/obsidian.json`
   - Linux: `~/.config/obsidian/obsidian.json`
3. **Ask** — if nothing resolves, ask the user for the path and suggest setting
   `NOXA_OBSIDIAN_VAULT` for next time.

For this user it auto-resolves to `C:\Users\regid\Documents\MyBrain` with zero config.
**Privacy hook:** compatible — vault paths and `obsidian.json` are not secret paths, so no
`NOXA_ALLOW_SECRETS` override is needed; the hook still blocks any stray secret inside the vault,
which is correct.

---

## 4. The "brain" — classification & routing

Before writing, Diwa **reads the existing `Learnings/` tree** (folders + note titles/tags) so he
routes consistently instead of inventing buckets.

- **Dev** → `Learnings/Dev/`: code, languages, frameworks/libraries, CLIs/tools, git, databases,
  APIs, infra/devops, debugging, software concepts.
- **Life** → `Learnings/Life/`: everything else — health, cooking, coffee, language learning,
  finance, productivity, hobbies, general facts.
- **Ambiguous:** prefer a confident default and **state it** in the confirmation (frictionless).
  Ask **one** quick question only when it is a genuine coin-flip **and** changes the folder.
- Create `Learnings/Dev/` or `Learnings/Life/` if missing.

## 5. Dedupe / append rule

1. Recall-search `Learnings/` for a note on the **same specific idea** (title/tag/content match).
2. **Strong match** → **append** the new information to that note (a bullet or a short dated
   sub-section); add any new tags. Never create a near-duplicate.
3. **Loosely related** → create a **new note** and cross-link via `Related: [[…]]`.
4. **No match** → new note.

## 6. Note format (light polish, one idea per note)

```markdown
---
created: 2026-06-09
tags: [life, coffee, brewing]
source: diwa
---
# Finer espresso grind slows extraction

A finer grind increases surface area, so water flows slower and pulls more bitterness.
Coarser grind = faster flow, brighter cup.

Related: [[coffee-basics]]
```

- **Title:** a clear declarative sentence (not a fragment).
- **Filename:** kebab-case from the title, ~40 chars max. If a *different* idea would collide,
  suffix `-2`, `-3`; if the *same* idea, append instead (see §5).
- **`created`:** today's system date.
- **`tags`:** `[<domain>, <topic…>]` — domain is `dev`/`life`, plus 2–3 lowercase kebab topics.
- **Body:** faithful to what the user said, cleaned up; 1–4 sentences or a short list.
- **`Related:`** `[[wikilinks]]` to existing notes Diwa found while searching (omit if none).

## 7. Recall mode

- **Input:** a topic/question.
- **Search** `Learnings/` (filenames, titles, tags, content); may widen to the whole vault.
- **Output:** a concise synthesis — "Here's what you've logged about X" — with `[[links]]` to the
  source notes, or "Nothing logged yet about X." Read-only; never writes.
- **Consumers:** standalone `/recall`; pipeline Wave 0 via `Skill("knowledge-vault")` mode=recall.

## 8. UX / confirmation

- **`/log`** after writing → one line:
  - New note: `✅ Diwa logged → Learnings/Life/espresso-grind.md (#coffee). Linked [[coffee-basics]].`
  - Append:  `➕ Diwa added to existing Learnings/Dev/git.md (#git).`
- Ask-once only when: the vault can't be resolved, or classification is a true coin-flip that
  changes the folder.
- Empty `/log` arg → ask "What would you like me to remember? (one or two sentences)".

## 9. Error handling

| Case | Behavior |
|---|---|
| Vault not found | Fall through resolution chain; finally ask for the path + suggest `NOXA_OBSIDIAN_VAULT`. |
| `Learnings/` missing | Create `Learnings/Dev` or `Learnings/Life` as needed (Write creates parent dirs). |
| Classification coin-flip | Pick a default and state it; ask once only if it flips the folder. |
| Possible duplicate | Append to the existing note instead of creating a new file (§5). |
| Stray secret file in vault during recall | Privacy hook denies that one file (correct); recall continues over the rest. |

## 10. Testing (manual / behavioral)

This plugin has no unit framework (markdown agents + one validator). Verification is the
validator plus behavioral checks against the real vault:

1. `node scripts/validate.mjs` → **0 errors** (incl. `log` in `WRITE_ALLOWED`, `recall` read-only,
   `Skill("knowledge-vault")` resolves, no `\bsonnet\b`).
2. `/log "git bisect finds a bad commit by binary search"` → new note in `Learnings/Dev/`, `#git`.
3. `/log "finer espresso grind = slower, more bitter extraction"` → new note in `Learnings/Life/`.
4. `/log "git bisect also supports `git bisect run` for automation"` → **appended** to the
   existing git note, no duplicate.
5. `/recall "git bisect"` → returns the note with `[[link]]`.
6. `/recall "quantum chromodynamics"` → "Nothing logged yet."
7. Vault resolution: with `NOXA_OBSIDIAN_VAULT` set vs. unset (falls back to `obsidian.json`).

## 11. Forward interface (Phases 3–4 — defined here, built later)

- **Wave 0 (Phase 3):** `Skill("knowledge-vault")` mode=`recall` with the feature topic →
  relevant past learnings folded into the PRD/spec.
- **Completion Mandate (Phase 4):** `Skill("knowledge-vault")` mode=`log` with the run's key
  learning → recorded to `Learnings/Dev/` (and a decision to the ADR log).

These are not implemented in Phase 1; only the skill's `log`/`recall` contract is, so later
phases plug in without change.
