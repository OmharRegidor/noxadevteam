---
name: section-playbook
description: This skill should be used on every build, redesign or review of anything with screens (website, web app, dashboard, mobile app, software UI). There is no house style: the team first reads what the user wants to achieve, then applies the best practice for each section of that particular product - navigation, first screen, proof, features, pricing, forms and checkout, onboarding, dashboards, lists and search, detail and case-study pages, empty/loading/error states, settings, AI screens, footer and contact, phone navigation, motion - pointing to the skill that holds each practice. Ends with finish checks every screen must pass. Gemini plans the sections, Jazelei builds them, Franco checks them. Triggers on 'best practice', 'every section', 'what should this page have', 'make it great', 'section by section', 'landing page', 'app screens', 'review my UI'.
---

# Section Playbook

**No house style.** A booking site, a dashboard and a portfolio need different things. The team's
standard is not a look; it is knowing the best practice for every section and choosing what serves
this product's goal. Every word the user reads follows `plain-language-brief`.

## 0. Goal first (before any section)

From `brief.md` (and `design-brief.md`, `ux-directive.md` when they exist), write three lines at
the top of the UX Directive:
1. **Who** uses it (`audience-design`) and on what device.
2. **The one job** the product must get them to do (book, buy, sign up, read, hire, track).
3. **The feeling** the user asked for, in their words (calm, bold, playful, trusted, premium).

Then list the product's sections, and for each one pick from the map below only what serves the
job and the feeling. Pick the visual style last: `design-directions` when there is no reference,
`quiet-premium` when the feeling is calm or premium and the product is a portfolio or small
product site, `ui-craft` for a named brand reference. A style never overrides the job.

## 1. The section map

| Section | What great looks like | Skills |
|---|---|---|
| Navigation and header | 5 items or fewer in the user's words; current page shown; search when content is large | `information-architecture`, `ux-writing` |
| First screen (hero) | Says what it is and for whom in one line, one main action, real product or person visible, no loading gate | `ui-ux-psychology`, `impeccable`, `search-visibility` |
| Proof | Real names, numbers, logos and results near the main action; never invented | `ui-ux-psychology` (Truth Gate) |
| Features and how it works | Show, don't tell: real screens or short clips; 3 to 5 points that answer "what do I get" | `huashu-design`, `emil-design-eng` |
| Pricing | One recommended plan, honest anchor, what each plan includes, price shown before sign-up | `ui-ux-psychology` |
| Forms, sign-up, checkout | Fewest fields, smart defaults, clear errors that say how to fix, no double submit, progress on multi-step | `ui-ux-psychology`, `ux-writing`, `frontend-data-safety` |
| Onboarding | First useful result in under a minute; sample data instead of an empty start | `information-architecture`, `ui-ux-psychology` |
| Dashboards and data | The decision first, numbers with context, the right chart, tables that work on phones | `dashboards-and-data-display` |
| Lists, tables and search | Fast search with debounce, filters in the user's words, clear "no results" with a next step | `frontend-data-safety`, `dashboards-and-data-display` |
| Detail and case-study pages | Problem, decisions, proof with a number, one next action | `quiet-premium`, `ux-writing` |
| Empty, loading and error states | Every list and screen has all three; errors say what happened and what to do | `ux-writing`, `frontend-data-safety` |
| Settings and account | Grouped by task, safe defaults, destructive actions confirmed and undoable | `data-modeling-and-lifecycle`, `ux-writing` |
| AI screens | Streaming, stop, sources, edit and retry, confirmed actions, clear limits | `ai-interface-design` |
| Footer and contact | Real contact details, legal links, one way to reach a human | `search-visibility` |
| Phone navigation | Labelled items, 44px targets, thumb reach, safe areas; folding phones handled | `responsive-layout-and-sizing`, `foldable-and-dual-screen` |
| Colour, type and dark mode | Tokens by job, contrast checked, fonts chosen for this audience | `color-system`, `font-and-palette`, `dark-light-toggle` |
| Motion | A few named curves, motion that explains, one signature detail at most, reduced motion respected | `emil-design-eng`, `review-animations` |
| Speed | Right rendering per route, small scripts, right-sized images | `rendering-strategy`, `main-thread-performance`, `performance-testing` |

Not every product has every section. Never add a section the job does not need.

## 2. Finish checks (every build with screens)

Franco runs these in the verify loop; each failure is a P1 finding for the owner.

| # | Check | Pass when |
|---|---|---|
| F1 | Readable text | Every text, greys and labels included, passes 4.5:1 (3:1 at 24px and up) |
| F2 | Tappable | Every phone target is 44px or more; phone navigation has text labels |
| F3 | Nothing overlaps | No element covers another at 320, 390, 768, 1024, 1440 and 2560px, fixed and floating pieces included |
| F4 | Reduced motion is total | With reduce motion on, nothing slides or scales, and clips stop or show a still frame |
| F5 | Visible focus | Every link, button and field shows a designed focus ring and works by keyboard |
| F6 | Right-sized media | Images sized for phones, clips load only in view with a poster frame |
| F7 | No empty first screen | The first screen shows the product, never a gate or a blank loader |
| F8 | Every state exists | Each list and screen has its empty, loading and error state |
| F9 | Own look | No stock UI-kit tokens left; colours and fonts come from `look.md` |
| F10 | Goal reachable | The one job from section 0 can be done start to finish on a phone |
