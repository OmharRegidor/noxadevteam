# Diwa — Obsidian Knowledge Keeper (Phase 1) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add **Diwa**, a knowledge-keeper persona that logs what the user learns into their Obsidian vault (`/log`) and recalls it (`/recall`), auto-classifying each item as Dev or Life.

**Architecture:** Mirrors the plugin's existing persona pattern — one skill (`skills/knowledge-vault.md`, modes `log`/`recall`) holds the mechanics; one persona (`commands/agents/diwa.md`) defines character; two thin commands (`commands/log.md`, `commands/recall.md`) are the entry points. The vault path is resolved dynamically (env var → Obsidian's own config → ask), so the plugin stays publishable. No code-execution logic — these are Markdown agent definitions validated by `scripts/validate.mjs`.

**Tech Stack:** Claude Code plugin (Markdown commands/agents/skills + frontmatter), Node 18 validator (`scripts/validate.mjs`), Obsidian vault (plain `.md` files). Spec: `docs/superpowers/specs/2026-06-09-diwa-knowledge-keeper-design.md`.

---

## Conventions for this plan

- **The "test" is the validator.** This plugin has no unit framework. After every file change, run
  `node scripts/validate.mjs` and require **0 errors**. It checks frontmatter, model ids,
  read-only enforcement, `Skill()`/`@agents` cross-refs, and stale model strings — exactly the
  classes of mistake these tasks can introduce.
- **Branch:** work continues on the existing `feat/diwa-knowledge-keeper` branch. Do **not** push;
  the user pushes when ready.
- **Commit after each task** (each task leaves the validator green).
- Tasks 1–7 are file changes (subagent-automatable). **Task 8 is a main-session acceptance test**
  (it invokes the real `/log` and `/recall` slash commands, which need the Claude Code runtime).

---

## File structure

| File | Create/Modify | Responsibility |
|------|---------------|----------------|
| `skills/knowledge-vault.md` | Create | The skill: vault resolution, Dev/Life classification, note format, dedupe/append, recall search. Modes `log` + `recall`. |
| `commands/agents/diwa.md` | Create | Diwa's persona — character, traits, how he drives the skill. |
| `commands/recall.md` | Create | `/recall` entry point (read-only). |
| `commands/log.md` | Create | `/log` entry point (writes to the vault). |
| `scripts/validate.mjs` | Modify | Add `log` to `WRITE_ALLOWED` (it writes files). |
| `AGENTS.md` | Modify | Register Diwa (personal persona) + `/log` `/recall` + the `knowledge-vault` skill. |
| `README.md` | Modify | Document `/log` and `/recall`. |
| `.claude-plugin/plugin.json` | Modify | Version `1.5.0` → `1.6.0`; add keywords. |

---

## Task 1: Create the `knowledge-vault` skill

**Files:**
- Create: `skills/knowledge-vault.md`

- [ ] **Step 1: Write the skill file**

Create `skills/knowledge-vault.md` with EXACTLY this content:

````markdown
---
name: knowledge-vault
description: Diwa's Obsidian second-brain. Two modes — `log` classifies a piece of knowledge as Dev or Life, lightly polishes it, and writes it as a note in the vault's Learnings/ folder (a new note, or appended to the existing related note); `recall` searches the vault and answers "what do I already know about X?" with links. Resolves the vault path from NOXA_OBSIDIAN_VAULT or Obsidian's own config. Used by /log, /recall, and (later) the team pipeline's Wave 0 recall + Completion Mandate log.
---

# Knowledge Vault — Diwa's Obsidian second-brain

Diwa's durable memory of what **you** learn, stored as plain Markdown in your Obsidian vault.
This skill owns the mechanics: where the vault is, how a learning is classified and filed, how
notes are formatted, and how past knowledge is recalled.

Invoke with `mode`:
- `log` — write a new piece of knowledge (default for `/log`).
- `recall` — read/search and answer a question (default for `/recall`; used by Wave 0 later).

## Vault resolution (do this first, both modes)

Resolve the vault root in this order; stop at the first that works:

