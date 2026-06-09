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
