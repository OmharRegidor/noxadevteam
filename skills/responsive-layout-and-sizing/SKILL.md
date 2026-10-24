---
name: responsive-layout-and-sizing
description: This skill should be used by Gemini when designing and by Jazelei when building any screen that runs on phones and computers, so it is well organized on mobile and polished on the web - touch and click target sizes per platform and audience (WCAG 24 px and 44 px, Apple 44 pt, Android 48 dp), a button size scale, 4 and 8 px spacing, a fluid type scale with clamp(), mobile-first layouts with breakpoints set by content, container queries for components, thumb-reach and bottom navigation on phones, safe areas, and the layout patterns that work on each size (single column, sidebar, grid, bento, tables). Triggers on 'responsive', 'mobile view', 'desktop view', 'looks bad on mobile', 'button size', 'touch target', 'tap target', 'spacing', 'type scale', 'font size', 'breakpoints', 'container queries', 'mobile-first', 'bottom navigation', 'thumb zone', 'safe area', 'layout grid', 'bento grid'.
---

# Responsive Layout and Sizing

Design the phone screen first, then let it grow. Size everything people touch for fingers, and
everything people read for their eyes and distance.

**Who:** Gemini sets the system in the mockup; Jazelei builds it with tokens; Franco checks with
`cross-platform-testing` (widths 320, 390, 768, 1280, 1440) and `accessibility-testing`. Severity:
a target under the minimum, sideways scroll on a phone, or text too small to read is **P1**; spacing
or sizes outside the scale is P2.

## 1. Target sizes

| Rule | Minimum |
|---|---|
| WCAG 2.2 AA (2.5.8) | 24 × 24 CSS px, or enough spacing around a smaller target |
| WCAG 2.2 AAA (2.5.5) and the team's default for touch | 44 × 44 CSS px |
| Apple (iOS, iPadOS) | 44 × 44 pt |
| Android (Material) | 48 × 48 dp |
| Kids and older adults | larger (`audience-design`) |

The visible button can be smaller than the target (an icon inside a 44 px hit area); keep at least
8 px between neighbouring targets on touch screens.

## 2. Button scale

| Size | Height (desktop pointer) | Height (touch) | Use |
|---|---|---|---|
| Small | 32 px | 40 px (44 px hit area) | dense tables, toolbars |
| Medium (default) | 40 px | 44 to 48 px | most actions |
| Large | 48 px | 52 to 56 px | the main call to action, kids and older-adult audiences |

- One primary button per screen or section; secondary and tertiary styles for the rest.
- On phones, primary actions in forms and checkout are full width at the bottom, within thumb
  reach; on desktop they size to their label and sit where the eye ends (right or below the form).
- Labels are verbs (`ux-writing`); icon-only buttons have an accessible name and a tooltip on
  desktop.

## 3. Spacing and type scales

- **Spacing:** a 4 px base with an 8 px rhythm (4, 8, 12, 16, 24, 32, 48, 64, 96). Related things
  close, groups separated by larger steps; padding inside components from the same scale.
- **Type:** a modular scale (ratio about 1.2 on phones, up to 1.25 to 1.333 on desktop) with fluid
  sizes: `font-size: clamp(1rem, 0.95rem + 0.25vw, 1.125rem)` for body, larger ranges for headings.
  Body text 16 px minimum on phones (also stops iOS zooming into inputs); line height 1.5 for body,
  1.1 to 1.25 for large headings; line length 45 to 75 characters.
- All sizes in `rem` so the user's text size setting works.

## 4. Mobile-first layouts

- Write base styles for the smallest screen; add `min-width` media queries as space grows.
- **Breakpoints where the content breaks**, not at device names. A common starting set:
  640, 768, 1024, 1280, 1536 px (Tailwind's defaults), adjusted per design.
- **Container queries** (`@container`) for components that live in different widths (a card in a
  sidebar and in a grid), so they adapt to their own box, not the window.
- Use `svh`/`dvh` instead of `vh` for full-height sections on phones; respect safe areas
  (`env(safe-area-inset-*)`) under notches and home indicators.
- No sideways scroll at 320 px; tables become cards or scroll inside their own box with a visible
  hint (`dashboards-and-data-display`).

## 5. Patterns per size

| Need | Phone | Tablet | Desktop |
|---|---|---|---|
| Main navigation (3 to 5 places) | bottom tab bar | bottom bar or side rail | top bar or sidebar |
| Many sections | menu sheet or a "More" tab | side rail | sidebar |
| Content list + detail | list, then a detail screen | list and detail side by side when wide | list and detail side by side |
| Feature sections (marketing) | stacked cards | 2 columns | grid or bento (6 to 9 tiles) |
| Forms | one column, full-width fields | one column, comfortable width | one column (max about 640 px), or two for short related fields |
| Filters | a sheet from a button | a sheet or a side panel | a side panel |
| Main action | bottom, full width, thumb reach | bottom or top right | where the flow ends |

- **Thumb reach:** on phones, frequent actions in the lower half; destructive actions away from
  the most-tapped spots.
- Gestures always have a visible alternative (`accessibility-testing`).
- Foldables (iPhone Duo, Galaxy Z Fold and Flip, Pixel Fold): outer, inner and part-way poses per
  `foldable-and-dual-screen`.
- Android window size classes are a useful second reference: compact under 600 dp, medium 600 to
  839, expanded 840 and up (check Material's current page for the larger classes).

## 6. Check

- Mockup and build compared at 320, 390, 768, 1280 and 1440: nothing cut off, overlapping or
  scrolling sideways; targets measured on touch widths.
- Report: `Targets ≥ <px> ✓ · button scale ✓ · spacing scale ✓ · type fluid ✓ · breakpoints <list>
  · container queries <n> · bottom nav ✓/n/a · safe areas ✓`.

Sources (checked 24 October 2026): [W3C: Target Size (Minimum) 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
and [Target Size (Enhanced) 2.5.5](https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html);
[Apple Human Interface Guidelines: Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)
(44 × 44 pt); [Material 3: touch targets and window size classes](https://m3.material.io/)
(48 × 48 dp); [MDN: container queries](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_containment/Container_queries).
Check Apple's and Google's live pages for any newer platform detail before relying on it.
