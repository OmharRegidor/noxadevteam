---
name: huashu-design
description: The show-don't-describe design skill. Produces hi-fi HTML prototypes, interactive demos, app/iOS mockups, side-by-side design variants, slide decks, and motion demos, and grades any interface on the 5-dimension design rubric (Hierarchy, Rhythm, Restraint, Motion, Finish) against world-class criteria. Use BEFORE producing any artifact whose purpose is to be looked at and chosen between, rather than shipped as production code. Triggers on 'prototype', 'hi-fi', 'high fidelity', 'mockup', 'iOS mockup', 'app mockup', 'interactive demo', 'clickable', 'design variants', 'show me options', 'a few directions', 'which direction', 'design direction', 'slide deck', 'presentation', 'animation demo', 'motion demo', 'grade this design', 'design review', 'score this UI', 'is this world class', 'make it look premium', or any request to SEE a design rather than read about one.
---

# Huashu Design

These rules are NON-NEGOTIABLE for any artifact whose job is to be **looked at and chosen between**. Read this file completely before producing one.

`frontend-design` governs code that ships. This skill governs everything you make so a human can *see* a design, *compare* directions, or *grade* what exists. A prototype held to production standards is waste; a prototype held to no standard is a lie about what the real thing will look like. This file sets the bar in between.

## When to invoke

- **Gemini**: MANDATORY before hi-fi HTML prototypes, interactive demos, app/iOS mockups, design-variant exploration, slide decks, motion demos, design-direction advisory, or any 5-dimension design review. Prefer this over plain HTML whenever the user asks to *see* options, pick a direction, or grade a design.
- **Zelix**: for client-facing direction work — showing two or three visual routes before a build, or grading a page against the house standard.
- Anyone: when a review needs a *score* rather than a list of observations.

## Which skill, and when

| The work is… | Use | Not |
|---|---|---|
| Production UI code that ships to users | `frontend-design` | this skill |
| Choosing one of the five Zelix visual patterns | `design-system-selector` | this skill |
| An artifact to look at, compare, or present | **this skill** | `frontend-design` |
| Whether the screen converts | `ui-ux-psychology` | this skill |
| Typography minimums and spacing floors on a client build | `zeta-web-standards` | this skill |
| Grading an existing interface 0-50 | **this skill** | a prose review |

The two compose. When a prototype graduates into production code, `frontend-design` and `zeta-web-standards` take over and this skill's fidelity allowances stop applying. Say so explicitly at handoff.

---

# Part 1 — The 5-dimension grade

The signature deliverable. Five dimensions, 0-10 each, **50 total**. Grade what is rendered, never what the code intends.

Score against the reference anchors in Gemini's persona (Linear, Stripe, Vercel, Arc, Raycast, Mercury, Things 3 / Notion, Apple HIG). Name which reference you are grading against before you score. "Looks nice" is not a grade.

## D1 — Hierarchy

*Does attention land where the job requires, in the order the job requires?*

| Score | What it looks like |
|---|---|
| 3 | Everything competes. Three or more elements share the heaviest visual weight. A first-time viewer cannot say what the screen is for in two seconds. |
| 7 | One clear primary. Secondary content recedes correctly, but a tertiary element (a badge, an icon, a border) still pulls the eye out of order. |
| 10 | A deliberate first, second, third read. The primary action is unmistakable without being loud. Squint at it and the structure survives. |

**Test:** blur the screen to 8px. The thing that still reads is what you have prioritized. If that is not the job of the screen, score below 7.

## D2 — Rhythm

*Is spacing and type on a system, or decided per element?*

| Score | What it looks like |
|---|---|
| 3 | Arbitrary values. Gaps of 13px, 18px, 22px with no relationship. Four type sizes that are not on a scale. |
| 7 | A visible system with local violations, usually where a component was added late. Most spacing is on the scale; two or three values are not. |
| 10 | Every gap and every size is derivable from the system. Optical corrections exist and are deliberate rather than accidental. |

**Test:** list every unique spacing value and every unique font size in the artifact. More than 7 spacing values or more than 6 type sizes on a single screen scores below 7.

## D3 — Restraint

*Is every element earning its place?*

| Score | What it looks like |
|---|---|
| 3 | Decoration substituting for design. Gradients, shadows, borders, and accent colors applied to things that carry no meaning. More than two accent colors. |
| 7 | Mostly disciplined, with one or two ornamental elements that could be deleted with no loss. |
| 10 | Nothing can be removed without losing meaning. Emphasis is rationed, so when it appears it means something. |

**Test:** delete the single most decorative element. If the screen is not worse, it was not earning its place. Repeat until removal hurts.

## D4 — Motion

*Does motion explain a state change, at timings a real interface would use?*

