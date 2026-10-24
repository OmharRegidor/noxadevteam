---
name: color-system
description: This skill should be used by Gemini when turning a chosen palette into a working colour system, and by Jazelei when building it, so colour is used on purpose across every screen and mode - a visual-weight budget (neutrals most, brand second, accent rare; the 60-30-10 rule for marketing pages), OKLCH colour scales with even steps, three token layers (palette, meaning, component) named by job not by shade, state colours, dark mode designed as its own palette, contrast checked (WCAG 2.2, with APCA as a second check for dark mode), colour never the only signal, and colour meaning checked per culture and audience. Works with font-and-palette, which picks the palette. Triggers on 'colour system', 'color system', 'colour palette', 'colours look off', 'too many colours', 'brand colours', 'OKLCH', 'colour scale', 'colour tokens', 'semantic colours', 'dark mode colours', '60-30-10', 'contrast', 'accent colour', 'button colour'.
---

# Colour System

`font-and-palette` helps the user **choose** colours. This skill turns the choice into a system
that looks calm, guides the eye, and works in light and dark.

**Who:** Gemini designs the system and the tokens; Jazelei builds them; `palette_check.py` and
`accessibility-testing` check them. Severity: text or controls under the contrast minimum, or colour
as the only signal, is **P1**; colours used outside the tokens is P2.

## 1. Where colour goes (visual weight)

- **Neutrals carry most of the screen** (backgrounds, surfaces, text, borders).
- **The brand colour** marks identity and the main action; **one accent** marks what must be seen
  now. Accents work because they are rare.
- **Marketing pages:** the 60-30-10 rule is a useful budget (about 60% neutral, 30% secondary or
  brand, 10% accent). **Product UI** (apps, dashboards) is usually far more neutral: colour
  mostly on actions, states, selection and data.
- One primary action colour per screen: if everything is coloured, nothing stands out.
- Minimalism: remove a colour before adding one (`design-system-and-handoff` section 5).

## 2. Build scales in OKLCH

- Define each colour as a scale of 10 to 12 steps (50 to 950) in **OKLCH**, so equal steps look
  equally different to the eye (HSL steps do not).
- Hold hue roughly steady, move lightness in even steps, and lower chroma near white and black
  (strong colour at extreme lightness looks garish).
- Neutrals get a slight tint of the brand hue (cool or warm) instead of pure grey, and one neutral
  family is used throughout (`ui-craft` taste rules: no mixing warm and cool greys).
- Write the CSS with `oklch()` and a hex fallback only if the support list needs it
  (`cross-platform-testing`); OKLCH is supported in current Chrome, Edge, Firefox and Safari.

## 3. Three token layers

1. **Palette (reference):** `--blue-600`, `--neutral-100` ... raw values. Components never use them.
2. **Meaning (semantic):** named by job: `--color-bg`, `--color-surface`, `--color-text`,
   `--color-text-muted`, `--color-border`, `--color-primary`, `--color-on-primary`,
   `--color-accent`, `--color-success`, `--color-warning`, `--color-danger`, `--color-info`,
   `--color-focus`, `--color-selected`. These point at palette tokens.
3. **Component (optional, for large systems):** `--button-primary-bg` points at a meaning token.

Dark mode, brand variants and high contrast swap **layer 2 only**; components never change.
Store tokens in the design-token format (`design-system-and-handoff` section 2).

## 4. States

Every interactive colour has hover, pressed, focus, selected and disabled variants (usually one
step darker or lighter on the scale, and disabled at reduced contrast plus a non-colour cue). Focus
rings use their own high-contrast token on every background. Error, warning and success each have
a text colour, a background tint and a border, all passing contrast.

## 5. Dark mode is its own design

- Not inverted light mode: dark grey surfaces (not pure black) with elevation shown by lighter
  surfaces; text slightly off-white; brand and accent colours re-tuned (usually lighter and less
  saturated) so they keep contrast without glowing.
- Images and illustrations checked on dark backgrounds; shadows replaced by surface steps.
- Follow the system setting by default, with a manual switch when the brand wants one
  (`dark-light-toggle` for Zelix builds).

## 6. Contrast, colour blindness and meaning

- **Contrast (WCAG 2.2 AA):** body text 4.5:1, large text (24 px, or 18.66 px bold) 3:1, controls,
  icons and focus rings 3:1, placeholders 4.5:1. Run `font-and-palette`'s `palette_check.py` on
  both modes.
- **Dark mode second check:** WCAG 2 ratios can pass text that still looks weak on dark
  backgrounds; check body text with an APCA calculator as a second opinion (aim for about Lc 75 for
  body text) and fix what looks thin. WCAG 2.2 remains the rule that must pass.
- **Never colour alone:** errors have an icon and text; charts have labels or patterns; links in
  text are underlined.
- **Meaning per culture and audience:** red means danger in most of the world but luck and
  celebration in China; white is associated with mourning in parts of East Asia; green for money
  and "go" is common but not universal. Check the client's markets (`brief.md`). Kids tolerate
  bright, saturated palettes; older adults need stronger contrast (`audience-design`).

## 7. Check

```
Colour system: palette <n> scales (OKLCH) · semantic tokens <n> · light ✓ dark ✓
Contrast WCAG 2.2 AA ✓ (APCA body text Lc <n> in dark) · states ✓ · colour-only signals: none
Visual weight: neutral <n%> / brand <n%> / accent <n%> on <main screen>
```

Sources (checked 24 October 2026): [WCAG 2.2 contrast (W3C)](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html);
[OKLCH in CSS](https://frontendchecklist.io/rules/css/color-oklch);
[Design Tokens Format 2025.10](https://www.designtokens.org/tr/2025.10/) (modern colour spaces and
theming); [APCA](https://git.apcacontrast.com/) (draft method for WCAG 3, used here only as a second
check).