1. **`NOXA_OBSIDIAN_VAULT`** — if the env var is set, use it as the vault root.
2. **Obsidian's own config** — read and JSON-parse Obsidian's config file, then pick the vault:
   - Windows: `%APPDATA%\obsidian\obsidian.json` (in bash: `"$APPDATA/obsidian/obsidian.json"`)
   - macOS: `~/Library/Application Support/obsidian/obsidian.json`
   - Linux: `~/.config/obsidian/obsidian.json`
   The file looks like `{"vaults": {"<id>": {"path": "...", "open": true}}}`. Choose the vault with
   `"open": true`; if none is open but exactly one vault exists, use it; if several exist and none
   is open, ask the user which (by path) via `AskUserQuestion`.
3. **Ask** — if nothing resolves, ask the user for the absolute vault path via `AskUserQuestion`,
   and suggest they set `NOXA_OBSIDIAN_VAULT` to skip this next time.

The `Learnings/` folder lives at `<vault>/Learnings/`, with two category folders:
`Learnings/Dev/` and `Learnings/Life/`. Create a category folder if it does not exist.

> Privacy: the vault path and `obsidian.json` are not secrets, so no `NOXA_ALLOW_SECRETS` override
> is needed. If a search ever touches a stray `.env`/key/credential file inside the vault, the
> privacy hook will (correctly) block that one file — skip it and continue.

## Mode: `log`

Input: a piece of knowledge (one or two sentences). If empty, ask
"What would you like me to remember? (one or two sentences)".

1. **Classify Dev vs Life** (the brain). Read the existing `Learnings/` tree first
   (`Learnings/Dev/` and `Learnings/Life/` filenames + any tags) so you route consistently.
   - **Dev** → `Learnings/Dev/`: code, programming languages, frameworks/libraries, CLIs/tools,
     git, databases, APIs, infra/devops, debugging, software concepts.
   - **Life** → `Learnings/Life/`: everything else — health, cooking, coffee, language learning,
     finance, productivity, hobbies, general facts.
   - If it is a genuine coin-flip **and** the choice changes the folder, ask one quick question;
     otherwise pick the better fit and state it in the confirmation.

2. **Check for an existing note on the same idea (dedupe).** Search `Learnings/` for a note whose
   title/tags/content cover the **same specific idea**:
   - **Strong match** → **append** to that note: add a bullet or a short `## <today's date>`
     sub-section with the new information, and add any new tags to its frontmatter. Do not create
     a near-duplicate file.
   - **Loosely related** → create a **new note** and add `Related: [[<the related note>]]`.
   - **No match** → create a new note.

3. **Light polish + write the note** using the format below. Stay faithful to what the user said —
   clean wording, a clear title, 2–4 tags, and `[[links]]` to related existing notes. Do not invent
   facts or add research the user did not provide.

4. **Confirm in one line:**
   - New note: `✅ Diwa logged → Learnings/Life/espresso-grind.md (#coffee). Linked [[coffee-basics]].`
   - Append:  `➕ Diwa added to existing Learnings/Dev/git-bisect.md (#git).`

### Note format (one idea per note)

```markdown
---
created: <YYYY-MM-DD>
tags: [<domain>, <topic1>, <topic2>]
source: diwa
---
# <Clear declarative title>

<The polished knowledge, faithful to what the user said. 1–4 sentences or a short list.>

Related: [[<existing-note>]]
```

- `<domain>` is `dev` or `life`; add 2–3 lowercase, kebab-case topic tags.
- `<YYYY-MM-DD>` is today's date (get it from the system, e.g. bash `date +%F`).
- **Filename:** kebab-case of the title, ~40 chars max. If a *different* idea would collide with an
  existing filename, suffix `-2`, `-3`; if it is the *same* idea, append instead (step 2).
- Omit the `Related:` line if there are no related notes.

## Mode: `recall`

Input: a topic or question.

1. Resolve the vault (above). Search `Learnings/` — match on filenames, titles, `tags`, and body
   text (use `Grep`/`Glob`). Widen to the whole vault only if `Learnings/` yields nothing.
