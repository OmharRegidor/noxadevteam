---
name: verify-and-fix-loop
description: Closed-loop QA gate for Noxa's Dev Team (Wave 2 — judgment review). Detects bugs (runtime + visual + functional + security), triages them into a shared findings.json, dispatches the owning specialist to FIX them, then re-verifies — looping up to 3 rounds until the feature is GREEN or escalating with a precise report. Runs after the 9-Gate (nine-gate-quality) has passed the deterministic gates. Invoked by /noxa-build, /noxa-extend, /noxa-verify. This is the engine that makes the team "filter out bugs before the user sees them."
---

# Verify-and-Fix Loop

The connective tissue of Noxa's Dev Team. Instead of reviewing code and **halting**,
this loop **detects → triages → fixes → re-verifies** until the feature actually works.

## When to invoke

- `/noxa-build` STEP 4 / `/noxa-extend` STEP 6 — **Wave 2**, after the 9-Gate returned `PASS`.
- `/noxa-verify` — after the 9-Gate, against any existing feature, branch, or file set.
- Any time you need the team to *guarantee* a feature works before handing it to the user.

**Precondition:** this loop is **Wave 2 — judgment review.** It runs only after
`Skill("nine-gate-quality")` returned `PASS`, so deterministic build quality
(fmt/lint/tsc/unit/intg/build/e2e) is already green. The loop does not re-run those checks.

## Inputs the caller must provide

- `slug` — feature slug; artifacts live under `.noxa/<slug>/`.
- `target` — what to verify: changed files (`git diff --stat`), a branch, or a path set.
- `plan` — path to `.noxa/<slug>/plan.md` **if it exists** (gives expected behavior, user
  flow, test scenarios). If absent, the caller supplies a short "expected behavior" brief.
- `cap` — max rounds (default **3**).
- `regression_flows` *(optional)* — list of critical existing user flows that must continue
  to work after the new code lands. Each entry is a short name + entry route (e.g.
  `"login: /auth/sign-in"`). Sourced from `codebase-map.md` when invoked by `/noxa-extend`.
  If empty/omitted, the runtime lane runs only the new-feature flows (the default for
  `/noxa-build` and `/noxa-verify`).
- `ux_directive` *(optional)* — path to `.noxa/<slug>/inputs/ux-directive.md` (the target-user
  profile + journey + per-goal acceptance criteria, from `/noxa-build` Phase 0). When present,
  Franco adds a **Simplicity walk** (Mode E) to the functional lane and the gate requires zero
  open P0/P1 `clarity` findings. If omitted, the simplicity lane does not run.