| Score | What it looks like |
|---|---|
| 3 | No motion, or motion that decorates. Durations over 500ms on routine feedback. Linear easing. Nothing respects `prefers-reduced-motion`. |
| 7 | Purposeful and correctly timed, but inconsistent easing across components, or reduced-motion handled on some elements only. |
| 10 | Every transition explains where something came from or went. Timings are credible (see the table below). Reduced-motion is a designed state, not a disabled one. |

Credible durations, for grading and for building:

| Interaction | Duration | Easing |
|---|---|---|
| Hover, focus, small state feedback | 120-200ms | ease-out |
| Element enter / exit | 200-300ms | ease-out entering, ease-in leaving |
| Panel, sheet, drawer | 300-400ms | a custom cubic-bezier, not linear |
| Full page or view transition | 400-700ms | matched pair, in and out |

Anything over 700ms on a routine interaction is a defect unless the artifact is deliberately cinematic and says so.

## D5 — Finish

*Are the states nobody demos actually designed?*

| Score | What it looks like |
|---|---|
| 3 | Happy path only. Empty, loading, error, and overflow are undesigned or absent. Long strings break the layout. |
| 7 | The main non-happy states exist but are visually unconsidered, usually centered gray text. |
| 10 | Empty, loading, error, overflow, and the smallest and largest viewport all look intentional. Long content degrades gracefully. |

**Test:** put a 60-character string in the shortest label and a 300-character string in the longest field. Then render at 320px. Score what you see, not what you meant.

## Reporting a grade

Always report all five, always with the reference anchor, always with the single highest-value fix.

```
## Design grade — <artifact> (vs <reference anchor>)

| Dimension | Score | Evidence |
|---|---|---|
| Hierarchy | n/10 | <what you observed> |
| Rhythm    | n/10 | <what you observed> |
| Restraint | n/10 | <what you observed> |
| Motion    | n/10 | <what you observed> |
| Finish    | n/10 | <what you observed> |
| **Total** | **n/50** | |

**Highest-value fix:** <the one change that moves the total most>
```

**Verdict ladder**, which is how a grade becomes a real review finding:

| Total | Verdict | Severity |
|---|---|---|
| 45-50 | Lovable. Ships. | — |
| 38-44 | Good. Ships with the named fixes. | P2 |
| 30-37 | Generic. Reads as an AI template. Does not ship. | P1 SLC-Lovable violation |
| Below 30 | Not designed. Return to direction work. | P0 |

Any single dimension at 4 or below caps the verdict at P1 regardless of total. A screen can be strong on average and still fail on one axis badly enough to be unshippable.

---

# Part 2 — Artifact standards

## Common floor, all artifacts

- **Self-contained.** One HTML file, everything inlined. No CDN, no external fonts, no network calls. A prototype that needs the internet cannot be opened in six months.
- **Real content.** Real headlines, real names, real prices, real photographs or credibly framed placeholders. Lorem ipsum invalidates D1 and D5, because you cannot judge hierarchy or overflow against fake text.
- **Stated fidelity.** Open every artifact with one line declaring what is real and what is stubbed. A reviewer who thinks a stub is real gives you a false approval.
- **Rendered viewports.** Every artifact is inspected at **320px, 768px, 1440px, 2560px** before it is presented. A design proposal from source code alone is invalid.
- **Both themes**, where the target supports theming. Contrast holds in both or the artifact is not finished.

## Hi-fi HTML prototypes

- Fidelity bar: type, spacing, color, and states are final-quality. Data, routing, and persistence are stubbed.
- Interactive states must be real: hover, focus-visible, active, disabled, loading, error. A prototype that only shows the rest state cannot be graded on D5.
- Keyboard reachable. Tab order sane. This costs minutes in a prototype and reveals structural problems early.
- Never fake an interaction the real system cannot perform. A prototype that promises something unbuildable is worse than no prototype.

## Interactive demos

- One flow, start to finish, that a viewer can drive themselves without instructions.
- Every dead end must be visibly a dead end. A control that silently does nothing reads as a bug and destroys trust in the whole artifact.
- Include the failure path, not only the success path. The demo where nothing goes wrong is the demo that hides the design problem.

## App / iOS mockups

- Device frame with correct proportions, safe areas, status bar, and home indicator. Content must not sit under the indicator.
- Follow Apple HIG for touch target minimums (44pt), type scale, and standard navigation patterns. Deviating is allowed; deviating unknowingly is not.
- Render at the target device's logical size, not an arbitrary width.

## Design-variant exploration