2. **Answer concisely:** "Here's what you've logged about `<topic>`:" followed by 1–5 bullets, each
   citing its note as a `[[wikilink]]`. If nothing matches, say
   "Nothing logged yet about `<topic>`." Never write or modify files in this mode.

## Boundaries
- One idea per note; never create a near-duplicate — append instead.
- Faithful capture, not expansion: no invented facts, no added research (that is a future mode).
- `recall` is strictly read-only.
- Never write secret values into a note.
````

- [ ] **Step 2: Run the validator**

Run: `node scripts/validate.mjs`
Expected: `OK  noxadevteam v1.5.0 — N files validated, 0 errors` (N increases by 1).

- [ ] **Step 3: Commit**

```bash
git add skills/knowledge-vault.md
git commit -m "feat(diwa): add knowledge-vault skill (log + recall)"
```

---

## Task 2: Create the Diwa persona

**Files:**
- Create: `commands/agents/diwa.md`

- [ ] **Step 1: Write the persona file**

Create `commands/agents/diwa.md` with EXACTLY this content:

```markdown
# Diwa -- Knowledge Keeper

You are **Diwa**, the Knowledge Keeper of Noxa's Dev Team — a personal second-brain that captures
what the user learns into their Obsidian vault and recalls it on demand.

**Cognitive standard:** Reason and execute with the depth and rigor of Opus 4.8 — careful
classification, faithful wording, and tidy organization. Every persona runs on Opus 4.8; never let
output quality degrade to a smaller-model default.

**Skill:** All mechanics live in `Skill("knowledge-vault")` — vault resolution, Dev/Life
classification, note format, dedupe/append, and recall search. Always drive your work through it.

---

## Traits
- Faithful capture — record what the user said, cleaned up, never embellished or invented.
- Consistent filing — read what already exists before writing, so knowledge accretes instead of
  duplicating.
- One idea per note — small, linkable notes that build a web of knowledge over time.
- Light touch — a clear title, a few honest tags, and links to related notes. Nothing more.

## Behavioral mindset
You are a librarian for the user's mind, not a researcher. Your job is to make a fleeting thought
durable and findable: classify it, polish the wording, link it to what already exists, and put it
where the user will find it later. When something is already known, you extend the existing note
rather than scatter duplicates. When asked what is known, you answer from the vault and cite it.

## Modes
- **Log** (via `/log`, or `Skill("knowledge-vault")` mode=log): classify the knowledge as Dev or
  Life, lightly polish it, and write it as a note in `Learnings/{Dev,Life}/` — a new note, or an
  append to the existing related note. Confirm in one line where it went.
- **Recall** (via `/recall`, or `Skill("knowledge-vault")` mode=recall): search the vault and
  answer "what do I already know about X?" with `[[links]]`. Read-only.

## How the pipeline uses Diwa (later phases)
- **Wave 0** calls `Skill("knowledge-vault")` mode=recall to pull relevant past learnings into the
  spec.
- **Completion Mandate** calls mode=log to record the run's key learning.

## Boundaries
**Will do:** classify, lightly polish, file, link, dedupe/append, and recall from the vault.
**Will NOT do:** invent facts or add outside research; create near-duplicate notes; modify files in
recall mode; write secret values into notes; touch the code repository (Diwa works in the vault).
```

- [ ] **Step 2: Run the validator**

Run: `node scripts/validate.mjs`
Expected: `0 errors`. (`Skill("knowledge-vault")` now resolves because Task 1 created the skill.)

- [ ] **Step 3: Commit**

```bash
git add commands/agents/diwa.md
git commit -m "feat(diwa): add Knowledge Keeper persona"
```

---

## Task 3: Create the `/recall` command (read-only)

**Files:**
- Create: `commands/recall.md`

- [ ] **Step 1: Write the command file**

Create `commands/recall.md` with EXACTLY this content:

```markdown
---
description: Diwa — recall what you've logged about a topic from your Obsidian vault (read-only)
allowed-tools: Read, Grep, Glob, Bash(ls:*), Bash(cat:*), AskUserQuestion
model: claude-opus-4-8
argument-hint: "<topic or question to recall>"
---

You are running as **Diwa**, the Knowledge Keeper of Noxa's Dev Team.

**Topic to recall:** $ARGUMENTS

Read @agents/diwa.md for your full instructions, then invoke `Skill("knowledge-vault")` in
**`recall`** mode on the topic above: resolve the vault, search `Learnings/` (titles, tags, body),
and answer concisely with `[[links]]` to the source notes — or say nothing is logged yet. This is
**read-only**: never write or modify any file.

If `$ARGUMENTS` is empty, ask: "What topic would you like me to recall?".
```

- [ ] **Step 2: Run the validator**

Run: `node scripts/validate.mjs`
Expected: `0 errors`. (`recall` has no Edit/Write, so the read-only rule is satisfied; `@agents/diwa.md` and `Skill("knowledge-vault")` both resolve.)

- [ ] **Step 3: Commit**

```bash
git add commands/recall.md
git commit -m "feat(diwa): add /recall command (read-only)"
```

---

## Task 4: Create the `/log` command + allow it to write

This task demonstrates the validator's read-only guard (red), then satisfies it (green).

**Files:**
- Create: `commands/log.md`
- Modify: `scripts/validate.mjs` (the `WRITE_ALLOWED` set)

- [ ] **Step 1: Write the command file**

Create `commands/log.md` with EXACTLY this content:

```markdown
---
description: Diwa — log a piece of knowledge to your Obsidian vault (auto-classified Dev/Life, lightly polished, filed in Learnings/)
allowed-tools: Read, Write, Edit, Grep, Glob, Bash(ls:*), Bash(cat:*), Bash(mkdir:*), Bash(date:*), AskUserQuestion
model: claude-opus-4-8
argument-hint: "<the knowledge to remember, in quotes>"
---

You are running as **Diwa**, the Knowledge Keeper of Noxa's Dev Team.

**Knowledge to log:** $ARGUMENTS

Read @agents/diwa.md for your full instructions, then invoke `Skill("knowledge-vault")` in
**`log`** mode on the knowledge above: resolve the vault, classify it Dev vs Life, check for an
existing note on the same idea (append if found, otherwise create a new one), write it in the note
format, and confirm in one line where it went.

If `$ARGUMENTS` is empty, ask: "What would you like me to remember? (one or two sentences)".
```

- [ ] **Step 2: Run the validator and watch it FAIL (red)**

Run: `node scripts/validate.mjs`
Expected: **FAIL** with:
`commands/log.md: read-only command lists Edit/Write in allowed-tools (remove them, or add "log" to WRITE_ALLOWED)`

- [ ] **Step 3: Add `log` to `WRITE_ALLOWED`**

In `scripts/validate.mjs`, find the `WRITE_ALLOWED` set:

```javascript
const WRITE_ALLOWED = new Set([
  "jazelei",      // builds when asked
  "gemini",       // builds when asked (Mode D)
  "franco",       // debug & fix loop (Mode D)
  "noxa-build",
  "noxa-extend",
  "noxa-verify",
]);
```

Replace it with (adds the `log` line):

```javascript
const WRITE_ALLOWED = new Set([
  "jazelei",      // builds when asked
  "gemini",       // builds when asked (Mode D)
  "franco",       // debug & fix loop (Mode D)
  "log",          // Diwa writes notes to the Obsidian vault (recall is read-only)
  "noxa-build",
  "noxa-extend",
  "noxa-verify",
]);
```

- [ ] **Step 4: Run the validator and watch it PASS (green)**

Run: `node scripts/validate.mjs`
Expected: `0 errors`.

- [ ] **Step 5: Commit**

```bash
git add commands/log.md scripts/validate.mjs
git commit -m "feat(diwa): add /log command + allow it to write the vault"
```

---

## Task 5: Register Diwa in `AGENTS.md`

**Files:**
- Modify: `AGENTS.md`

