---
name: avoid-ai-tells
description: HARD RULE for every agent before anything ships - UI, words or code. Bans as defaults the patterns that make work look AI-generated - in design (purple or indigo gradients, gradient headline text, Inter and the second-wave AI fonts, untouched shadcn and Tailwind defaults, the centered pill-badge hero, three icon cards, rounded-2xl shadow blur everywhere, sparkle icons, cream and terracotta or black and acid-green fallbacks), in writing (delve, seamless, elevate, unlock, it is not X it is Y, em dashes, bold-label and emoji bullets) and in code (comments that restate code, try/catch around code that cannot fail, single-use abstractions, any casts, placeholder data). scripts/scan.py finds them in files. An item ships only when the brief asks for it, with the reason written down. Triggers on 'looks AI generated', 'AI slop', 'generic', 'looks like every other site', 'sounds like ChatGPT', 'AI tells', 'de-slop', 'anti-slop'.
---

# Avoid AI Tells (hard rule)

Models default to the average of everything they have seen, so AI-built work converges on the same
fonts, colours, layouts, words and code habits. Clients notice, and it makes their product look
like a template. **Nothing on this list ships as a default.**

**The rule:** an item below may appear only when `brief.md`, the brand, or the user's own choice
in `font-and-palette` calls for it, and the report says so in one line (`AI-tell kept: <item>,
because <reason>`). Swapping one default for another default (purple to cream-and-terracotta, Inter
to Geist) is still a default: derive choices from the product, its audience and its brand.

**Who:** every agent, on everything it produces. Gemini and Jazelei run section 1 on every screen,
everyone runs section 2 on any text a person reads, Omhar, Jazelei, Android and Gab run section 3
on code, and Franco runs `scripts/scan.py` in the verify loop (each hit is a finding: P2 by default,
P1 on the main page or main journey).

## 1. Design tells

**Colour**
- Purple or indigo gradients fading to blue or pink; Tailwind's untouched `indigo-500`/`violet`
  as the primary; purple glows on buttons.
- Gradient-filled headline text (`bg-clip-text text-transparent` with a gradient).
- Untouched shadcn/ui or Tailwind default palettes and CSS variables.
- The "tasteful" fallbacks: cream or beige with terracotta, brass or espresso; near-black with one
  acid-green or lime accent; an emerald fallback; everything monochrome with mono type.
- Dark background with a coloured mesh or aurora blob behind the hero.
- Muted grey text that fails contrast.
- Fix: the palette comes from `font-and-palette` research and `color-system`, with a role for
  each colour.

**Type**
- Inter everywhere; Roboto or the system font stack as the only choice.
- The second-wave AI defaults: Geist, Space Grotesk, Instrument Serif, Fraunces (and Satoshi or
  Plus Jakarta Sans when picked without a reason).
- One word of the headline in a different colour, italic serif or gradient.
- All-caps mono labels and eyebrows above every section.
- A font declared in CSS but never loaded.
- Fix: fonts chosen by `font-and-palette` for this audience and category; the default lists in
  `ui-craft` are starting points for research, never a default pick.

**Layout**
- Centered hero: pill badge, big headline, one-line subhead, two buttons, a gradient behind.
- Three (or six) cards with an icon in a rounded square, a title and two lines each.
- The stock section order: hero, logo strip, features, stats, testimonials, pricing, FAQ, CTA,
  four-column footer.
- Three pricing tiers with the middle one glowing "Most popular".
- Decorative 01 / 02 / 03 numbering, fake macOS window dots, div-built fake screenshots.
- Fix: open with the product's most characteristic thing (the real product, the real result, the
  real place) and build the page around it (`information-architecture`, `ui-craft`).

**Components and effects**
- `rounded-2xl shadow-lg` (or `shadow-xl`) and `backdrop-blur` on every card; glassmorphism by
  reflex.
- The same border radius and padding on every element.
- Stock Aceternity or Magic UI effects (beams, spotlights, meteors, marquee logos) dropped in.
- Missing focus states.
- Fix: radius, shadow and blur only where the design system gives them a purpose
  (`design-system-and-handoff`).

**Motion**
- The same fade-up on scroll for every section; bounce easing; count-up numbers; infinite
  floating blobs; animation that ignores reduced motion.
- Fix: motion only to explain a change (`design-system-and-handoff` section 8).

**Icons and imagery**
- The Lucide set used everywhere with default stroke; the sparkle icon (✨) as the symbol for AI
  or "magic"; arrows on every button.
- Placeholder avatars, AI-generated people, 3D blobs, abstract gradient orbs, generic stock
  photos.
- Fix: one icon set chosen for the brand, used consistently; real photos of the client's product,
  place and people, or illustration made for the brand.