- **Two or three variants. Never more.** Beyond three, a reviewer compares rather than decides, and this skill's own `ui-ux-psychology` sibling explains why: more options is not more service.
- Variants must differ on **one stated axis** (density, tone, structure). Three variants differing on everything is three unrelated designs and cannot be chosen between.
- Present side by side at the same viewport, same content, same data. Different content between variants makes the comparison meaningless.
- Label each with a name and a one-line thesis: `Variant B — "Editorial": wider measure, fewer surfaces, photography carries the page.`
- State a recommendation. Presenting options without a recommendation moves the design work onto the client.

## Slide decks

- One idea per slide. If the slide needs a second heading, it is two slides.
- Type floor: nothing below 18px, because decks are read across a room or in a shrunken share window.
- Screens shown in a deck carry a caption naming what to look at. A screenshot with no pointer is decoration.
- Deck copy is client-facing copy. No em-dash, no en-dash, per `zeta-web-standards` section 8.

## Motion / animation demos

Read the next section before building one. Motion is the only artifact type where the obvious verification method silently lies.

- Demo each transition in isolation, with a replay control. A motion demo that plays once on load cannot be reviewed.
- State the declared duration and easing next to each demo, in text. The reviewer grades the declaration against what they see.
- Ship the `prefers-reduced-motion` variant in the same artifact, not as an afterthought.

## Design-direction advisory

- Name the reference anchor first, then the direction. Never propose a direction without one.
- Give the direction a thesis sentence and three concrete consequences: what it means for type, for color, and for density.
- State what the direction costs. Every direction trades something away; naming it is how a client makes a real decision.

---

# Part 3 — The motion verification trap

**A transition measured through step-by-step browser tool calls can read as frozen at its start value.** It does not happen every time, which is what makes it dangerous. On the k2sd project it produced three false readings, including a false explanation that got written into a code comment and survived until someone found the real cause.

**Never trust a transition's progress read through live tool calls.** The reading can be wrong and still look plausible.

Three techniques that work:

1. **Freeze a chosen frame.** Deterministic, and does not depend on painting at all:
   ```js
   const a = el.getAnimations()[0];
   a.pause();
   a.currentTime = 150;        // inspect or screenshot exactly this frame
   a.effect.getTiming();       // the running animation's duration, delay and easing
   ```
2. **Record it in real time** with the `video-capture` skill. It films the page as it runs, cuts the video into frames, and reports the timing the page's CSS declares.
3. **Drive Chromium from a standalone script** rather than through tooling, so real milliseconds pass between actions.

**Prefer measuring the declared CSS over timing the rendered result.** `getTiming()` and `getKeyframes()` tell you what was authored; a screenshot tells you what one uncertain moment looked like.

A related trap worth knowing: in Tailwind v4, `translate-x-*` and `scale-*` set the standalone `translate` and `scale` properties, so a transition list naming `transform` animates nothing. Read back what is actually animating rather than trusting the class list:

```js
document.getAnimations().map(a => a.effect.getKeyframes().flatMap(Object.keys))
```

**A screenshot never proves motion is correct.** It proves one frame existed. Grade D4 from declared timings plus frozen frames, never from a single capture.

---

# Part 4 — Pre-ship checklist

Binary. Any failure is fixed before the artifact is presented.

**Every artifact**
- [ ] Self-contained: opens offline, nothing external
- [ ] Real content throughout, no lorem ipsum
- [ ] Fidelity line stated: what is real, what is stubbed
- [ ] Rendered and inspected at 320px, 768px, 1440px, 2560px
- [ ] Contrast holds in both themes, where theming applies
- [ ] Reference anchor named

**Prototypes and demos**
- [ ] Hover, focus-visible, active, disabled, loading and error states all present
- [ ] Keyboard reachable with a sane tab order
- [ ] Every control either works or is visibly inert
- [ ] The failure path is included, not just the success path
- [ ] No interaction is faked that the real system cannot perform

**Variants**
- [ ] Two or three, never more
- [ ] They differ on one stated axis
- [ ] Identical content and viewport across all of them
- [ ] Each has a name and a one-line thesis
- [ ] A recommendation is stated

**Motion**
- [ ] Every transition has a replay control
- [ ] Declared duration and easing shown in text beside each demo
- [ ] Timings fall inside the credible-duration table, or the exception is stated
- [ ] Verified by frozen frames, a `video-capture` recording, or a standalone script, never by reading a transition through live tool calls
- [ ] `prefers-reduced-motion` variant present in the same artifact

**Grade**
- [ ] All five dimensions scored, none skipped
- [ ] Every score carries observed evidence, not an adjective
- [ ] Highest-value fix named
- [ ] Verdict mapped to the ladder, and any dimension at 4 or below caps it at P1

**Handoff**
- [ ] When the artifact graduates to production, `frontend-design` and `zeta-web-standards` take over and the fidelity allowances here are explicitly withdrawn
