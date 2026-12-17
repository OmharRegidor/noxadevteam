---
name: plan-page
description: This skill should be used right after Bryl writes plan.md in /noxa-build, /noxa-extend or /noxadevteam:plan, and whenever the user asks to 'show me the plan', 'make the plan visual', 'plan page' or 'plan with diagrams'. Turns the agent-facing plan.md, together with brief.md, ux-directive.md, prd.md and pressure-test.md, into one web page for the user, in plain words, with flow diagrams and short sections and nothing extra. Fills the fixed template.html and writes .noxa/<slug>/plan.html.
---

# Plan Page

`plan.md` is written for agents: code names, paths, contracts. The user approves the plan, so
the user gets a page made for them. Same plan, shown in plain words, with diagrams. **Bryl**
owns it, in Planning Mode, right after `plan.md` is finished (its contracts included, when the
tier has them).

## Inputs

If no `plan.md` exists yet, say so and offer `/noxadevteam:plan`; never make a page without a plan.

Read all that exist: `.noxa/<slug>/plan.md` (the source of truth), `goals.md`, `inputs/brief.md`,
`inputs/ux-directive.md`, `inputs/prd.md`, `inputs/pressure-test.md`, `inputs/triage.md`.

## The rules

1. **It is a view of the plan, not a new plan.** Every fact on the page comes from the inputs.
   Add no scope, no screen and no promise the plan does not have. If the page and `plan.md`
   disagree, `plan.md` wins and the page is fixed. Two things may come from outside the
   inputs: your time estimate (rule 6), and the steps the pipeline itself adds, such as
   Gemini's mockup.
2. **Plain words everywhere.** Invoke `plain-language-brief` and follow its word rules: common
   words, numerals for numbers, no idioms, no hedging, no em-dash or en-dash.
3. **No code names on the page.** No paths, component names, table or field names, routes or
   status codes. "The booking form", not `BookingForm.tsx`. "Saved bookings", not `bookings`
   table. The only code words allowed are the link to `plan.md` in the last box, and the key names
   and `.env.local` in "Before we start", because the user has to type them.
4. **Straight to the point.** No introduction, no "this page explains", no closing summary.
   Each box says its thing and stops. Word limits, prose only (tables and diagrams not counted):

| Box | Holds | Limit |
|---|---|---|
| The short answer | What we will build; what we will not | 1 sentence each |
| Who it's for | Who, and what they want done | 2 sentences |
| How it works | A flow diagram of the user's steps | at most 12 boxes, plus 1 caption line |
| Behind the scenes | A diagram of the parts and saved data | at most 10 boxes, plus 1 caption line; delete the box if nothing is saved and there is no server work |
| What we'll make | Table: screens, server tasks, saved data, files | counts, plain example names |
| Who does what | Table: each agent in this run and what they make | 1 line per agent |
| Risks | The biggest risks and what the plan already does | at most 3, 1 line each |
| What saying yes costs | Time as a range, and what becomes hard to undo | 2 lines |
| How it grows | From plan.md "Growth stage": the size now, what we are not building yet and why, when to grow, the monthly cost range, what the user does | 5 short lines; delete the box when plan.md says N/A |
| How we'll know it's done | Every goal from `goals.md`, in the user's words, with what must be on screen; plus the count of tests written first, before any code (`## Tests first`), and of other tests | 1 line per goal |
| Before we start | The keys the user adds (from plan.md "Keys and accounts") and the small calls the team makes without asking (from "Calls we'll make without asking") | 1 line each |

   Whole page: at most 520 words of prose.
5. **Diagrams speak the user's language.** Draw them fresh from `plan.md`'s User Flow and ERD,
   or from `prd.md`'s diagrams when `plan.md` points there (T3).
   Label every box with what the user sees or what the thing is ("Picks a free time", "Saved
   bookings"). Show every path in scope, side paths too, such as cancelling. Use
   `flowchart TD` for both diagrams, since phones are narrow, with at most 3 boxes side by
   side. Label the arrows that leave a decision ("Yes", "No"); leave the others bare. An ERD
   is too technical for this page; show saved data as a cylinder box (`[(Saved bookings)]`).
   Quote any label that has brackets, colons or quotes in it.
6. **Time is your estimate, as a range with its reason**, worked out from the number of tasks
   and the tier: "2 to 4 hours of agent work, depending on how many fixes the tests need".
   Never a single exact number.
7. **Dates and sizes in words.** Write the date as "6 October 2026". Write the job size in
   `plain-language-brief`'s words for the tier, with the code after it: "Risky or wide job (T2)".
8. **"Hard to undo"** names what cannot be rolled back with a code revert: a change to saved
   data, deleted data, a new paid service, an email sent to real users. If none, say "Nothing".
9. **Who does what** lists only the agents this run uses (from `triage.md`). For UI work, Gemini
   designs the mockup the user approves next.

## Making the page

1. Copy `template.html` from this skill's folder to `.noxa/<slug>/plan.html`. Outside a
   pipeline, with no slug, use the session scratchpad.
2. Replace every `{{...}}` placeholder and both example diagrams. Delete a box that does not
   apply; never leave an empty heading. Keep the CSS and the script as they are.
3. The page title is 2 to 4 words: "<short feature name> plan".
4. **Check it draws.** If the Playwright browser tools are available:
   - They refuse `file://` pages, so serve the folder: start
     `python3 -m http.server 8765 --directory .noxa/<slug>` in the background (try another port
     if that one is taken) and load `http://localhost:8765/plan.html`.
   - At 390 px and 1280 px wide, check with `browser_evaluate`: every `pre.mermaid` holds an
     `svg`; the text "This diagram could not be drawn" appears nowhere; the page itself has no
     sideways scroll (`document.documentElement.scrollWidth <= innerWidth`). A diagram may
     scroll inside its own box; its text must not shrink.
   - Fix and re-check. Then stop the server. The browser tool may create a `.playwright-mcp/`
     folder in the working directory: delete it, and any screenshot you took.
   - If Playwright is not available, say "diagrams not checked" in your return.
5. Return the path and one line per box you deleted, with the reason.

## Showing it to the user (the orchestrator does this)

A subagent cannot open a browser for the user or publish a link, so the main session does:

1. Open the page in the user's browser: `open <path>` on macOS, `xdg-open <path>` on Linux,
   `start "" <path>` on Windows. If that fails, print the full path.
2. If the Artifact tool is available in this session, also publish the file as a private
   claude.ai page and give the user the link. It needs no extra work: the template already
   meets the Artifact page contract (a short title, color tokens with a dark mode, an explicit
   body background, scripts only from cdn.jsdelivr.net, a 16 px phone margin). On a revision,
   publish the same file again so the link stays the same.
3. Keep the 6-part checkpoint summary from `plain-language-brief` in the chat. The page adds
   to it; it does not replace it.
4. After the user approves, change the status chip from "Waiting for your approval" to
   "Approved <date>" and republish the link.

## On "Revise"

Bryl updates `plan.md` first, then rebuilds `plan.html` from it, then the orchestrator shows it
again (and republishes the link).
