---
description: Plan a new feature or system without building it. Bryl asks you questions until the team understands, writes the plan and shows it as a web page with diagrams, then Gemini mocks up the screens for you to approve. Stops before any code is written.
allowed-tools: Agent, Read, Write, Edit, Grep, Glob, AskUserQuestion, Bash(git:*), Bash(ls:*), Bash(mkdir:*), Bash(open:*), Bash(xdg-open:*), Bash(start:*), Bash(npx:*), Bash(npm:*), Bash(python3:*), mcp__playwright__*, mcp__plugin_playwright_playwright__*, WebFetch, mcp__21st__*, mcp__plugin_21st_21st__*, WebSearch, Bash(graphify:*), mcp__graphify__*, mcp__context7__*
argument-hint: <feature or system, in quotes>
---

# /noxadevteam:plan: plan it, show it, stop

You run the front half of the team's pipeline and stop before any code is written. The user
ends with three things, each approved: what they want (the brief), the plan (as a web page),
and how the screens will look (the mockup, when there are screens).

If `$ARGUMENTS` is empty, ask via `AskUserQuestion`: "What do you want to plan? (one sentence)".

## 1. Pick the pipeline

- **A new app or system**, or a repo with little code: follow `commands/noxa-build.md`.
- **A feature for an app that already exists**: follow `commands/noxa-extend.md`.

Decide from the request and `git ls-files`. If it is unclear, ask once via `AskUserQuestion`:
"Is this a new app, or a feature for an app that already exists?" Options: **New app or
system** and **Feature for an existing app**.

## 2. Run only these steps, exactly as that file describes them

| Pipeline | Steps |
|---|---|
| `/noxa-build` | STEP 0 (without its step 0, the resume) · 0.1 Grill · 0.25 Triage · 0.5 UX Discovery · 0.6 PRD · 0.75 Pressure-test · 1 Plan (with Gemini's font and colour research) · 2 Plan checkpoint · 2.3 Fonts and colours · 2.5 Mockup |
| `/noxa-extend` | STEP 0 (without its step 0, the resume) · 0.1 Grill · 0.5 Triage · 1 Map · 2 Gate #1 · 2.7 PRD · 3 Plan (with Gemini's research, for a new look) · 4 Gate #2 · 4.3 Fonts and colours · 4.5 Gate #3 Mockup |

**The tier never skips the plan here.** Those pipelines send a T0 job straight to building. If
triage gives T0, raise it to T1 with triage's own override (update `triage.md` and recompute its
flags) and say so in one line. The later build then runs the contracts and checks this plan has.

**Change two questions' wording.** These steps were written for a run that builds next. Ask
"Approve this plan?" where a step says "Approve plan and proceed with execution?", and "Approve
this look?" where it says "Approve this look and start building?". Skip the "Building now" line
those steps say on approval; nothing is built here.

**Ask everything.** `/noxadevteam:noxa-build <slug>` later builds without asking anything
(`hands-off-build`), so this run is the user's whole ask window: the grill with its readiness
sweep, Bryl's pre-mortem questions, the plan page with its goals, and the mockup.

## 3. Stop

Stop after the mockup is approved, or after the plan is approved when there are no screens.
**Never run the build step or anything after it.** Then show:

```
Plan ready: <feature, in plain words>
- What you told us: .noxa/<slug>/inputs/brief.md
- Plan page: <link, or path to .noxa/<slug>/plan.html>
- Fonts and colours: <your picks, in words, or "kept the app's own"> (.noxa/<slug>/look.md)
- Mockup: <link, or path to .noxa/<slug>/mockup/index.html, or "no screens">
- Goals we'll check on video: <count>, in .noxa/<slug>/goals.md
To build it: /noxadevteam:noxa-build <slug>  (runs without asking you anything; shows you the result)
```

Use `/noxadevteam:noxa-extend <slug>` in the last line when step 1 picked `/noxa-extend`. That
command finds `.noxa/<slug>/approved.md` and builds from this plan without asking again.

Everything the user reads follows `plain-language-brief`.
