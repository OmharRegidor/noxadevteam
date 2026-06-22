# RTL (Right-to-Left) Support Reference

Implementation guide for Arabic, Hebrew, and Urdu language versions.

## Table of Contents

1. [RTL Basics](#1-rtl-basics)
2. [CSS Logical Properties](#2-css-logical-properties)
3. [Layout Flipping](#3-layout-flipping)
4. [Bidirectional Content](#4-bidirectional-content)
5. [RTL Checklist](#5-rtl-checklist)

---

## 1. RTL Basics

### HTML Setup

```html
<html lang="ar" dir="rtl">
```

Both `lang` and `dir` are required. `lang` tells the browser the language for hyphenation, spell check, and font selection. `dir` tells the browser to flip the layout.

### What Flips Automatically

When `dir="rtl"` is set, the browser automatically:
- Right-aligns text
- Reverses the order of inline elements
- Mirrors `text-align: start` and `text-align: end`
- Adjusts CSS logical properties (`margin-inline-start`, etc.)

### What Does NOT Flip Automatically

- Flexbox `flex-direction: row` (stays left-to-right unless reversed)
- Absolute/fixed positioning (`left`, `right` values)
- CSS `margin-left`, `margin-right`, `padding-left`, `padding-right`
- Border-radius corners
- Background-position values
- Transform translate values
- SVG and icon directions (arrows, chevrons)

---

## 2. CSS Logical Properties

Logical properties automatically adapt to `dir="rtl"`. Use these instead of physical properties wherever possible:

| Physical (LTR only) | Logical (LTR + RTL) |
|---|---|
| `margin-left` | `margin-inline-start` |
| `margin-right` | `margin-inline-end` |
| `padding-left` | `padding-inline-start` |
| `padding-right` | `padding-inline-end` |
| `border-left` | `border-inline-start` |
| `border-right` | `border-inline-end` |
| `left` | `inset-inline-start` |
| `right` | `inset-inline-end` |
| `text-align: left` | `text-align: start` |
| `text-align: right` | `text-align: end` |
| `float: left` | `float: inline-start` |
| `float: right` | `float: inline-end` |
| `border-radius: 8px 0 0 8px` | `border-start-start-radius: 8px; border-end-start-radius: 8px` |

### Example Migration

```css
/* BEFORE (only works LTR) */
.card {
  margin-left: 16px;
  padding-right: 24px;
  text-align: left;
  border-left: 3px solid var(--accent);
}

/* AFTER (works LTR + RTL) */
.card {
  margin-inline-start: 16px;
  padding-inline-end: 24px;
  text-align: start;
  border-inline-start: 3px solid var(--accent);
}
```

### Browser Support

CSS Logical Properties have 95%+ support in modern browsers. Safe to use for all Zeta builds.

---

## 3. Layout Flipping

### Flexbox Layouts

Flexbox `row` direction does NOT reverse automatically in RTL. For layouts that should mirror:

```css
/* Option 1: Use logical properties (modern) */
.nav-content {
  display: flex;
  flex-direction: row; /* This stays the same in RTL */
}

/* If you need logo-left / CTA-right in LTR, and logo-right / CTA-left in RTL: */
html[dir="rtl"] .nav-content {
  flex-direction: row-reverse;
}

/* Option 2: Let the browser handle it by NOT using flex-direction at all */
/* Inline-flex items follow document direction naturally */
```

### Grid Layouts

CSS Grid respects `dir="rtl"` naturally for `grid-template-columns`. Columns flow right-to-left. No override needed.

### Absolute/Fixed Positioned Elements

Replace `left`/`right` with logical equivalents:

```css
/* BEFORE */
.badge {
  position: absolute;
  top: 8px;
  right: 8px;
}

/* AFTER */
.badge {
  position: absolute;
  top: 8px;
  inset-inline-end: 8px;
}
```

### Icons and Arrows

Directional icons (arrows, chevrons, back buttons) should flip in RTL:

```css
html[dir="rtl"] .arrow-icon,
html[dir="rtl"] .chevron-icon {
  transform: scaleX(-1);
}
```

Do NOT flip:
- Checkmarks
- Close (X) icons
- Plus/minus icons
- Non-directional icons (phone, email, location pin)
- Logos

### Sticky Bar

The sticky footer bar from the sticky-footer-bar skill needs minor RTL adjustment:

```css
html[dir="rtl"] .sticky-bar-inner {
  flex-direction: row-reverse;
}

html[dir="rtl"] .sticky-bar-arrow {
  transform: scaleX(-1);
}
```

---

## 4. Bidirectional Content

When RTL pages contain LTR content (English words, numbers, URLs), use the `bdi` or `bdo` elements:

```html
<!-- Isolate LTR content within RTL text -->
<p>للحجز، اتصل على <bdi>+65 8123 4567</bdi></p>

<!-- Brand names stay LTR -->
<p>مرحبًا بكم في <bdi>Smile Dental</bdi></p>
```

### Numbers

Numbers display correctly in RTL without special handling. The browser renders them left-to-right within the RTL flow.

### URLs and Email Addresses

URLs and emails are always LTR. Wrap them in `<bdi>`:

```html
<a href="mailto:hello@smiledental.sg"><bdi>hello@smiledental.sg</bdi></a>
```

---

## 5. RTL Checklist

- [ ] `<html lang="ar" dir="rtl">` set correctly
- [ ] All physical margin/padding replaced with logical properties
- [ ] All `left`/`right` positioning replaced with `inset-inline-start`/`end`
- [ ] Text alignment uses `start`/`end` not `left`/`right`
- [ ] Flexbox layouts flipped where needed
- [ ] Directional icons (arrows, chevrons) flipped with `scaleX(-1)`
- [ ] Non-directional icons NOT flipped
- [ ] Brand names and English content wrapped in `<bdi>`
- [ ] Phone numbers and URLs wrapped in `<bdi>`
- [ ] Sticky bar inner layout flipped
- [ ] Navigation layout correct in RTL
- [ ] Tested at 375px width in RTL mode
- [ ] No horizontal scrollbar in RTL mode
- [ ] Form inputs correctly aligned in RTL
