---
name: design-system-and-handoff
description: This skill should be used by Gemini whenever he designs screens that Jazelei or Android will build, so design and code stay one system - design tokens in the W3C Design Tokens format (stable 2025.10) shared by the mockup and the code, every component state designed (default, hover, focus, pressed, disabled, loading, error, empty, success), a handoff spec Jazelei builds from without guessing, the current platform design languages (Apple Liquid Glass from iOS 26, Google Material 3 Expressive) used correctly, minimalism as a method, a check of each trend for whether it will last, motion rules, and a heuristic review plus a quick usability test. Triggers on 'design system', 'design tokens', 'component states', 'handoff', 'design spec', 'Figma to code', 'Liquid Glass', 'iOS 26 design', 'Material 3', 'Material You', 'Material Expressive', 'minimalism', 'minimal design', 'design trends', 'microinteractions', 'animation guidelines', 'usability review', 'heuristic evaluation', 'usability test'.
---

# Design System and Handoff

Gemini and Jazelei work as one: the same tokens, the same component list, every state drawn, and a
spec that leaves nothing to guess. This is how the mockup the user approved becomes the screen they
get.

**Who:** Gemini owns the system and the spec; Jazelei builds from it and reports any gap back
instead of improvising; Gemini's visual lane compares build and mockup (verify loop).

## 1. Start from what exists

- A project with its own tokens and components: use and extend them (`code-reuse-auditor`).
- A new project: the fonts and colours from `look.md` (`font-and-palette`), the colour system
  (`color-system`), the sizes (`responsive-layout-and-sizing`), and a component library that fits
  the stack (shadcn/ui on Radix for React and Tailwind is the team's default; 21st for patterns,
  `ui-craft` section 4).

## 2. Tokens: one source for design and code

- Tokens for colour, type, spacing, radius, shadow/elevation, motion durations and easing, and
  breakpoints, in the **W3C Design Tokens format** (`tokens.json`, version 2025.10: `$value`,
  `$type`, aliases with `{group.token}`, themes for light, dark and brand variants).
- Generate CSS variables and the Tailwind theme from that file (Style Dictionary or the project's
  tool), so a change is made once.
- The mockup uses the same variables (`huashu-design` mockups read them inline).

## 3. Every component, every state

For each component on the plan's screens, the mockup or spec shows: **default, hover (desktop),
focus-visible, pressed/active, disabled, loading, error, and selected** where they apply; for each
screen, its **empty, loading, error, success and partial** states (`plan.md` Test scenarios).
Missing states are where builds look unfinished; Jazelei returns any state not drawn instead of
inventing it.

## 4. The handoff spec (Gemini's Mode E report, per screen)

```
Screen: <name> · Audience: <row from audience-design> · Breakpoints: <list>
Layout: <grid, columns, max width, spacing tokens> · Phone: <pattern> · Desktop: <pattern>
Components: <name → library component or new> · States drawn: <list>
Tokens used: colour <list>, type <list>, spacing <list>, radius, shadow, motion
Content: <real words from ux-writing, or marked sample> · Icons: <set, size, stroke>
Interactions: <what happens on tap, hover, focus, error, success; motion duration and easing>
Accessibility: <focus order, labels, contrast checked, target sizes>
Open questions: <none, or returned to Bryl before the build>
```

## 5. Minimalism as a method

- **Every element must earn its place.** Remove one thing at a time and keep the removal if the
  user can still find, understand and do what they came for; stop when removing more would hide a
  signifier (what is clickable, where you are, what happened).
- Hierarchy from size, weight, spacing and position before colour and decoration.
- Generous whitespace; one primary action per view; consistent alignment on a grid.
- Minimal is not empty: labels on unclear icons, visible buttons, and feedback stay
  (`audience-design` decides how much the users need).

## 6. Trends: use what lasts

Before using a trend (bento grids, oversized type, glass effects, kinetic type, neo-brutalist
borders, scroll-driven motion), answer three questions in the spec:
1. Does it help this audience do the task, or only decorate?
2. Does it still pass contrast, readability, performance and reduced-motion rules?
3. Will it look dated in two years, and is the brand fine with that?
A trend that fails any answer stays out. `ui-craft` taste rules already ban common AI-template
looks.

## 7. Platform design languages (apps and app-like sites)

- **Apple (iOS 26 and later): Liquid Glass.** A translucent material for the **navigation and
  control layer** (tab bars, toolbars, floating controls), not for content. Use the system
  components so it adapts automatically; avoid glass on glass; keep text over glass legible; respect
  Reduce Transparency, Increase Contrast and Reduce Motion.
- **Google: Material 3 Expressive.** More expressive shape, colour, type and motion on top of
  Material 3; use the platform components (Jetpack Compose Material 3) and dynamic colour where the
  brand allows.
- **React Native and cross-platform apps:** follow each platform's navigation and control
  conventions (back behaviour, tab placement, sheets), with one brand look on top.
- **Websites:** take ideas, not imitations: a website should look like the client's brand, not
  like iOS or Android.
- Check the live Apple Human Interface Guidelines and Material pages with Context7 or the web before
  using a detail (`tech-trial`); both change each year.

## 8. Motion

- Motion explains (where something came from, what changed, that an action worked); it never
  delays the task.
- Durations: 100 to 200 ms for small feedback (button press, toggle), 200 to 300 ms for panels and
  sheets, up to about 400 ms for large page transitions; ease-out for entering, ease-in for leaving.
- Animate `transform` and `opacity` (`main-thread-performance`); respect `prefers-reduced-motion`.
- Microinteractions for feedback: a pressed state, a check after saving, a subtle shake on a wrong
  code (with a text error too).

## 9. Review and a quick usability test

- **Heuristic review** of the mockup before approval, against Nielsen's 10 usability heuristics
  (visibility of status, match with the real world, user control and undo, consistency, error
  prevention, recognition over recall, flexibility, minimalist design, error recovery, help).
  Each problem is a note in the Mode E report.
- **Quick usability test** when the plan has time (T2+ or a new product): 3 to 5 people from the
  audience try the main task on the mockup or build; note where they hesitate or fail, fix the top
  issues. Franco's simplicity walk covers it when real users are not available.

Sources (checked 24 October 2026): [Design Tokens specification 2025.10](https://www.designtokens.org/tr/2025.10/)
(first stable version, 28 October 2025); [Apple: Liquid Glass](https://developer.apple.com/documentation/technologyoverviews/liquid-glass);
[Material 3](https://m3.material.io/); [NN/g: 10 usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/);
[Liquid Glass vs Material 3 Expressive](https://orangeloops.com/2025/12/liquid-glass-vs-material-3-expressive-next%e2%80%91gen-ui-design-compared/).
