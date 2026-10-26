---
name: noxa-memory
description: "Durable, cross-run project memory for Noxa's Dev Team. Maintains .noxa/memory/codebase-map.md (stack, structure, reusable artifacts, design tokens, critical flows, conventions) and an append-only .noxa/memory/decisions.md log, so the team stops re-learning the repo from scratch every run. Invoke at the START of any pipeline (read), and at the END (refresh). Standalone: Skill(\"noxa-memory\") with mode=init to bootstrap."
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

Both are tracked in git (only `.noxa/*/artifacts/` is ignored), so the map travels with
the repo and the whole team — and the human — reads the same memory.

## Modes

Invoke with `mode`:

### `read` (default — START of every pipeline)
1. If `.noxa/memory/codebase-map.md` exists → read it. It is your fast-start context;
   trust it over re-scanning, but spot-check anything you're about to depend on.
2. If it does **not** exist → run `init` first (a missing map must never be silently skipped).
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
