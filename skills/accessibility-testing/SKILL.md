---
name: accessibility-testing
description: This skill should be used by Franco on every build with screens, and whenever the user asks for an accessibility check, so every web app, site and PWA meets WCAG 2.2 Level AA - an automated axe scan in Playwright on every page and state, plus the manual checks automation cannot do (keyboard only, screen reader with VoiceOver or NVDA, zoom and reflow, focus, target size, motion, forms and errors). Covers the EU Accessibility Act (in force from 28 June 2025) and the WCAG 2.2 criteria. Gemini and Jazelei build to it; Franco tests it. Triggers on 'accessibility', 'a11y', 'WCAG', 'screen reader', 'keyboard navigation', 'axe', 'contrast', 'European Accessibility Act', 'EAA', 'ADA', 'EN 301 549', 'focus order', 'alt text'.
---

# Accessibility Testing

**Target: WCAG 2.2 Level AA** for every screen the team ships. It also meets WCAG 2.1 AA, which
the EU Accessibility Act's harmonised standard (EN 301 549 V3.2.1) still requires until V4.1.1
(which adopts WCAG 2.2) is cited in the EU's Official Journal.

**Automation finds only part of the problems** (estimates range from about 20% to 57%), so every
run has both halves: the automated scan and the manual checks.

**Who:** Franco tests; findings go to Jazelei (code) or Gemini (design). Severity: a blocker that
stops a keyboard or screen-reader user from finishing a goal is **P1** (P0 on the main journey);
other failures are P2.

## 1. Automated scan (every page and state, every run)

Add `@axe-core/playwright` to the project's dev dependencies (the plan approves it), then in the
e2e suite:

```ts
import AxeBuilder from '@axe-core/playwright';

test('<page>: no automatic WCAG 2.2 AA violations', async ({ page }) => {
  await page.goto('/<route>');
  const results = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])
    .analyze();
  expect(results.violations).toEqual([]);
});
```

- Scan each state too: open menus and dialogs, error messages shown, empty and loading states.
- In the verify loop without a test suite, run the same scan with the Playwright tools against the
  running app.
- Fix the cause, never disable a rule; a rule excluded on purpose needs a one-line reason.

## 2. Manual checks (every screen in the plan)

**Keyboard only** (unplug the mouse):
- [ ] Tab reaches every control in a logical order; nothing is skipped or trapped.
- [ ] A visible focus indicator on everything, never hidden behind a sticky header or cookie
      banner (2.4.11 Focus Not Obscured).
- [ ] Enter and Space work on buttons; Escape closes dialogs and menus; focus moves into a dialog
      when it opens and returns to the trigger when it closes.
- [ ] A "Skip to content" link on pages with navigation.

**Screen reader** (VoiceOver on Mac or iPhone; NVDA on Windows; TalkBack on Android):
- [ ] Every image has a fitting alt text (or empty alt if decorative); icons-only buttons have a
      label.
- [ ] Headings form an outline; landmarks (header, nav, main, footer) present.
- [ ] Form fields announce their label, required state and errors; errors are announced when they
      appear (live region) and say how to fix them.
- [ ] Dynamic changes (toasts, loading, results count) are announced.

**Zoom and reflow:**
- [ ] 200% browser zoom: nothing cut off or overlapping.
- [ ] 320 px wide (400% zoom equivalent): no sideways scroll for text content.
- [ ] Text spacing increased (line height 1.5, letter spacing 0.12em): nothing breaks.

**Pointer and motion:**
- [ ] Targets at least 24 by 24 CSS pixels or spaced apart (2.5.8 Target Size Minimum).
- [ ] Anything done by dragging can also be done with a single tap or click (2.5.7).
- [ ] `prefers-reduced-motion` honoured; nothing flashes more than 3 times a second; auto-playing
      motion over 5 seconds can be paused.

**Colour:**
- [ ] Text contrast at least 4.5:1 (3:1 for large text); controls, focus rings and icons 3:1.
- [ ] Colour is never the only signal (errors also have text or an icon).

**Forms and logins (WCAG 2.2):**
- [ ] Information already entered is not asked again in the same process (3.3.7 Redundant Entry).
- [ ] Login needs no puzzle or memory test without an alternative; password managers and paste
      allowed (3.3.8 Accessible Authentication).
- [ ] Help (contact, chat) sits in the same place on every page (3.2.6 Consistent Help).

## 3. Mobile apps

Same goals with the platform tools: VoiceOver (iOS) and TalkBack (Android) on a real device,
Dynamic Type and font scaling at the largest size, touch targets (44 pt iOS, 48 dp Android
guidance), and `accessibilityLabel` on every control.

## 4. Report

```
Accessibility (WCAG 2.2 AA): automated <n> pages/states, <n> violations · manual: keyboard ✓/✗,
screen reader (<which>) ✓/✗, zoom/reflow ✓/✗, targets ✓/✗, contrast ✓/✗
```

When the client is in the EU or sells to EU consumers, say in the final report that the app was
tested against WCAG 2.2 AA and list anything still open.

Sources (checked 24 October 2026): [What's new in WCAG 2.2 (W3C)](https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/);
[Playwright accessibility testing](https://playwright.dev/docs/accessibility-testing);
[EN 301 549 V4.1.1 (Deque)](https://www.deque.com/blog/en-301-549-v4-1-1-is-final-what-changed-what-it-means-and-what-you-should-do/);
[EAA testing guide](https://sota.io/blog/eaa-testing-audit-guide-automated-manual-accessibility-testing-stack-2026).
