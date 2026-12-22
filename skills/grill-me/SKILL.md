---
name: grill-me
description: This skill should be used by the main session only, never inside a subagent, as the first step of /noxa-build, /noxa-extend and /noxadevteam:plan, and when the user says 'grill me', 'interview me', 'ask me questions first' or 'make sure you understand what I want'. Bryl asks the user rounds of plain-language questions, each with a recommended answer, until nothing about what to build is left unclear. Bryl looks facts up in the code instead of asking, never decides for the user, and ends with a "Here's what I understood" the user must confirm. Writes the agreed brief to .noxa/<slug>/inputs/brief.md.
---

# Grill Me

Nothing gets sized, planned or built until the team knows what the user wants. Bryl asks
until it is clear. There is no question limit: some features need 3 questions, some need 40.

The method is Matt Pocock's grilling skill ([mattpocock/skills](https://github.com/mattpocock/skills),
MIT): rounds, a recommended answer on every question, facts looked up rather than asked, and
a confirmation before anyone acts. This file adapts it to Noxa's Dev Team.

## Where it runs

**In the main session only.** Asking the user (`AskUserQuestion`) does not work inside a
subagent. In `/noxa-build`, `/noxa-extend` and `/noxadevteam:plan`, the orchestrator runs this
skill itself, as Bryl. Every later agent reads `brief.md` instead of asking again.

Every word the user reads follows `plain-language-brief`: its question rules (one question
the user can answer without searching, every option a full phrase) and its banned words.

## The rules

1. **Facts are yours. Decisions are the user's.** Before each round, look up anything the
   request, `.noxa/memory/codebase-map.md`, `package.json` or the code already answers. For a
   wide search, dispatch an Explore agent and ask the questions that do not depend on it
   meanwhile. Never ask the user a fact you could find. Never answer a decision for them.
2. **Work in rounds.** Each decision opens more decisions, like branches. A round asks every
   open decision whose earlier decisions are already settled. A question that depends on
   another question still open waits for the next round.
3. **One `AskUserQuestion` call per round, up to 4 questions.** If more than 4 are open, ask
   the 4 that unblock the most others; the rest come next round.
4. **Every question carries your recommendation.** 2 to 4 options, the recommended one first
   with "(Recommended)" in its label and the reason in its description, in one line. The user
   can always type their own answer.
5. **Never ask twice.** Skip anything the request, an earlier round, or an existing
   `brief.md` already settles.
6. **Contradictions are decisions.** If an answer conflicts with an earlier one, ask which wins.
7. **The user can stop the grilling.** In round 1, say once: "I'll ask everything now, so the
   build runs without stopping you. Say 'use your recommendations' at any point and I'll fill in
   the rest." When they do, take the recommended answer for
   every open question, mark each one "assumed" in the brief, and go to the summary. An
   assumed answer counts as settled: later steps do not ask it again.
8. **A small, clear request skips the rounds.** If nothing is open, go straight to the summary.

## In your own words (before the first question)

Before round 1, say back in at most 3 short lines what you think the user wants and the problem
behind it, then ask your first questions in the same message:

```
In your own words: you want <goal>, because <problem>. The smallest version that does that is <one line>.
```

A wrong guess is caught before any question is spent on it. (Idea from Lauren Tan's pstack,
`in-your-own-words`.)

## Where to start

Common first branches for a new feature or system. Skip any the request settles or that do
not apply. Each answer opens deeper questions: "Payments: yes" leads to "Which provider?",
then "One-off or subscription?", then "What happens when a payment fails?".

