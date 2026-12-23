---
name: noxa-memory
description: "Durable, cross-run project memory for Noxa's Dev Team. Maintains .noxa/memory/codebase-map.md (stack, structure, reusable artifacts, design tokens, critical flows, conventions), .noxa/memory/design-system.md (the exact look: component sizes, depth style, spacing, dated design choices) and an append-only .noxa/memory/decisions.md log, so the team stops re-learning the repo from scratch every run. Invoke at the START of any pipeline (read), and at the END (refresh). Standalone: Skill(\"noxa-memory\") with mode=init to bootstrap."
---

# Noxa Memory

The team's long-term memory of **this** repository. Without it, every `/noxa-build`,
`/noxa-extend`, and `/noxa-verify` run re-discovers the stack, the reusable components,
and the critical flows from zero. With it, that knowledge is written once and **refreshed**
across runs — it compounds.

This is repo-level and durable. It is distinct from the per-feature `.noxa/<slug>/`
artifacts, which are scoped to a single run.

## Files

- `.noxa/memory/codebase-map.md` — the living map of the repo (committed, shareable).
- `.noxa/memory/decisions.md` — append-only log of notable architectural/scope decisions
  the team made, one entry per run (committed). This is the part that compounds.

- `.noxa/memory/design-system.md` — the exact look of the product: component sizes, depth style,
  spacing, and dated design choices (committed). Only for projects with screens. See "The design
  memory" below.

All are tracked in git (only `.noxa/*/artifacts/` is ignored), so the map travels with
the repo and the whole team — and the human — reads the same memory.

## Modes

Invoke with `mode`:

### `read` (default — START of every pipeline)
1. If `.noxa/memory/codebase-map.md` exists → read it. It is your fast-start context;
   trust it over re-scanning, but spot-check anything you're about to depend on.
2. If it does **not** exist → run `init` first (a missing map must never be silently skipped).
   If `design-system.md` exists, its path goes to Gemini and Jazelei. If it is missing and the
   project already has screens, write it now from the code (`init` step for the design memory).
3. Return the map's **Critical flows** section to the caller as `regression_flows` when the
   caller is `/noxa-extend` or the verify loop needs them.

### `init` (first time, or when map is missing)
Scan the repo and write `.noxa/memory/codebase-map.md` with **real, cited content** — no
"TBD", no placeholders. Required sections:

| Section | What goes in it |
|---|---|
| **Stack & versions** | Languages, framework(s), package manager, key libs with versions (from `package.json`/lockfile). |
| **Repo structure** | Top-level dirs and what each holds. Entry points. Import aliases. |
| **Reusable artifacts** | Components, hooks, utilities, API clients worth reusing — each with its path. This is what `code-reuse-auditor` searches; seed it well. |
| **Design tokens / theme** | Color/spacing/typography tokens, theme files, UI primitive location. |
| **Critical flows** | Existing user journeys that must keep working. Each as `name: entry-route` (e.g. `login: /auth/sign-in`). Feeds `regression_flows`. |
| **Conventions** | Naming, file organization, state patterns, error handling, test layout. |
| **Env & config** | Required env vars (names only — never values), config files, feature flags. |
| **Growth stage** | Stage (`growth-plan`), the date it was set, and the reason (users, busiest moment). Later runs build to it; a change is logged in `decisions.md`. |
| **Protected files** | Files/areas that must not be touched without explicit approval. |

Start the file with a header line: `<!-- noxa-memory: generated <git-rev> -->` using the
current `git rev-parse --short HEAD` so refreshes know the baseline.

For a project that already has screens, also write `design-system.md`: read the real components and
theme files and record what is there. Where the code disagrees with itself (three button heights),
record the most used value and list the others under "Drift", never as a second standard. A new
project gets the file at its first `refresh`.

### `refresh` (END of every pipeline, after Verify is GREEN)
1. Read the existing map and its baseline rev from the header.
2. `git diff --stat <baseline>..HEAD` (or the run's touched files) to find what changed.
3. Update **only the affected sections** — add new reusable components, new flows, new env
   vars, changed conventions. Do not rewrite untouched sections.
4. Update the header rev to the new `HEAD`.
5. Append one **ADR-formatted** entry to `.noxa/memory/decisions.md`:
   ```
   ## ADR-<NNN> — <title>   (<YYYY-MM-DD>, <slug>)
   - **Context:** <what forced a decision this run>
   - **Decision:** <the architectural/scope decision made>
   - **Consequences:** <trade-off / what it affects>
   ```
   `<NNN>` is the next sequential number (zero-padded, e.g. `001`). Keep entries short. This is the
   in-repo **source of truth** for architectural decisions (Phase 4 persistence); Diwa logs the run's
   *learning* to the Obsidian vault separately (the vault is the learnings home; the repo is the
   decisions home).

6. **When the run built or changed screens,** update `design-system.md` from the **built code**, not
   from the mockup: new components with their sizes, changed values, and one dated row per design
   choice. Leave untouched rows alone.

## The design memory: `design-system.md`

Tokens say which colours and spaces exist. This file says how the product's parts use them, so a
screen built next month matches the ones built today. Keep these headings exactly; other agents read
them:

```
# Design system: <product>
<!-- noxa-memory: design, from <git-rev>, <YYYY-MM-DD> -->
## Feel
<who uses it, the feeling in the user's words, the one signature detail>
## Foundations
Spacing base: <4px> · Radius: <small 6px, card 10px, dialog 14px> · Type sizes: <list>
Tokens live in: <path>
## Depth
<one: borders only | soft shadows | layered shadows>, because <reason>
## Density
<row height, control height, card padding, in px, and why they suit these users>
## Components
| Component | File | Size | Padding | Radius | Text | Notes |
|---|---|---|---|---|---|---|
| Button, primary | <path> | 36px high | 0 16px | 6px | 14px / 500 | one per view |
## Choices
| Date | Choice | Why | Run |
|---|---|---|---|
## Drift
<places in the code that do not match yet, with paths, or "none">
```

- **Real values only,** read from the code or the rendered page. No "TBD", no value nobody uses.
- Record a component once it is used twice or is clearly a base part (button, input, card, table
  row, dialog). A one-off is not a pattern.
- **Order when sources disagree:** the user's words in this run, then `look.md` (new fonts and
  colours the user picked), then this file, then a skill's general advice.
- A deliberate change to a recorded value updates every place that uses it, or lists the rest under
  Drift, and adds a row to Choices. A silent difference is a bug (`gemini.md` Mode C).
- It is not a `DESIGN.md`. If the project has its own, that file wins and this one links to it
  instead of repeating it.

## How the pipelines use it

- **`/noxa-build`** — `read` at STEP 0 (fast context for planning + reuse). `refresh` after
  the Verify & Fix loop goes GREEN.
- **`/noxa-extend`** — `read` instead of mapping from scratch; the durable map IS the
  codebase map. Only delta-scan what the map doesn't yet cover. `refresh` at the end.
- **`/noxa-verify`** — `read` to ground the "expected behavior" brief and to source
  `regression_flows`. `refresh` is optional (verify may not change much).

## Boundaries
- Never write secret **values** into the map — env var **names** only.
- The map is a routing/summary doc, not a copy of the codebase. If a section grows past
  ~400 lines, split the detail into `.noxa/memory/<topic>.md` and link it from the map.
- If the map's baseline rev is far behind `HEAD` (e.g. >50 commits), prefer a full `init`
  over a delta `refresh` — the delta would miss too much.

The design memory is adapted from Damola Akinleye's
[interface-design](https://github.com/Dammyjay93/interface-design) (MIT); see
`design-system-and-handoff`'s NOTICE.md.
