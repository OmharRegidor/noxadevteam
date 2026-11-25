---
name: quiet-premium
description: This skill should be used only when the user's goal and feeling call for it - a portfolio, personal site, small product page or studio site that must feel premium, calm and hand-made. It is one style recipe, not a house standard (section-playbook decides what each product needs). It is the "quiet premium" recipe studied from a top engineer-designer's portfolio and product sites (Nov 2026) - restraint everywhere, one signature motion detail, show-don't-tell experiments, colour as the link signal, a CV set as a table, an object hero with a two-line headline - plus the extra checks for this style (small script budget, case studies with proof, one calm signature detail). Gemini designs to it, Jazelei builds to it, Franco checks it. Triggers on 'premium', 'feels expensive', 'like a top designer's portfolio', 'portfolio', 'personal site', 'minimal but alive', 'quiet', 'restraint', 'signature detail', 'make it feel hand-made', 'case study page'.
---

# Quiet Premium

A site feels premium when it holds back almost everywhere and spends its effort on one or two
small, playful details that prove craft. This file is the recipe, then the finish checks that make
it better than the work it was studied from. Every word the user reads follows
`plain-language-brief`; nothing here overrides `avoid-ai-tells`, `impeccable`'s craft floor or the
user's design brief.

Studied on 26 Nov 2026 from a premium engineer portfolio and six of its product sites. Learn the
method; never copy anyone's brand, layout, words or assets.

## 1. The recipe (Gemini designs it, Jazelei builds it)

1. **One narrow column, lots of air.** Main text column about 36rem (576px) wide, centred, on a soft
   off-white (around `#f6f6f6`, never pure white) with near-black text (`#0a0a0a`). Nothing on the
   page competes for attention.
2. **One font, two sizes.** Body about 15px, medium weight, slightly tight tracking
   (`-0.03em`), `antialiased`. One larger size for the name or page title. Hierarchy comes from
   colour and position, not from bold or many sizes. Pick the font from `font-and-palette`; the
   stock Inter only when the brief allows it (`avoid-ai-tells`).
3. **Colour is the link signal.** Clickable text is near-black, everything else is grey. Links get
   an underline whose colour fades in on hover (`decoration-transparent` to a grey, 150ms), so the
   page needs no blue and no bold to show what is clickable.
4. **The CV is a table.** Three columns: grey label, near-black value, right-aligned year with
   `tabular-nums`. Sections (Work, Recognition, Contact) are short headings over the same grid.
5. **Show, don't tell.** Two or three short, muted, looping clips of real interactions (an
   ordinary UI made playful) prove skill faster than a services list. Each clip has a one-line
   caption and a link to where it was posted.
6. **One signature detail per site, and it means something.** A single custom piece of motion that
   carries information (scroll progress, reading time, a timeline, a live counter), not decoration.
   It is calm at rest, grows while the user acts, and settles when they stop. Never two.
7. **An object hero for products.** A plain shell with one physical object in the middle that the
   user can touch or click, a heavy rounded two-line headline (short, a promise and a twist), one
   dark pill button, and one small human note ("hey, click me") or a live number.
8. **Real screenshots in a snap row.** Work shown as live-product images in a native horizontal
   row (`snap-x snap-mandatory`, cards about 62vw, rounded, arrow buttons), no carousel library.
9. **Motion tokens, small amounts.** Name the curves once and reuse them:
   ```css
   @theme {
     --ease-out: cubic-bezier(.23, 1, .32, 1);
     --ease-in-out: cubic-bezier(.77, 0, .175, 1);
     --ease-drawer: cubic-bezier(.32, .72, 0, 1);
   }
   ```
   Hover colour 150ms; image grow `scale(1.02)` over 700ms with `--ease-out`; press
   `active:scale-[0.97]`; things that appear fade in from `blur(10px)` and `scale(.9)`. Build and
   review the motion with `emil-design-eng` and `review-animations`.
10. **One plain border detail** is enough texture, for example a thin striped top edge
    (`repeating-linear-gradient(-45deg, ...)`, 10px). No gradients, no glass, no glow.

Stack that fits (check versions with `tech-trial` first): Next.js 16, Tailwind 4, shadcn/ui
re-themed (never left on its stock tokens), Motion (`motion/react`), `next/font`, `next/image`.

## 2. Beat it: the checks (Franco checks, the owner fixes)

The studied work was weak on readable greys, labelled phone navigation, overlaps, reduced motion
and focus. Those are now `section-playbook` finish checks F1 to F10, which every build with screens
passes. On top of them, this style adds:

| # | Check | Pass when |
|---|---|---|
| Q1 | Small script budget | Under 300 KB of JavaScript for a portfolio page; clips under 1.5 MB each (`performance-testing`) |
| Q2 | Case studies with proof | Each project page has the problem, two or three decisions, a short motion clip and a measured result with a number |
| Q3 | One calm signature | Exactly one signature detail, it carries information, it settles when the user stops, and it stops under reduced motion |

A failed check is a P1 finding in the verify loop (`ui-visual` or `clarity`).

## 3. Who uses this

Only when `section-playbook` section 0 says the goal and feeling fit this style.
- **Gemini:** offer it as one of the directions, design to section 1, review against it.
- **Jazelei:** build to section 1 with the tokens; make Q1 true in code.
- **Franco:** run Q1 to Q3 after the `section-playbook` finish checks.