| Branch | A first question |
|---|---|
| Who and why | Who will use this, and what are they trying to get done? |
| The main path | What does the user do, step by step, from start to finish? |
| Not now | What should the first version leave out? |
| Data | What gets saved? Who can see it or change it? How long is it kept? |
| Accounts | Who needs to sign in? Are there roles, such as admin, staff and customer? Will several businesses or teams use the app, each seeing only their own data? Do you need a history of who changed what? |
| When things go wrong | What should happen when it fails, is empty, or is slow? |
| Outside services | Does it need payments, email, SMS or WhatsApp, maps, or calendars? Which provider? |
| Look and feel | Run the **design interview** below for anything with screens. An existing brand: which fonts and colours are fixed? (Gemini then researches and ranks at least 3 fonts and 3 palettes for you to pick.) |
| New look (`/noxa-extend`) | Keep the app's current fonts and colours, or see 3 ranked new options? |
| Devices | Phone, computer, or both? Which matters most? |
| Size | About how many users at launch, and in 12 months? When is the busiest moment (for example "all staff at 8 am")? Any big files, video, or an uptime promise to a client? (This sets the growth stage, so we build only what that size needs: `growth-plan`.) |
| Data and payments | Does it store personal data, and where do the users live (EU, Singapore, Philippines, elsewhere)? Does it take card payments? (This decides which privacy and payment rules apply.) |
| Being found (public sites) | Which searches or questions should bring people here? Which city or area? May AI companies use the site to train their models? |
| Done means (always ask) | When you try it, what must you see to say "that's what I wanted"? |
| Timing | When is it needed? What could wait for a later version? |
| Existing app (`/noxa-extend`) | What must not change? Which existing screens or parts should it reuse? |

## The design interview (anything with screens)

The goal: the mockup and the build look and move the way the user pictures them, the first
time. People describe design badly in words and well by pointing, so ask for examples first
and give named choices, never open taste questions ("what style do you like?"). Use the same
rounds and recommendations as above; recommend from the target user (`audience-design`).
Skip a question the request or an existing brand already settles. `/noxa-extend` asks only
when the user chose a new look; otherwise the current look is the reference.

| Topic | Question | Options (recommended first) |
|---|---|---|
| References | Name 1 to 3 sites or apps it should feel like, and what you like in each: the layout, the motion, the colours, the words, the photos. One you do not like, and why? | "I'll paste links in the chat" · "I have none: show me 3 directions" (then `design-directions` runs) |
| Feeling | Which 3 words should people feel? (multi-select) | calm, premium, warm, friendly, playful, bold, serious, technical, editorial, energetic |
| Boldness | How loud should it look? | Quiet (lots of space, few colours) · Balanced · Loud (big type, strong colour) |
| Motion | How much should it move? | Small feedback only (buttons, menus) · Smooth (gentle reveals as you scroll) · Cinematic (the page tells a story as you scroll) |
| Density | How much on each screen? | Airy · Balanced · Packed (dashboards, tools) |
| Story (public pages) | As people scroll, what should they feel or learn at each step? | Recommended order: hook, problem, how it works, proof, offer, action; the user may reorder or rename |
| Motion by name (Smooth or Cinematic) | Which of these effects do you want? (multi-select, each with a 5-word plain explanation from `animation-vocabulary`) | pop in, fade and rise, word-by-word reveal, sticky card stack, parallax layers, pinned section, scroll-scrubbed sequence, marquee, other (describe or link) |
| Must have | Anything it must have? (your logo large, real team photos, a price on the first screen...) | free text, or "nothing special" |
| Never | Anything it must never do or look like? | free text, or "nothing special" |
| Motion reference | Is there a site whose motion we should record and study? | "No" · "Yes, this link" (Gemini records it with `video-capture`) |

Then write `.noxa/<slug>/inputs/design-brief.md` (headings read by agents, keep them exactly):

```markdown
# Design brief: <feature>

## References
| Site | What the user likes | Source |
| <url> | <layout / motion / colours / words / photos> | user |
- Not like: <url>: <why>, or "none given"

## Feeling
<3 words>

## Dials
- Boldness: quiet | balanced | loud (visual-variance <1-10>)
- Motion: feedback | smooth | cinematic (motion-intensity <1-10>)
- Density: airy | balanced | packed (information-density <1-10>)

## Story
1. <section>: <what the visitor should feel or learn>

## Motion by name
- <effect>: <where>

## Must have
- <item>

## Never
- <item>

## Direction
<filled by design-directions after the pick, or the named anchor, or "from references">

## Motion reference
<url, or "none">
```