- `mockup` *(optional)* — path to `.noxa/<slug>/mockup/index.html`, the look the user approved
  before the build (Gemini's Mode E). When present, the visual lane compares each built screen
  with its mockup screen, and an unplanned difference is a P1 `ui-visual` finding.
- `goals` *(optional)* — path to `.noxa/<slug>/goals.md`, the user's goals the plan approved.
  When present, Franco runs the **goal lane** (`goal-check`) and GREEN requires every goal done.

**No questions inside the loop.** The loop runs inside the build lock (`hands-off-build`): it
never calls `AskUserQuestion` and never waits for the user. Anything only the user can settle
goes into `verify-report.md` and the final report.

## Outputs

- `.noxa/<slug>/artifacts/findings.json` — the shared findings ledger (gitignored).
- `.noxa/<slug>/artifacts/screens/*.png` — runtime screenshots (gitignored).
- `.noxa/<slug>/verify-report.md` — final human-readable report (committed).
- A **verdict**: `GREEN` | `VETOED` | `KILLED` | `ESCALATE` | `BLOCKED`.
- Code fixes applied to the working tree (the loop edits; it does not commit).

---

## The `findings.json` ledger

This file is the single source of truth every lane reads and writes. Initialize it at the
start of round 1; update it every round.

```json
{
  "slug": "<slug>",
  "round": 1,
  "cap": 3,
  "verdict": "in_progress",
  "runtime_available": true,
  "findings": [
    {
      "id": "F-001",
      "source": "gemini-visual",
      "severity": "P1",
      "category": "ui-visual",
      "location": "src/components/Cart.tsx:42",
      "evidence": ".noxa/<slug>/artifacts/screens/cart-empty-375.png",
      "description": "Empty-cart message overflows container at 375px",
      "suggested_fix": "max-width + truncate; wrap in flex-col",
      "owner": "jazelei",
      "status": "open",
      "history": [{ "round": 1, "status": "open" }]
    }
  ]
}
```

Field rules:
- `source` — which lane found it: `static | runtime | gemini-visual | franco-qa | custodio-security`.
- `category` — `ui-visual | ui-interaction | functional | backend | security | static | regression | clarity | goal`.
- `severity` — `P0 | P1 | P2 | P3` (apply SLC escalation, see Triage).
- `owner` — `jazelei | omhar` (the only two specialists who edit code in the loop).
- `status` — `open | fixing | fixed | wontfix | reopened`.
- `history` — append `{round, status}` every round so escalation can show what was tried.
- `veto` *(optional)* — `true` when the security lane (Custodio) marks this finding as **ship-blocking governance**, not a normal auto-fix. Absent / `false` on ordinary findings.
- `veto_kind` *(optional)* — `"veto"` (must be fixed the safe way before ship) or `"kill"` (halt + re-plan). Only meaningful when `veto: true`. Set **only** by Custodio on a Hard Ship-Blocker — see `commands/agents/custodio.md`.
- `verdict` (ledger-level) — `in_progress` during rounds; on exit one of `green | vetoed | killed | escalate | blocked` (the returned verdict is the upper-cased form).

---

## The loop

Run rounds `1..cap`. Each round = VERIFY → TRIAGE → GATE → (FIX if needed).

```
ROUND N:
  ① VERIFY  — run lanes, append findings.json
  ② TRIAGE  — dedupe, severity (SLC), assign owner
  ③ GATE    — green? → exit GREEN. else → ④
  ④ FIX     — Jazelei ∥ Omhar fix-passes, update findings.json
  → next round
After cap rounds still not green → ESCALATE
```

### ① VERIFY — Wave 2: Independent Review (detection lanes)

**This detection pass is "Wave 2 — Independent Review."** The lanes already run independently
and in parallel; Wave 2 is a *label*, not a second review pass. The security lane (Custodio) may
additionally flag a finding for **veto/kill governance** — handled in ② TRIAGE.

Select lanes by what changed (reuse `/noxadevteam`'s relevance logic — don't run every
lane for every change). All lanes append to `findings.json`.

**Static/build quality is the 9-Gate's job (upstream).** The deterministic checks — fmt · lint ·
tsc · unit · intg · build · e2e — run in `Skill("nine-gate-quality")` BEFORE this loop, which is
entered only after the gate returns `PASS`. This loop runs the **judgment** lanes below.
(`dead-code-detector` + `file-size-guard` run at build post-write and again in the Completion Mandate.)

**Runtime lane** (the core new capability — see "Runtime protocol" below):
- The **orchestrator owns the dev-server lifecycle** (start once, tear down once) so
  parallel subagents don't fight over the port.
- The **in-browser driving happens inside the Gemini and Franco subagents** — their
  personas already declare Playwright MCP access (`mcp__playwright__*`, or `mcp__plugin_playwright_playwright__*` when installed as a plugin).
  They connect to the already-running URL; they do NOT start their own server.
- Each broken interaction / console error / failed request → a finding
  (`category: ui-interaction` or `functional`, `source: runtime` via Franco).

**Visual review lane — Gemini (model: opus):**
- Spawn Gemini with the running base URL + the routes/flows to inspect. Gemini uses
  Playwright MCP to navigate, resize to 320/768/1440/2560, screenshot each state into
  `.noxa/<slug>/artifacts/screens/`, then reviews the **rendered** UI (not source).
- Read `commands/agents/gemini.md`, Mode C (the visual lane). Each issue → a finding (`source: gemini-visual`,
  `category: ui-visual`) citing the screenshot in `evidence`.
- When `mockup` was passed, also give Gemini its path, so the lane compares each built screen with the
  approved mockup (Mode C step 4).
- When `.noxa/<slug>/look.md` exists, give Gemini its path too: the fonts and colours the user chose
  (Mode C step 5). Any other font or colour on screen is a P1 `ui-visual` finding.
- When `.noxa/memory/design-system.md` exists, give Gemini its path too (Mode C step 6): a component
  size, radius or depth that silently differs from the saved one is a P1 `ui-visual` finding.
- A design finding with no "who is hurt and how" is taste: Bryl drops it at triage
  (`design-system-and-handoff` section 12).

**Functional / QA lane — Franco (model: opus):**
- Spawn Franco with the running base URL + diff + plan scenarios. Franco uses Playwright
  MCP to drive interactions (click/fill/type), then captures `browser_console_messages` and
  `browser_network_requests`, and verifies each flow completes. Read `commands/agents/franco.md`.
- Franco drives **two test groups**:
  - **Group A — New feature flows** (always): from `plan.md` "User Flow" / "Test scenarios"
    and the changed components/routes. Failures → `category: ui-interaction|functional`.
  - **Group B — Regression flows** (only when `regression_flows` is non-empty): drive each
    entry through its happy path. Any console error, failed network request (4xx/5xx), or
    broken interaction → finding with `category: regression` and **severity P1 minimum**.
    A regression escalates above any same-evidence non-regression issue because it means
    we broke something users already trusted.
  - **Group C — Simplicity walk** (only when `ux_directive` is provided): Franco runs his
    **Mode E — Simplicity QA** — role-plays the target persona from `ux_directive` and
    task-walks the journey, scoring each step against the clarity rubric. Each confusion point
    → finding with `category: clarity`, `source: franco-qa`, severity by how badly it blocks
    the goal (blocking = P0/P1; non-blocking friction = P2/P3).

  - **Group E — QA lanes** (by what the build has): accessibility (`accessibility-testing`), performance (`performance-testing`), browsers and devices (`cross-platform-testing`), API cases (`api-and-release-testing`), AI evals (`ai-feature-evals`), AI tells (`avoid-ai-tells` `scripts/scan.py` on the changed files; each unexplained hit is a P2, P1 on the main page or journey), and data safety (`frontend-data-safety` section 9: out-of-order responses, double submits, request counts, offline, failures) on every screen that loads or sends data. Round 1 runs every lane that applies; later rounds re-run the lanes with open findings and the lanes whose files the last fix touched.
  - **Group D — Goal lane** (only when `goals` is provided): Franco runs `Skill("goal-check")`
    section 2: acts out each goal in the browser on video, watches the frames, and judges it
    `done`, `not done` or `waiting on you`. Each `not done` → finding with `category: goal`,
    severity P1 (P0 for G1, the main journey). He returns the goal table with his findings.

**Security lane — Custodio (model: opus):** runs on **every** loop. On T0 and T1 he runs his
**Quick security check**; on T2 and above, his full review against the security skills that apply (`appsec-baseline` always; `supply-chain-security`, `ai-app-security`, `mobile-security`, `cloud-and-privacy` by the kind of change), which goes deep on auth, data,
payments and server input. Read `commands/agents/custodio.md`. On T2 and above he also runs
**Strix** (`strix-pentest`) against the source and the running dev server, in the background,
in round 1 (and again in the last round if round 1 found anything); each proven vulnerability
becomes a finding. Strix, Docker or the user's model key missing: `strix: not run (<why>)`, and
the lane continues without it. Findings →
`source: custodio-security`. On a **Hard Ship-Blocker** (RLS off · service key in client ·
no rate limiting · admin route with no auth), Custodio sets `veto: true` and either
`veto_kind: "veto"` (serious issue → must be fixed the safe way, never shipped as is) or
`veto_kind: "kill"` (approach unsafe by design → halt + re-plan). A cleanly-fixable security P0 is **not** a veto — it flows
through the loop normally.

Spawn the subagent lanes (Gemini / Franco / Custodio) **in a single message** so they run
in parallel. Tell each to keep output under 500 words and to return findings as a list of
`{severity, category, location, evidence, description, suggested_fix}` so you can merge them into the ledger.

### Runtime protocol (how the app gets run and observed)

**Orchestrator (this skill's context) — owns server lifecycle:**
1. **Detect start command:** read `package.json` scripts — prefer `dev`, fall back to
   `start`. Detect framework + port. If neither script exists → runtime unavailable.
2. **Start dev server in background** (`Bash` with `run_in_background`). Poll the base URL
   until ready (bounded, ~60s). If it never becomes ready → runtime unavailable.
3. **Pick routes/flows:** from `plan.md` "User Flow" / "Test scenarios" if present; else
   derive from the changed components/routes (and the caller's expected-behavior brief).
4. **Spawn Gemini + Franco** with the base URL and the routes/flows (single message,
   parallel). **Tear down** the dev server after both return.

**Inside the Gemini + Franco subagents — Playwright MCP driving**
(`mcp__playwright__*` or `mcp__plugin_playwright_playwright__*`), against the already-running URL, for each flow and
each state — **initial / loading / empty / error / success** — at widths **320, 768, 1440, 2560**:
   - `browser_navigate` → the route
   - `browser_resize` → each width
   - `browser_snapshot` (a11y tree) + `browser_take_screenshot` → `.noxa/<slug>/artifacts/screens/<flow>-<state>-<width>.png`
   - `browser_click` / `browser_fill_form` / `browser_type` to drive interactions
   - `browser_console_messages` → capture errors/warnings
   - `browser_network_requests` → capture 4xx/5xx/failed requests

**Motion lane — inside Franco, when the feature moves.** Screenshots cannot show motion, and a
transition measured across two separate browser tool calls has read as frozen at its start value.
For any flow with a hover, scroll reveal, transition, preloader, menu or carousel, Franco invokes
`Skill("video-capture")` against the already-running URL, with `--out .noxa/<slug>/artifacts/video`:
   - at 1440 and one phone preset, and again with `--reduced-motion`
   - every effect named in `.noxa/<slug>/inputs/design-brief.md` (Motion by name) present where it was agreed; the motion code checked with `Skill("review-animations")`
   - timings checked against the plan from `declared` in `animations.json`, or from frames (about 40 ms)
   - against `.noxa/<slug>/artifacts/reference` with `compare`, when that folder holds a run
   - findings use `source: runtime`, `category: ui-interaction` for timing and behaviour, or
     `ui-visual` for how a frame looks (Bryl dedupes those against Gemini's screenshot findings), and
     `evidence` naming the run, image, tile and time, repo-relative:
     `.noxa/<slug>/artifacts/video/<run>/sheets/sheet_001.png tile 6, 1.25 s`
   - in the next round's VERIFY, Franco re-records the same steps at the same widths, so before
     and after compare directly
   - once a round's findings are written, Franco copies only the frames he cites into
     `.noxa/<slug>/artifacts/evidence/` and deletes the rest of that round's runs with `clean`

**Search lane, inside Franco, on public websites.** Franco runs the search check from the
`search-visibility` skill (section 6) on every public route; each failure is a `static` finding.

**Flow lane, inside Franco, every run with a user flow.** Franco runs his "Flow check on video" on
the plan's main journey: a Playwright Test spec that keeps a video only when the flow fails, into
`.noxa/<slug>/artifacts/flow-video`. A failing step is a `functional` finding with its frame and
second as evidence. The same delete-as-you-go rule applies.
   - exit 4 (`LOAD FAILED`): runtime unavailable, see the fallback below. Exit 8 (`PAGE ERROR`): the route
     is broken, which is itself a `functional` finding. Any other non-zero exit: motion not verified for
     that flow; say so in the report and fall back to screenshot evidence. Never stop the loop to ask.

**Graceful fallback (do NOT hard-fail):** if step 1 or 2 fails (no dev server, backend-only
feature, missing env/secrets, port conflict), set `runtime_available: false` with a recorded
`reason`, **skip the runtime, visual and motion lanes**, and continue with QA + security (static/build
quality was already gated upstream by the 9-Gate). The final report must state clearly that
runtime was not verified.

### ② TRIAGE — Bryl

**Veto / kill governance (Wave 2) — handle first, before severity.** If any finding carries
`veto: true`, Bryl (the decider) resolves it before normal triage:
- **`veto_kind: "kill"`** → set `verdict: killed`, write `verify-report.md` (the killing finding +
  Custodio's rationale + a suggested re-plan direction), and **exit the loop immediately — do not fix.**
- **`veto_kind: "veto"`** → no pause, no question. It becomes a **P0** with `veto` kept on it,
  and the owner fixes it the way Custodio's `suggested_fix` says: the safe way is the choice the
  user would make. Custodio re-checks it next round; only Custodio can close it.
  If it is still open when the loop ends, the verdict is `VETOED` (not `ESCALATE`), and the final
  report asks the user to choose: fix it another way, accept the risk in writing, or drop that part.
- **Bryl overrides a veto** (rare; requires written rationale in `verify-report.md`, e.g. the
  finding is a false alarm) → demote to a normal finding and continue.

If no finding carries `veto`, triage proceeds straight to the normal pass below.

Acting as Bryl (`commands/agents/bryl.md`), normalize the ledger:
- **Dedupe** findings reported by multiple lanes (same `location` + same root cause).
- **Severity** with the SLC pass: Lovable gaps (visual/polish from Gemini) and Complete
  gaps (missing states) escalate from P2/P3 to **P1**. SLC never demotes.
- **Assign owner**: frontend/visual/interaction/clarity → `jazelei`; backend/data/server → `omhar`;
  `goal` → by where the video shows it broke (screen → `jazelei`, data or server → `omhar`).
  Security findings → the owning engineer (attach Custodio's recommendation as guidance).
- Update each finding's `history` for this round.
- **Regression floor:** any finding with `category: regression` has minimum severity **P1**.
  If a lane reported it lower, Bryl raises it. SLC never demotes; the regression rule is the
  same — only ever escalates.

### ③ GATE — deliver or keep fixing

The feature is **GREEN** when ALL of:
- Zero `P0` and zero `P1` findings remain `open`/`reopened`.
- **Static/build quality already green** — guaranteed upstream by the 9-Gate (`nine-gate-quality`
  returned `PASS` before this loop ran); the loop does not re-run fmt/lint/tsc/build.
- Runtime lane passes (no console errors, no failed requests, flows complete) — OR
  `runtime_available: false` (then the report flags runtime as unverified).
- Visual review has no `open` P0/P1 `ui-visual` findings — OR `runtime_available: false`.
- **Zero `open` findings with `category: regression`** — a regression keeps the feature
  red even if all new-feature findings are clean. Only applies when `regression_flows`
  was provided.
- **Zero `open` P0/P1 findings with `category: clarity`** — the feature stays red until the
  target persona can complete the journey unaided. Only applies when `ux_directive` was
  provided.
- **Every goal `done` or `waiting on you` after the last fix** — zero open `goal` findings. Only
  applies when `goals` was provided. If runtime is unavailable, the report says "goals not
  checked on video".
- **Zero open findings with `veto: true`.**

**A kill short-circuits the gate.** If ② TRIAGE set `verdict: killed`, the loop has already
terminated — the GREEN checklist above does not run. The full verdict set the loop can return is `GREEN | VETOED | KILLED | ESCALATE | BLOCKED`.

If GREEN → set `verdict: green`, write `verify-report.md`, exit.
Else → proceed to FIX.

### ④ FIX — Jazelei ∥ Omhar

Group `open`/`reopened` P0/P1 findings (and P2 if cheap) by owner and dispatch **one
fix-pass per owner**, both in a **single message** (parallel; they touch different files):

- **Jazelei fix-pass** — all frontend findings. Read `commands/agents/jazelei.md`,
  **Fix Mode**. Pass the findings (id, severity, `file:line`, `evidence` screenshot,
  `suggested_fix`). Model: **opus** (UI craft).
- **Omhar fix-pass** — all backend findings. Read `commands/agents/omhar.md`, **Fix Mode**.
  Model: **opus**.

Each fix-pass:
- Applies **minimal, targeted** fixes only — no unrelated refactoring, no scope creep.
- Re-runs `dead-code-detector` + `file-size-guard` on touched files.
- Returns per-finding outcome: `fixed` (with the change) or `wontfix` (with a reason).

Update `findings.json`: `open → fixing → fixed`/`wontfix`. Increment `round`. When a code graph
exists (`codebase-graph`), run `graphify update .` so the next round's lanes query the fixed code.
Loop to ①.
A fix that breaks something else will surface next round as a new or `reopened` finding.

---

## Termination

After the loop returns its FINAL verdict (not at the per-round teardown in the runtime protocol), delete
what is left of the recordings: run the `video-capture` tool's `clean` on each run folder in
`.noxa/<slug>/artifacts/video`, and delete `.noxa/<slug>/artifacts/flow-video`, `.noxa/<slug>/artifacts/goal-video` and
`.noxa/<slug>/artifacts/evidence`, and any `strix_runs/` folder left by the security lane. The tool is `skills/video-capture/scripts/capture.py` in the installed
plugin (`ls -d ~/.claude/plugins/cache/omhar/noxadevteam/*/skills/video-capture/scripts/capture.py`, highest
version). This is the user's standing rule;
recordings are not kept after the loop. The report describes each motion finding in words and numbers,
so it stays readable after the videos are gone. Leave
`.noxa/<slug>/artifacts/reference` alone; it is deleted when the feature ships.

- **GREEN** — gate passed. Write `verify-report.md`, return verdict `GREEN`.
- **VETOED** — `cap` rounds done and a vetoed security finding is still open: the team could not
  fix it the safe way. Everything else was still fixed and checked. Write `verify-report.md` with
  the vetoed finding, Custodio's rationale, what was tried, and Bryl's recommendation. Return
  verdict `VETOED`; the final report asks the user to choose (another fix / accept the risk in
  writing / drop that part).
- **KILLED** — the feature's approach is unsafe by design; no in-scope patch fixes it. The loop halts
  without fixing. Write `verify-report.md` with the killing finding, Custodio's rationale, and a
  suggested re-plan direction. Return verdict `KILLED`. The caller should re-plan or abandon.
- **ESCALATE** — `cap` rounds done, P0/P1 still open. Write `verify-report.md` listing each
  remaining finding with `file:line`, `suggested_fix`, and its per-round `history` (what was
  tried). Return verdict `ESCALATE`.
- **BLOCKED** — build cannot be made to pass after fix attempts (app fundamentally won't
  compile/start). Write `verify-report.md` with the blocker. Return verdict `BLOCKED`.

## `verify-report.md` template

```markdown
# Verify & Fix Report — <slug>

**Verdict:** GREEN ✓ | VETOED ⛔ | KILLED ☠ | ESCALATE ⚠ | BLOCKED ✗
**Rounds used:** <n>/<cap>
**Runtime verified:** yes | no (<reason>)

## SLC Verdict
| Pillar | Status | Notes |
|--------|--------|-------|
| Simple | ✅/⚠️/❌ | <scope vs plan> |
| Lovable | ✅/⚠️/❌ | <visual review result> |
| Complete | ✅/⚠️/❌ | <all states covered> |

## What was fixed (this run)
- F-00x [Pn] <location> — <what was wrong> → <fix applied> (round <r>)

## Regressions caught (only when regression_flows provided)
- F-00x [P1] <flow name> @ <location> — <what broke> → <fix applied> (round <r>)
- (or: "None — all regression flows passed.")

## Goals (only when goals provided)
- G1 <goal>: done | not done | waiting on you (<key>). <what the video showed, 1 line>
- (or: "Not checked on video: <reason>")

## Clarity / Simplicity walk (only when ux_directive provided)
- F-00x [Pn] <journey step> @ <location> — <confusion point> → <simplification applied> (round <r>)
- (or: "None — the target persona completed the journey unaided.")

## Remaining (ESCALATE only)
- F-00y [Pn] <location> — <what's wrong> → <suggested fix>
  - Attempts: round 1 <…>, round 2 <…>, round 3 <…>

## Veto / Kill (VETOED or KILLED only)
- **Verdict:** VETOED | KILLED
- **Finding:** F-00x [P0] <location> — <the ship-blocking security issue>
- **Custodio's rationale:** <why this is a Hard Ship-Blocker / why the approach is unsafe by design>
- **Bryl's decision:** upheld | overridden (<rationale>)
- **VETOED →** what was tried each round, and the choices for the user: another fix | accept the risk in writing | drop that part
- **KILLED →** suggested re-plan direction: <what a safe approach looks like>

## Runtime evidence
- Flows driven: <list>  ·  States captured: initial/loading/empty/error/success
- Screenshots: .noxa/<slug>/artifacts/screens/ (gitignored)
- Console errors at end: <none | list>  ·  Failed requests: <none | list>

## Lanes run this round
runtime · gemini-visual · franco-qa · custodio-security  (mark which ran; static/build = 9-Gate, upstream)
```

## Reminders

- The loop **edits the working tree; it never commits** — the calling command owns commits.
- Hard cap at `cap` rounds (default 3). Never loop unbounded.
- Bound the runtime lane to the feature's routes/flows — do not crawl the whole app.
- Only Jazelei and Omhar edit code. Gemini/Franco/Custodio detect and advise only.
- If a finding has no clear owner, Bryl assigns it in triage or flags it in the report.
