# Font Loading Reference

Detailed strategies for loading web fonts without harming LCP, CLS, or perceived performance.

## Table of Contents

1. [Font Loading Strategies](#1-font-loading-strategies)
2. [Google Fonts Optimization](#2-google-fonts-optimization)
3. [Self-Hosted Font Setup](#3-self-hosted-font-setup)
4. [Fallback Font Matching](#4-fallback-font-matching)
5. [Variable Fonts](#5-variable-fonts)
6. [Common Mistakes](#6-common-mistakes)

---

## 1. Font Loading Strategies

### Strategy 1: swap (Default for All Builds)

```css
@font-face {
  font-family: 'CustomFont';
  src: url('fonts/custom.woff2') format('woff2');
  font-display: swap;
}
```

**Behaviour:** Text renders immediately in fallback font. When custom font loads, text swaps. This causes a brief Flash of Unstyled Text (FOUT) but ensures LCP is never blocked by fonts.

**Use for:** All Zeta builds. This is the default and should not be changed.

### Strategy 2: optional (For Non-Critical Fonts Only)

```css
@font-face {
  font-family: 'DecorativeFont';
  src: url('fonts/decorative.woff2') format('woff2');
  font-display: optional;
}
```

**Behaviour:** Browser has a very short window (~100ms) to use the custom font. If it is not loaded by then, the fallback font is used for the entire page lifecycle. No swap happens, so zero CLS from font loading.

**Use for:** Decorative fonts that are nice to have but not essential (e.g., a fancy script font used on one heading). Never use for primary body or heading fonts.

### Strategy 3: Preload + swap (For Critical Display Fonts)

```html
<!-- In <head> -->
<link rel="preload" as="font" type="font/woff2"
      href="fonts/display-bold.woff2" crossorigin>
```

```css
@font-face {
  font-family: 'DisplayFont';
  src: url('fonts/display-bold.woff2') format('woff2');
  font-display: swap;
  font-weight: 700;
}
```

**Behaviour:** The font file starts downloading immediately (before CSS is parsed). Combined with `swap`, this minimises the time the fallback font is visible.

**Use for:** The primary display font used in the hero headline (this is often the most visually jarring swap). Only preload ONE font file to avoid bandwidth competition.

---

## 2. Google Fonts Optimization

### Optimal Google Fonts Loading

```html
<!-- Step 1: Preconnect (saves 100-300ms) -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>

<!-- Step 2: Load only what you need, with display=swap -->
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
```

### Weight Selection Guide

Map font weights to their actual usage in the build. Only load what you use:

| CSS Usage | Weight to Load |
|---|---|
| Body text (regular) | 400 |
| Body text (medium emphasis) | 500 |
| Sub-headlines, labels, buttons | 600 |
| Headlines, strong emphasis | 700 |
| Ultra-bold display text | 800 or 900 |

**Typical Zeta build needs:**
- Display font: 500 + 700 (or just 700 if only used for headlines)
- Body font: 400 + 600

That is 3-4 weights across 2 families. Maximum.

### Combining Multiple Families in One Request

Google Fonts supports loading multiple families in a single HTTP request:

```html
<!-- ONE request for both families -->
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
```

This is faster than two separate `<link>` tags because it avoids an extra HTTP round trip.

### Text Subsetting with Google Fonts

If the page only uses Latin characters, you can subset with the `text` parameter for extremely small payloads:

```html
<!-- Load only specific characters (e.g., for a logo or heading) -->
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&text=SmileDental&display=swap" rel="stylesheet">
```

This is useful for:
- Text-based logos in the preloader
- Single decorative headlines
- NOT for body fonts (you need the full character set)

---

## 3. Self-Hosted Font Setup

For builds that self-host fonts (e.g., licensed fonts not on Google Fonts):

### File Structure

```
fonts/
├── display-font-500.woff2
├── display-font-700.woff2
├── body-font-400.woff2
├── body-font-400-italic.woff2
└── body-font-600.woff2
```

### @font-face Declarations

```css
/* Display font */
@font-face {
  font-family: 'DisplayFont';
  src: url('fonts/display-font-700.woff2') format('woff2');
  font-weight: 700;
  font-style: normal;
  font-display: swap;
}

/* Body font - regular */
@font-face {
  font-family: 'BodyFont';
  src: url('fonts/body-font-400.woff2') format('woff2');
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}

/* Body font - regular italic */
@font-face {
  font-family: 'BodyFont';
  src: url('fonts/body-font-400-italic.woff2') format('woff2');
  font-weight: 400;
  font-style: italic;
  font-display: swap;
}

/* Body font - semibold */
@font-face {
  font-family: 'BodyFont';
  src: url('fonts/body-font-600.woff2') format('woff2');
  font-weight: 600;
  font-style: normal;
  font-display: swap;
}
```

### Font Format Priority

Only `woff2` is needed for modern browsers (98%+ support). Include `woff` fallback only if supporting very old browsers:

```css
@font-face {
  font-family: 'CustomFont';
  src: url('fonts/custom.woff2') format('woff2'),
       url('fonts/custom.woff') format('woff'); /* fallback, rarely needed */
  font-display: swap;
}
```

Do NOT include `.ttf`, `.eot`, or `.svg` font formats. They are obsolete and add unnecessary weight.

---

## 4. Fallback Font Matching

The FOUT (Flash of Unstyled Text) is more jarring when the fallback font has very different metrics from the custom font. Choosing a metrically similar fallback reduces CLS.

### Common Pairings

| Custom Font | Good Fallback | Category |
|---|---|---|
| Inter | Arial, Helvetica Neue | Sans-serif |
| Space Grotesk | Arial | Sans-serif |
| DM Sans | Arial, Helvetica | Sans-serif |
| Poppins | Trebuchet MS, Arial | Sans-serif |
| Playfair Display | Georgia | Serif |
| Lora | Georgia | Serif |
| Merriweather | Georgia | Serif |
| Libre Baskerville | Georgia, Times New Roman | Serif |
| JetBrains Mono | Courier New | Monospace |
| Fira Code | Courier New | Monospace |

### Full Fallback Stack Template

```css
/* Sans-serif custom font */
font-family: '[CustomSans]', 'Arial', 'Helvetica Neue', system-ui, -apple-system, sans-serif;

/* Serif custom font */
font-family: '[CustomSerif]', 'Georgia', 'Times New Roman', serif;

/* Monospace custom font */
font-family: '[CustomMono]', 'Courier New', 'Consolas', monospace;
```

### Advanced: Override Fallback Metrics

Modern browsers support `size-adjust`, `ascent-override`, and `descent-override` to fine-tune fallback font metrics:

```css
@font-face {
  font-family: 'Inter Fallback';
  src: local('Arial');
  size-adjust: 107%;
  ascent-override: 90%;
  descent-override: 22%;
  line-gap-override: 0%;
}

body {
  font-family: 'Inter', 'Inter Fallback', sans-serif;
}
```

This reduces CLS from font swap to near-zero. Use tools like [Fontaine](https://github.com/unjs/fontaine) or [Font Style Matcher](https://meowni.ca/font-style-matcher/) to calculate override values.

**Note:** This is an advanced technique. For most Zeta builds, a well-chosen fallback font (Georgia for serif, Arial for sans-serif) with `font-display: swap` is sufficient.

---

## 5. Variable Fonts

Variable fonts contain all weights (and sometimes widths, italics) in a single file. They can be more efficient than loading multiple static files.

### When to Use Variable Fonts

**Use if:** You load 3+ weights of the same family. A single variable font file (~50-100KB) is smaller than 3 separate static files (~30-40KB each).

**Do not use if:** You only need 1-2 weights. Static files will be smaller.

### Google Fonts Variable Loading

```html
<!-- Variable font: loads all weights in one file -->
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400..700&display=swap" rel="stylesheet">
```

Note the `400..700` range syntax instead of `400;500;600;700`. This tells Google Fonts to serve the variable font.

### Self-Hosted Variable Font

```css
@font-face {
  font-family: 'Inter';
  src: url('fonts/Inter-Variable.woff2') format('woff2-variations');
  font-weight: 100 900; /* supports the full range */
  font-style: normal;
  font-display: swap;
}
```

---

## 6. Common Mistakes

### Loading Too Many Fonts
**Problem:** Loading 3+ families or 6+ weights adds 200-500KB and multiple HTTP requests.
**Fix:** Maximum 2 families, 4 weights total. If the design needs more variety, use weight and case (uppercase, letter-spacing) instead of additional families.

### Missing display=swap
**Problem:** Default `font-display: auto` often results in invisible text (FOIT) for up to 3 seconds while fonts load. This destroys LCP.
**Fix:** Always add `&display=swap` to Google Fonts URLs and `font-display: swap` to `@font-face` declarations.

### No Preconnect
**Problem:** Without `preconnect`, the browser waits until it encounters the font CSS to start the DNS/TCP/TLS handshake with the font server. This adds 100-300ms.
**Fix:** Always include `preconnect` hints for `fonts.googleapis.com` and `fonts.gstatic.com` before the font `<link>`.

### Preloading Too Many Font Files
**Problem:** Each `preload` competes for bandwidth during the critical loading phase. Preloading 4 font files delays everything.
**Fix:** Preload at most 1 font file (the bold display font for the hero headline). Let the browser handle the rest normally.

### Using Faux Bold/Italic
**Problem:** Not loading the bold or italic weight and relying on the browser to synthesise it. Synthesised bold looks thicker and shifts text metrics, causing CLS.
**Fix:** Load every weight you reference in CSS. If you use `font-weight: 600`, load the 600 weight file.

### Icon Fonts
**Problem:** Loading an entire icon font (Font Awesome, Material Icons) for a few icons adds 100-300KB.
**Fix:** Use inline SVGs for icons instead. They are smaller, more flexible (can be styled with CSS), and do not cause font-loading CLS. If an icon font is absolutely needed, subset it to include only the icons used.