The dial numbers feed `ui-craft`'s dials: quiet 3, balanced 5, loud 8; feedback 2, smooth 5,
cinematic 8; airy 3, balanced 5, packed 8. Cinematic motion means the build uses the scroll
storytelling skills (`cinematic-scroll-storytelling`, `scroll-world-storytelling`,
`gsap-scrolltrigger-storytelling`); every effect named here must appear in the mockup and the
build, and nothing on the Never list may.

## Before the ending: the readiness sweep

Inside `/noxa-build` and `/noxa-extend` the build runs without asking the user anything
(`hands-off-build`). So before the summary, read the settled answers as a builder would and ask
every question a builder could otherwise stop on. Skip any the brief or the code already
settles; use the same rounds and recommendations.

| Builder would ask | A question |
|---|---|
| Done means | For each main step: what must be on screen for it to count as done? (These become the goals the team checks itself against on video.) |
| Words on screen | Do you have the text, or should we write it? Any words or tone to avoid? |
| Images and logo | Do you have a logo, photos or icons, or should we use plain placeholders? |
| Sample data | What should empty screens show while there is no real data yet? |
| Limits | Any limits: how many, how long, how big, which time zone, which currency, which languages? |
| Errors | When something fails, what should the person see and be able to do next? |
| Keys and accounts | Which outside services need a key, and do you have each one now? (Never paste it in chat; it goes in `.env.local`.) |
| New tools | May we add a new library or test tool if the project lacks one, or only use what is there? |
| Attack testing | May the team attack-test the app with Strix on your local dev server (recommended)? Also on a deployed staging or live address? (It uses your own AI model account.) |
| Existing data (`/noxa-extend`) | What happens to records saved before this change? |

## The ending: "Here's what I understood"

When no question is left open, show this, in plain words, at most 170 words:

```
Here's what I understood
- Problem: <what is wrong or missing today, in the user's words>
- Building: <1 sentence>
- For: <who>, so they can <goal>
- Main steps: <3 to 6 short steps>
- Done means: <what you must see, 1 line per main step>
- Design: <feeling words> · <boldness / motion / density> · like <references or direction> · never <top item>   (screens only)
- Not in this version: <list>
- Decided: <each key decision, 1 line>
- Assumed: <answers you filled in with your recommendation, or "none">
```

Then ask with `AskUserQuestion`: "Is this what you want to build?" Options: **Yes, that's it**,
**Something's off** and **Stop here**. On "Something's off", ask what, reopen that branch, and
run another round. On "Stop here", write `brief.md` with what is settled, list the rest under
"Open items", and stop the run. **Never move on without a yes.**

## Output: `brief.md`

Inside a pipeline or `/noxadevteam:plan`, write `.noxa/<slug>/inputs/brief.md`. Its headings
are read by other agents, so keep them exactly:

```markdown
# Brief: <feature>

## Summary
<the confirmed "Here's what I understood", word for word>

## Decisions
| # | Question | Answer | Source |
|---|---|---|---|
| 1 | <question> | <answer> | user / assumed |

## Facts found
- <fact>: <where it was found, a path or a file>

## Target user
- Persona: <who, or "not settled">
- Job-to-be-done: <...>
- Usage context: <device, place, how often>
- Tech proficiency: <novice to power user>
- Accessibility / constraints: <...>

## Open items
- none
```

Fill the "Target user" fields that the grilling settled; Gemini's intake asks only the rest.
Outside a pipeline, the confirmed summary in the chat is the result; write no file unless asked.

On a second run for the same feature, read the existing `brief.md` first and ask only about
what changed.