**Words on the UI**
- "Get started", "Learn more", "Elevate your...", "Unlock the power of...", "Seamless",
  "Powerful", "Revolutionize", "Supercharge", "Build the future", "Welcome to...".
- Invented testimonials, logos, user counts or ratings (`ui-ux-psychology` Truth Gate).
- Fix: `ux-writing`: say what the product does and what happens next, with real numbers.

## 2. Writing tells (any text a person reads: UI, reports, docs, client messages, commits)

**Words** (one may be fine; a cluster is a tell): delve, tapestry, testament, pivotal, crucial,
underscore, showcase, foster, bolster, garner, boast, vibrant, nestled, realm, landscape,
navigate (figurative), journey (figurative), seamless, robust, leverage, elevate, empower, unlock,
unleash, supercharge, streamline, game-changer, cutting-edge, state-of-the-art, next-level,
transformative, revolutionize, holistic, synergy, paradigm, ever-evolving, in today's fast-paced
world, at the end of the day.

**Constructions**
- "It's not X, it's Y" and "Not only X but also Y" against a claim nobody made.
- Lists of three by reflex ("fast, secure, and scalable").
- "Serves as", "stands as", "acts as" instead of "is".
- Trailing "-ing" phrases that add nothing ("..., highlighting its importance").
- Inflated significance ("a testament to", "setting the stage for", "a key turning point").
- Vague authority ("experts say", "studies show") without a source.
- Openers and closers that say nothing: "Great question", "Certainly!", "In conclusion", "In
  summary", "I hope this helps", "Let me know if you have any questions", "Feel free to".

**Formatting**
- Em dashes (banned in copy by the team's rules; use a full stop, comma or colon).
- Every bullet starting with a bold label and a colon.
- Emoji as bullets or section decoration (🚀 Features, ✅ Done).
- Title Case Headings; too many headings for a short text; bold scattered through sentences.
- Tables for things that are one sentence.
- Fix: `plain-language-brief` and `ux-writing`: answer first, plain words, specific facts.

## 3. Code tells

- Comments that restate the code (`// increment i`, `// return the result`), or more comment than
  the surrounding file uses.
- `try/catch` around code that cannot throw, or a catch that logs and swallows the error.
- Null checks on values the types already guarantee; re-validating input already validated at the
  edge.
- One-implementation interfaces, factories and wrappers that only forward a call; helper files for
  one use.
- `any`, `as unknown as`, `@ts-ignore` to silence the compiler.
- Generic names (`data`, `result`, `handleClick2`, `utils2.ts`, `helper`), and names that do not
  match the project's conventions.
- Placeholder data and TODOs left in shipped code (`John Doe`, `Lorem ipsum`, `example.com`,
  `// TODO: implement`).
- `console.log` debugging left behind; unused imports and dead branches.
- README files with emoji headings, badge walls, and a generic "Features / Tech Stack / Getting
  Started" template that says nothing specific.
- Fix: match the file's existing style; `backend-structure`, `typescript-best-practices`,
  `dead-code-detector`, the Completion Mandate's `/simplify`.

## 4. The scan

Run the scanner on the files a run changed (the verify loop does this through Franco):

```
python3 <plugin>/skills/avoid-ai-tells/scripts/scan.py <paths...>
```

It reports each hit with file, line and rule ID. It finds patterns, not taste: a clean scan does
not mean the design is good, and a hit with a written reason in the report is allowed. Add
`ai-tell-ok: <rule-id> <reason>` on the line to accept one on purpose.

On UI files, also run the `impeccable` skill's detector, which reads the CSS and the rendered page
(gradient text, AI palettes, contrast and more):

```
<plugin>/skills/impeccable/scripts/impeccable detect <paths or URL>
```

Each hit is a finding at the same severity as a `scan.py` hit.

## 5. Before shipping (every agent)

- [ ] Design: no colour, type, layout, component, motion or icon default from section 1 without a
      written reason.
- [ ] Words: no cluster of section 2 words, no empty openers or closers, no em dashes in copy.
- [ ] Code: no section 3 habits; the scan is clean or every hit is explained.

Sources (checked 24 October 2026): [avoid-ai-design](https://github.com/funboy322/avoid-ai-design)
(a 67-tell catalog including the "tasteful" second-order defaults);
[Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing);
[Why every AI-built website looks the same (Tailwind indigo-500)](https://dev.to/alanwest/why-every-ai-built-website-looks-the-same-blame-tailwinds-indigo-500-3h2p);
[925 Studios: AI slop design tells](https://www.925studios.co/blog/ai-slop-design-tells);
[CodeMySpec: vibe-coded websites look the same](https://codemyspec.com/blog/vibe-coded-websites-look-the-same);
[Stop sounding like AI](https://microcopyexamples.substack.com/p/stop-sounding-like-ai).
These are observations from practitioners, not proof that something is AI-made; the point is to
make every choice on purpose.