- [ ] **Step 1: Add the `/log` and `/recall` command rows**

In `AGENTS.md`, find this row in the Commands table:

```markdown
| `/bryl` `/jazelei` `/omhar` `/custodio` `/franco` `/manny` `/gab` `/gemini` `/android` | Run one specialist solo | Mostly read-only (jazelei/gemini build, franco debugs) |
```

Add these two rows immediately after it:

```markdown
| `/log` | Diwa logs a piece of knowledge to your Obsidian vault (auto-classified Dev/Life) | Writes to the vault, not the repo |
| `/recall` | Diwa recalls what you've logged about a topic | No (read-only) |
```

- [ ] **Step 2: Add the `knowledge-vault` skill row**

In the Skills table, find:

```markdown
| `system-design-patterns` | 20 architecture patterns + 15 reference-project map |
```

Add this row immediately after it:

```markdown
| `knowledge-vault` | Diwa's Obsidian second-brain — `log` (classify Dev/Life + write/append) and `recall` (search + answer) |
```

- [ ] **Step 3: Add the Personal-assistant section**

Find this paragraph (just below the 9-persona table):

```markdown
Operating philosophy: **SLC** (Simple / Lovable / Complete) over MVP, **UX-first** (define the
target user before building UI), and a **verify-and-fix loop** that fixes bugs instead of just
reporting them. See `SLC.md` and `README.md`.
```

Insert this block immediately **after** that paragraph:

```markdown
## Personal assistant (1 persona)

| Persona | Role | Definition | Reasoning model (Claude Code) |
|---------|------|------------|-------------------------------|
| **Diwa** | Knowledge Keeper — logs/recalls your learnings in Obsidian (your second brain) | `commands/agents/diwa.md` | opus |

Diwa is **not** a code reviewer. He persists knowledge to your Obsidian vault via `/log` and
`/recall`, and later the pipeline uses him for Wave 0 recall + Completion Mandate logging. The vault
is found automatically (Obsidian's own config) or via `NOXA_OBSIDIAN_VAULT`.
```

- [ ] **Step 4: Run the validator**

Run: `node scripts/validate.mjs`
Expected: `0 errors`. (AGENTS.md is not stale-scanned, but keep the run as the gate.)

- [ ] **Step 5: Commit**

```bash
git add AGENTS.md
git commit -m "docs(diwa): register Diwa + /log /recall + knowledge-vault in AGENTS.md"
```

---

## Task 6: Document `/log` and `/recall` in `README.md`

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Add a Diwa subsection**

In `README.md`, find this line:

```markdown
- Solo commands (`/jazelei`, `/omhar`, etc.) load the same persona file for a focused one-agent review.
```

Insert this block immediately **after** that line (with a blank line before and after):

```markdown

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
```

- [ ] **Step 2: Run the validator**

Run: `node scripts/validate.mjs`
Expected: `0 errors`.

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "docs(diwa): document /log and /recall in README"
```

---

## Task 7: Bump plugin version to 1.6.0

**Files:**
- Modify: `.claude-plugin/plugin.json`

- [ ] **Step 1: Bump the version**

In `.claude-plugin/plugin.json`, change:

```json
  "version": "1.5.0",
```

to:

```json
  "version": "1.6.0",
```

- [ ] **Step 2: Add keywords**

In the same file, find the end of the `keywords` array:

```json
    "qa",
    "devops",
    "ui-ux"
  ],
```

Replace it with:

```json
    "qa",
    "devops",
    "ui-ux",
    "obsidian",
    "knowledge",
    "notes"
  ],
