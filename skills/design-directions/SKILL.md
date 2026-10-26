---
name: design-directions
description: "This skill should be used by Gemini when the user cannot name a site or style they want, asks to see options, or names a style anchor (Linear, Aesop, MUJI, Stripe Press, Pentagram, Apple...). Instead of asking 10 taste questions, Gemini builds one page with 3 genuinely different design directions, each from a different school of design (information architecture, editorial minimal, modern tool, motion-led, brutalist, warm humanist), anchored on a named studio or brand, shown with the user's real headline, type, colours and motion. The user picks one (or mixes two) and the pick is written into design-brief.md, which binds fonts, colours, mockup and build. Includes 25 style recipes with real palettes, type, spacing, motion and signature moves. From ConardLi's web-design-engineer (MIT). Triggers on 'show me directions', 'I don't know what style', 'make something nice', 'give me options', 'which style', 'make it like Linear', 'Aesop feel', 'MUJI', 'style recipe'."
---

# Design Directions

Show three real choices instead of asking abstract taste questions. People who cannot describe
a style can always point at the one that feels right.

**Who:** Gemini builds the page; the main session (the orchestrator, or Gemini in a solo
`/gemini` run) shows it and asks. Inside a pipeline Gemini never asks the user directly.

**When:**
- The grill's design interview ended with "show me 3 directions" (the user had no reference, or
  asked for options).
- The user named an anchor ("make it like Linear"): skip the page, read that one recipe file,
  and write it into `design-brief.md` as the direction.
- Skip it when the user gave screenshots, a Figma file, an existing brand, or an existing app to
  match (`/noxa-extend` keeps the current look unless the user chose a new one).

## 1. Pick 3 directions

1. Read `.noxa/<slug>/inputs/brief.md` (target user, job) and the draft
   `inputs/design-brief.md` (feeling words, dials, story, never-list).
2. Read `references/design-directions.md` (the six schools) and pick **3 schools from 3
   different rows** that fit this user. Never two from the same row: the user could not tell
   them apart.
3. For each school, read **one or two** recipe files from `references/style-recipes/` (start at
   `INDEX.md`; never load all 25). Pick the anchor that fits best.
4. Write each direction as:
   - Name: the school and the anchor ("Editorial minimal, like Aesop")
   - Why it fits: 2 lines, about this user and this job
   - Signature cues: 3 or 4 concrete details (colour, type, layout, motion)
   - One touchstone to look at (a real site or product)
5. Mark the one you recommend and say why in one line.

## 2. Show them on one page

Build `.noxa/<slug>/directions.html` (scratchpad outside a pipeline) with `huashu-design`'s
prototype standard:

- Three panels side by side on a computer, stacked on a phone, labelled 1, 2, 3.
- **The same content in every panel**: the user's real headline, one short paragraph, one
  primary button, one card or list item from the real product. Only the direction changes, so
  the choice is about style, not content.
- Each panel shows: the recipe's palette as swatches with names, its fonts (real fonts,
  embedded with `font-and-palette`'s `scripts/fonts.py embed`, or loaded from Google Fonts),
  its spacing and corner style, and one short motion sample in the direction's motion character
  (played on hover or a "Play motion" button; still under `prefers-reduced-motion`).
- Under each panel: the "why it fits" lines and the signature cues, in plain words.
- No logos, photos or copy taken from the anchor brand. A recipe is a style anchor, not a clone
  (`ui-craft`).
- Check it at 390 px and 1280 px the way `plan-page` checks its page: fonts loaded, no sideways
  scroll, motion sample plays.

## 3. The pick

The main session opens the page (browser, plus a private claude.ai link when the Artifact tool
is available, as `plan-page` does) and asks with `AskUserQuestion`:
"Which direction is closest to what you want?" Options: **1**, **2**, **3**, **Mix two of
them** (the user says which part of which), with the recommended one first.

- **Mix:** confirm it in one plain sentence ("So: the colours of 1 with the layout of 3. Right?").
- **None fit:** ask one narrowing question ("Closer to formal and calm, or playful and loud?"),
  then show 3 fresh directions from rows not shown yet. At most 2 rounds; then recommend one.
- **"You pick":** take the recommended one and mark it "assumed".

Write the result into `design-brief.md` under `## Direction`: the school, the recipe file(s), the
signature moves to keep, the recipe's "Avoid" list, and any mix the user asked for.

## 4. What the pick binds

- **Fonts and colours:** Gemini's Mode F (`font-and-palette`) ranks the recipe's own fonts and
  palette among its candidates and scores fit to the chosen direction. The user still picks;
  `look.md` stays the final word on fonts and colours.
- **Mockup and build:** the signature moves and the Avoid list go into the UX Directive and the
  handoff spec. Franco checks them in the design-match goal (`goal-check`).
- **AI tells:** a recipe may use something `avoid-ai-tells` lists (Linear uses Inter Tight and a
  purple accent). Because the user chose that direction, it ships, and the report says
  `AI-tell kept: <item>, because the user chose the <anchor> direction`. Contrast and
  accessibility always win: run the palette through `font-and-palette`'s
  `scripts/palette_check.py` and fix what fails.

## Notes on the copied reference files

`references/` comes from ConardLi's web-design-engineer skill. Read its words this way in this
team:
- "the main `SKILL.md`" means this file;
- "`brand-spec.md`" means `.noxa/<slug>/inputs/design-brief.md`;
- "Step 2" and "Step 3 design-system declaration" mean the UX Directive, `look.md` and the
  handoff spec (`design-system-and-handoff`).

## Credit

`references/design-directions.md` and `references/style-recipes/` are vendored unchanged from
[ConardLi/garden-skills](https://github.com/ConardLi/garden-skills)
(`skills/web-design-engineer/references/`, commit `2b9a89340b70f632d31c0f1c69fce94a7912423e`,
25 October 2026), MIT license, see `LICENSE.txt` and `NOTICE.md`. This `SKILL.md` is Noxa's own,
adapted from that skill's "Design Direction Advisor" section.
