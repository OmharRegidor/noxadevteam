---
name: audience-design
description: This skill should be used by Gemini (and Jazelei when building) on every product with screens, right after the target user is known, so the design fits who will actually use it - young children by age group (3 to 5, 6 to 8, 9 to 12), teens, general adults, busy professionals and power users, older adults, people with low reading levels or on low-end phones, and other cultures and languages - with concrete settings per audience for text size, touch target size, density, words, icons, colour, motion, steps, feedback and safety (no ads, tricks or data collection aimed at kids). Triggers on 'for kids', 'children app', 'education app', 'for seniors', 'older adults', 'elderly', 'teenagers', 'for professionals', 'B2B dashboard', 'power users', 'low literacy', 'target audience', 'who is this for', 'age group', 'design for my users'.
---

# Audience Design

A screen that is perfect for a 30-year-old office worker can be unusable for a 6-year-old or a
75-year-old. Set the design's defaults from the audience before choosing a look.

**Who:** Gemini sets the audience profile in the UX Directive (`ux-directive.md`, from the grill's
"Who and why" and Gemini's discovery); Jazelei builds to it; Franco's simplicity walk and
`accessibility-testing` check it. When several audiences share one product, design for the most
demanding one on the shared screens.

## 1. Write the audience profile (UX Directive)

```
Audience: <primary group> (+ <secondary>) · Age: <range> · Reading level: <basic | general | expert>
Devices: <phone-first | desktop-first | both> · Context: <on the go | at a desk | in a shop | with a parent>
Frequency: <daily | weekly | once> · Settings: text <px>, targets <px>, density <low | medium | high>
```

## 2. Settings by audience

Numbers below are starting points from common practice; platform minimums (Apple 44 pt, Android
48 dp, WCAG 24 px AA and 44 px enhanced) always apply. Test with real users where the plan allows.

| Setting | Young kids (3 to 8) | Kids 9 to 12 and teens | General adults | Professionals, power users | Older adults (65+) |
|---|---|---|---|---|---|
| Body text | 18 to 24 px, short words | 16 to 18 px | 16 px | 14 to 16 px in dense views | 18 px+ and supports zoom |
| Touch target | 60 px+, far apart | 48 px+ | 44 to 48 px | 40 px+ (desktop pointer: 32 px+) | 48 to 60 px, spaced apart |
| Density | very low, one task per screen | low to medium | medium | high (tables, shortcuts) | low, one thing per screen |
| Words | almost none; pictures and voice | short, friendly | plain | precise domain terms allowed | plain, no jargon, no abbreviations |
| Icons | big, literal, with sound or animation feedback | familiar, with labels | with labels for less common ones | icon-only allowed with tooltips | always with a text label |
| Navigation | linear, big back button, no menus | simple tabs | standard patterns | keyboard shortcuts, search, bulk actions | few levels, always-visible back, no hidden gestures |
| Motion and feedback | playful, immediate, audible | lively but quick | subtle | minimal, fast | minimal, never time-limited |
| Errors | impossible to make (constrain input) | friendly, show how to fix | clear | concise | clear, calm, how to fix, undo |

## 3. Kids (and their parents)

- **Ages 3 to 5:** tapping and swiping only; no reading needed; big pictures, audio prompts and
  immediate feedback; no text input.
- **Ages 6 to 8:** simple taps, clicks and a few words; short instructions read aloud as an option.
- **Ages 9 to 12:** can read and type; still prefer visual and playful; dislike being "talked down to".
- **Safety is a rule, not a style:** no ads, no in-app purchase prompts, no dark patterns, no
  chat with strangers by default, no collecting personal data without a parent (COPPA in the US,
  GDPR's child consent rules in the EU, and local equivalents; Bryl confirms the law in the grill).
  Parent areas sit behind a parent gate (a question a young child cannot answer).
- Bright colour is fine, but contrast rules still apply; never colour as the only signal.

## 4. Older adults

- Bigger text by default, and the layout must survive 200% zoom and the system's largest text
  (`accessibility-testing`).
- Every icon has a text label; buttons look like buttons (visible borders or fills), links are
  underlined.
- One task per screen, few choices, no time limits, no auto-advancing carousels, no gestures that
  are the only way to do something (long-press, swipe-to-delete without a button).
- Confirm before anything that cannot be undone; offer undo after.
- Logins without memory tests: passkeys, magic links as recovery, password managers allowed
  (`appsec-baseline`).
- Phone numbers and help visible; they are often preferred over chat.

## 5. Professionals and power users

- Information density is a feature: tables with sorting and filters, compact rows, keyboard
  shortcuts, bulk actions, saved views (`dashboards-and-data-display`).
- Speed beats delight: minimal motion, no confirmation for reversible actions (use undo).
- Respect expert vocabulary from the brief, but keep labels consistent.

## 6. Low reading levels, low-end phones, other cultures

- Plain words (`ux-writing`), icons with labels, examples instead of explanations.
- Light pages for slow networks and cheap phones (`performance-testing` budgets on a mid-range
  Android phone).
- Languages: room for 30 to 40% longer text, right-to-left mirroring, local date, number and
  currency formats; colour meanings checked for the market (`color-system` section 6).

## 7. Check

- Gemini's mockup review states the audience row it used and any exception.
- Franco's simplicity walk role-plays the audience (a 7-year-old, a 70-year-old), not a developer.
- Report: `Audience: <group> · text <px> · targets <px> · density <level> · safety rules: <n/a | applied>`.

Sources (checked 24 October 2026): [NN/g: designing for children](https://www.nngroup.com/videos/designing-children/)
(ages 3 to 12 in three groups); [UXmatters: UX design for kids](https://www.uxmatters.com/mt/archives/2020/01/ux-design-for-kids-key-design-considerations.php);
[UX Collective: interface design for older adults](https://uxdesign.cc/a-guide-to-interface-design-for-older-adults-31109468d46d);
[W3C: Target Size (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).
Per-audience sizes are common practice from these guides, not one official standard.