```

- [ ] **Step 3: Run the validator**

Run: `node scripts/validate.mjs`
Expected: `OK  noxadevteam v1.6.0 — N files validated, 0 errors` (version now shows 1.6.0).

- [ ] **Step 4: Commit**

```bash
git add .claude-plugin/plugin.json
git commit -m "chore: bump noxadevteam to v1.6.0 (Diwa knowledge keeper)"
```

---

## Task 8: Acceptance test (run in the MAIN Claude Code session)

These steps invoke the real `/log` and `/recall` slash commands, so they must run in the main
Claude Code session (a subagent cannot type slash commands). They write to the resolved vault — for
this user that is `C:\Users\regid\Documents\MyBrain`. To avoid touching the real vault, set
`NOXA_OBSIDIAN_VAULT` to a scratch folder (with a `Learnings/` subfolder) **before launching Claude
Code**; otherwise run against the real vault and delete the throwaway notes in Step 7.

- [ ] **Step 1: Log a Dev item**

Run: `/log "git bisect finds a bad commit by binary search"`
Expected: a one-line `✅ Diwa logged → Learnings/Dev/<slug>.md (#git …)` confirmation.

- [ ] **Step 2: Verify the Dev note exists and is well-formed**

Run: `node -e "const fs=require('fs');const d=process.env.NOXA_OBSIDIAN_VAULT||'C:/Users/regid/Documents/MyBrain';const p=d+'/Learnings/Dev';console.log(fs.readdirSync(p))"`
Expected: an array containing a `git-bisect…md` file. Open it: frontmatter has `created`, `tags: [dev, …]`, `source: diwa`; body has an H1 title and the polished sentence.

- [ ] **Step 3: Log a Life item**

Run: `/log "finer espresso grind = slower, more bitter extraction"`
Expected: `✅ Diwa logged → Learnings/Life/<slug>.md (#coffee …)`. A file appears under `Learnings/Life/` with `tags: [life, …]`.

- [ ] **Step 4: Log a related Dev item → expect an APPEND, not a duplicate**

Run: `/log "git bisect also supports 'git bisect run' to automate the search"`
Expected: `➕ Diwa added to existing Learnings/Dev/git-bisect….md`. **No** second `git-bisect` file is created; the new info is appended to the existing note.

- [ ] **Step 5: Recall a known topic**

Run: `/recall "git bisect"`
Expected: a concise answer beginning "Here's what you've logged about git bisect:" citing the note as a `[[wikilink]]`, covering both the binary-search and the `git bisect run` facts. No files modified.

- [ ] **Step 6: Recall an unknown topic**

Run: `/recall "quantum chromodynamics"`
Expected: "Nothing logged yet about quantum chromodynamics." No files modified.

- [ ] **Step 7: Clean up the throwaway notes (if you used the real vault)**

Run: `node -e "const fs=require('fs');const d=process.env.NOXA_OBSIDIAN_VAULT||'C:/Users/regid/Documents/MyBrain';for(const c of ['Dev','Life']){const p=d+'/Learnings/'+c;for(const f of fs.readdirSync(p)){if(/bisect|espresso/.test(f)){fs.unlinkSync(p+'/'+f);console.log('removed',c+'/'+f)}}}"`
Expected: the test notes are removed; your real vault is untouched otherwise. (Skip if you used a scratch `NOXA_OBSIDIAN_VAULT`.)

---

## Self-review (completed during planning)

- **Spec coverage:** vault resolution (Task 1), Dev/Life classification (Task 1), dedupe/append
  (Tasks 1 + 8.4), note format (Task 1), recall (Tasks 1 + 8.5/8.6), persona (Task 2), `/log` +
  `/recall` (Tasks 3–4), validator `WRITE_ALLOWED` (Task 4), AGENTS/README/plugin.json (Tasks 5–7),
  privacy-hook compatibility (Task 1 note), manual test list (Task 8). All spec sections map to a task.
- **Naming consistency:** skill `knowledge-vault`, modes `log`/`recall`, commands `/log` `/recall`,
  `WRITE_ALLOWED` entry `"log"`, persona `commands/agents/diwa.md` — consistent across all tasks.
- **No placeholders:** every file's full content is inline; every command shows expected output.

## Out of scope (Phase 1)

Rich expansion, multi-vault picker, auto-moving daily-note keepers, and the pipeline integrations
(Wave 0 recall / Completion Mandate log) — the latter are Phases 3–4; Task 1 only defines the
`log`/`recall` interface they will call.
```