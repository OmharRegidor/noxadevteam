---
name: web-performance
description: Zelix-only skill used by the /noxadevteam:zelix workflow for Zelix client builds; do not auto-apply to general noxadevteam /noxa-build or non-Zelix projects. Implements Core Web Vitals and performance best practices for all website and landing page builds. Use this skill when building any client website, landing page, or HTML page. Covers image optimization (lazy loading, responsive images, explicit dimensions), font loading (font-display swap, preload, fallback stacks), CSS/JS optimization (defer/async, no render-blocking), and resource hints (preconnect, preload, dns-prefetch). Use with zeta-web-standards, seo-aeo, frontend-design, and all other landing page skills. Triggers on 'performance', 'page speed', 'Core Web Vitals', 'LCP', 'CLS', 'INP', 'lazy loading', 'image optimization', 'font loading', 'render blocking', 'Lighthouse', 'PageSpeed Insights', or when building any client website or landing page even if performance is not explicitly mentioned.
---

# Web Performance

This skill implements Core Web Vitals optimization and performance best practices for every client website and landing page build. Poor performance directly harms SEO ranking (Google uses Core Web Vitals as a ranking signal) and user experience (53% of mobile users abandon pages that take over 3 seconds to load).

Read this entire file before writing any frontend code. Apply alongside zeta-web-standards and seo-aeo.

## Where This Sits in the Build Pipeline

```
Design System Selector → Pattern Reference → HTML Scaffold
  → zeta-web-standards (layout, typography, spacing)
  → seo-aeo (structured data, meta, AEO content)
  → THIS SKILL (performance)                         ← you are here
  → frontend-design (creative layer)
  → animated-components (motion)
  → preloader
  → sticky-footer-bar
  → self-review pass
```

Performance rules should be baked in from the start, not bolted on at the end. Every image tag, font import, and script inclusion should follow these rules from the first line of code.

## 1. Core Web Vitals Targets

These are Google's three performance metrics that directly affect search ranking. Every build must target "Good" scores.

| Metric | What It Measures | Good | Needs Work | Poor |
|---|---|---|---|---|
| LCP (Largest Contentful Paint) | Time until the largest visible element renders | ≤ 2.5s | ≤ 4.0s | > 4.0s |
| CLS (Cumulative Layout Shift) | Visual stability during load | ≤ 0.1 | ≤ 0.25 | > 0.25 |
| INP (Interaction to Next Paint) | Responsiveness to user input | ≤ 200ms | ≤ 500ms | > 500ms |

### What Causes Bad Scores (and How This Skill Fixes Each)

**LCP killers:**
- Unoptimised hero images (Section 2 fixes this)
- Render-blocking CSS and fonts (Sections 3 and 4 fix this)
- No resource hints for critical assets (Section 5 fixes this)
- Large JavaScript bundles blocking the main thread (Section 4 fixes this)

**CLS killers:**
- Images without `width` and `height` attributes (Section 2 fixes this)
- Fonts loading and causing text reflow (Section 3 fixes this)
- Dynamically injected content above the fold (Section 6 fixes this)
- Ads or embeds without reserved space (Section 6 fixes this)

**INP killers:**
- Heavy JavaScript on the main thread (Section 4 fixes this)
- Scroll event listeners without `passive: true` (Section 4 fixes this)
- Complex CSS selectors causing slow style recalculation (Section 4 fixes this)

## 2. Image Optimization

Images are typically the largest assets on a landing page and the primary cause of slow LCP. Every image must follow these rules.

### Mandatory Attributes

Every `<img>` tag must include:

```html
<img src="images/hero-dental-clinic.jpg"
     alt="Modern dental clinic interior in Orchard Road, Singapore"
     width="1200"
     height="800"
     loading="lazy"
     decoding="async">
```

| Attribute | Required | Purpose |
|---|---|---|
| `src` | Always | Image path |
| `alt` | Always | Accessibility + SEO (see seo-aeo skill) |
| `width` | Always | Prevents CLS by reserving space |
| `height` | Always | Prevents CLS by reserving space |
| `loading` | Conditional | `lazy` for below-fold, omit for hero/above-fold |
| `decoding` | Always | `async` allows browser to decode off main thread |

### Lazy Loading Rules

- **Above the fold** (hero image, logo, first visible section): Do NOT use `loading="lazy"`. These must load immediately for LCP.
- **Below the fold** (everything else): Always use `loading="lazy"`.
- The browser's native lazy loading is sufficient. Do not add JavaScript lazy loading libraries.

```html
<!-- Hero image: NO lazy loading (LCP element) -->
<img src="images/hero.jpg" alt="..." width="1600" height="900" decoding="async">

<!-- Below-fold image: lazy load -->
<img src="images/team-photo.jpg" alt="..." width="800" height="600" loading="lazy" decoding="async">
```

### Hero Image (LCP Element)

The hero image is almost always the LCP element. Give it priority treatment:

```html
<!-- Preload the hero image in <head> -->
<link rel="preload" as="image" href="images/hero.jpg" fetchpriority="high">

<!-- Hero image tag: no lazy, high priority -->
<img src="images/hero.jpg"
     alt="[Descriptive alt text]"
     width="1600"
     height="900"
     decoding="async"
     fetchpriority="high">
```

- `fetchpriority="high"` tells the browser to prioritise this image over other resources
- Preloading in `<head>` starts the download before the browser even parses the `<img>` tag
- Never lazy-load the hero image

### Responsive Images

For images that display at different sizes across breakpoints, use `srcset` and `sizes`:

```html
<img src="images/hero-1200.jpg"
     srcset="images/hero-480.jpg 480w,
             images/hero-800.jpg 800w,
             images/hero-1200.jpg 1200w,
             images/hero-1600.jpg 1600w"
     sizes="(max-width: 480px) 100vw,
            (max-width: 1200px) 100vw,
            1600px"
     alt="[Descriptive alt text]"
     width="1600"
     height="900"
     decoding="async">
```

**When to use `srcset`:**
- Hero images (always)
- Full-width section backgrounds rendered as `<img>` tags
- Any image that spans more than 50% of the viewport width

**When NOT to use `srcset`:**
- Small images (icons, logos, thumbnails under 200px wide)
- Decorative images that are already small
- SVG images (vector, no need for resolution variants)

### Image Formats

| Format | Use For | Compression |
|---|---|---|
| WebP | Photos, complex images (primary format) | 25-35% smaller than JPEG |
| AVIF | Photos where browser support allows | 40-50% smaller than JPEG |
| JPEG | Fallback for older browsers | Quality 75-85 is the sweet spot |
| PNG | Images requiring transparency | Use sparingly, large file sizes |
| SVG | Icons, logos, simple illustrations | Vector, infinitely scalable |

**Practical approach for Zeta builds:**
Since most builds reference images via placeholder paths (actual images provided by client later), the builder's job is to:
1. Use correct `<img>` markup with all required attributes
2. Note the recommended format and dimensions in the image plan
3. Flag to client that WebP versions should be provided alongside JPG fallbacks

For builds where actual images are available, use the `<picture>` element for format fallbacks:

```html
<picture>
  <source srcset="images/hero.avif" type="image/avif">
  <source srcset="images/hero.webp" type="image/webp">
  <img src="images/hero.jpg" alt="..." width="1600" height="900" decoding="async">
</picture>
```

### Image Compression Guidelines

Include these specs in the image plan for every build:

| Image Type | Max Width | Format | Quality | Max File Size |
|---|---|---|---|---|
| Hero / full-width | 1600px | WebP + JPG fallback | 80 | 200KB |
| Section image | 1200px | WebP + JPG fallback | 80 | 150KB |
| Card / thumbnail | 600px | WebP + JPG fallback | 80 | 80KB |
| Logo | 400px | SVG preferred, PNG fallback | - | 50KB |
| OG share image | 1200x630px | JPG | 85 | 300KB |
| Favicon | 32x32, 180x180 | ICO, PNG | - | 20KB |

For detailed responsive image patterns, srcset recipes, and art direction with `<picture>`, read `references/image-optimization.md`.

## 3. Font Loading

Fonts are the second most common cause of CLS and render-blocking delays. Every build must follow these rules.

### font-display: swap

Every `@font-face` declaration must include `font-display: swap`:

```css
@font-face {
  font-family: 'CustomFont';
  src: url('fonts/custom-font.woff2') format('woff2');
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
```

`font-display: swap` tells the browser to show text immediately in a fallback font, then swap to the custom font once it loads. This prevents invisible text (FOIT) and ensures LCP is not blocked by font loading.

### Google Fonts

Most Zeta builds use Google Fonts. The correct way to load them:

```html
<!-- 1. Preconnect to Google Fonts domains (in <head>, before the font link) -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>

<!-- 2. Load the font with display=swap parameter -->
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
```

**Rules:**
- Always include both `preconnect` hints (one for the CSS, one for the font files)
- Always append `&display=swap` to the Google Fonts URL
- Only load the weights you actually use (do not load 100-900 when you only need 400 and 700)
- Maximum 2 font families per page (one display, one body). More than 2 adds significant load time.
- Prefer `woff2` format (smallest, widest modern browser support)

### Font Weight Optimization

Only request the weights you use:

```html
<!-- BAD: Loading all weights (huge payload) -->
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@100;200;300;400;500;600;700;800;900&display=swap" rel="stylesheet">

<!-- GOOD: Only what's needed -->
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
```

### Fallback Font Stack

Always specify a fallback stack that matches the custom font's metrics as closely as possible. This reduces visual shift when the font swaps:

```css
/* Sans-serif display fonts */
font-family: 'Space Grotesk', 'Arial', system-ui, sans-serif;

/* Serif display fonts */
font-family: 'Playfair Display', 'Georgia', 'Times New Roman', serif;

/* Monospace */
font-family: 'JetBrains Mono', 'Courier New', monospace;
```

### Self-Hosted Fonts

If using self-hosted fonts instead of Google Fonts:

```html
<!-- Preload the most critical font file -->
<link rel="preload" as="font" type="font/woff2" href="fonts/display-font-700.woff2" crossorigin>
```

Only preload the single most important font file (usually the bold display font used in the hero headline). Preloading too many fonts wastes bandwidth.

For detailed font loading strategies, subsetting, and CLS mitigation techniques, read `references/font-loading.md`.

## 4. CSS and JavaScript Optimization

### CSS Rules

**Critical CSS inlining:**
For single-page landing pages (which is most Zeta builds), the entire CSS is typically in a `<style>` block in the HTML. This is already optimal because there is no render-blocking external CSS request. Do not change this pattern.

If an external CSS file is used:
```html
<!-- Preload the stylesheet -->
<link rel="preload" as="style" href="styles.css">
<link rel="stylesheet" href="styles.css">
```

**CSS specificity and performance:**
- Avoid deeply nested selectors (`.section .container .card .title span` is slow)
- Prefer class selectors over complex combinators
- Avoid `*` (universal selector) in performance-critical areas
- Use `contain: layout` on sections that are visually independent to limit browser repaint scope

```css
/* GOOD: Simple, fast selectors */
.hero-title { ... }
.card-body { ... }
.faq-answer { ... }

/* BAD: Deep nesting, slow to match */
.main-content > .services-section > .service-card > .card-body > h3 { ... }
```

**Remove unused CSS:**
If importing a CSS framework or library, only include the parts you use. For Zeta builds using inline styles, this is rarely an issue.

### JavaScript Rules

**Defer all non-critical scripts:**
```html
<!-- Scripts that are not needed for initial render -->
<script src="scripts/animations.js" defer></script>
<script src="scripts/faq-accordion.js" defer></script>

<!-- Third-party scripts (analytics, chat widgets) -->
<script src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXX" async></script>
```

| Attribute | Behaviour | Use For |
|---|---|---|
| `defer` | Download in parallel, execute after HTML parsed | Your own scripts |
| `async` | Download in parallel, execute immediately when ready | Third-party analytics, tracking |
| Neither | Blocks HTML parsing until downloaded and executed | Never use for landing pages |

**Rules:**
- Every `<script>` tag must have either `defer` or `async`. No blocking scripts.
- Place all scripts before `</body>`, not in `<head>` (except preloaded critical scripts)
- Inline scripts (`<script>...</script>`) for small amounts of code (under 2KB) are fine and avoid an extra network request
- The preloader, scroll-triggered animations, and sticky bar scripts are typically inline and small enough to not need `defer`

**Event listener performance:**
```javascript
/* GOOD: Passive scroll listener (required by zeta-web-standards for sticky bar) */
window.addEventListener('scroll', handleScroll, { passive: true });

/* BAD: Non-passive scroll listener (blocks scrolling) */
window.addEventListener('scroll', handleScroll);
```

All scroll and touch event listeners must use `{ passive: true }` unless they call `preventDefault()`. This is already mandated in the sticky-footer-bar skill but applies to all scroll listeners.

**Avoid layout thrashing:**
Do not read and write DOM properties in alternation:

```javascript
/* BAD: Forces layout recalculation on every iteration */
elements.forEach(el => {
  const height = el.offsetHeight;  // read
  el.style.height = height + 10 + 'px';  // write
});

/* GOOD: Batch reads, then batch writes */
const heights = elements.map(el => el.offsetHeight);  // all reads
elements.forEach((el, i) => {
  el.style.height = heights[i] + 10 + 'px';  // all writes
});
```

**IntersectionObserver for scroll-triggered effects:**
Always use `IntersectionObserver` instead of scroll event listeners for reveal animations. It is more performant and does not fire on every scroll pixel:

```javascript
const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add('visible');
      observer.unobserve(entry.target); // Stop observing once revealed
    }
  });
}, {
  threshold: 0.15,
  rootMargin: '0px 0px -50px 0px'
});

document.querySelectorAll('.reveal').forEach(el => observer.observe(el));
```

This pattern is already used in most design-system-selector pattern scaffolds but is restated here as a performance mandate.

## 5. Resource Hints

Resource hints tell the browser to prepare for future navigations or resource loads before they are needed.

### Mandatory Resource Hints

Every build should include these in `<head>`, in this order:

```html
<!-- 1. Preconnect to font providers (if using Google Fonts) -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>

<!-- 2. Preload the hero image (LCP element) -->
<link rel="preload" as="image" href="images/hero.jpg" fetchpriority="high">

<!-- 3. Preload the primary font file (if self-hosted) -->
<link rel="preload" as="font" type="font/woff2" href="fonts/display-bold.woff2" crossorigin>

<!-- 4. DNS prefetch for third-party domains used on the page -->
<link rel="dns-prefetch" href="https://www.googletagmanager.com">
<link rel="dns-prefetch" href="https://www.google-analytics.com">
```

### When to Use Each Hint

| Hint | What It Does | Use For |
|---|---|---|
| `preconnect` | DNS + TCP + TLS handshake | Domains you WILL load resources from (fonts, CDN) |
| `preload` | Fetches a specific resource immediately | Hero image, critical font file, critical CSS |
| `dns-prefetch` | DNS lookup only | Third-party domains (analytics, maps, chat widgets) |
| `prefetch` | Fetches resource for future navigation | Next page (multi-page sites only) |

**Rules:**
- Maximum 2-3 `preconnect` hints. Each costs a connection, and too many hurt performance.
- Maximum 2-3 `preload` hints. Preloading too much competes for bandwidth and slows the critical path.
- `dns-prefetch` is cheap. Use it for any third-party domain on the page.
- Only use `prefetch` for multi-page sites where you know which page the user is likely to visit next.

For detailed resource hint patterns and CDN-specific configurations, read `references/resource-hints.md`.

## 6. CLS Prevention

Cumulative Layout Shift is the most common Core Web Vital failure. It happens when visible elements move position after the page starts rendering.

### Common CLS Causes and Fixes

**1. Images without dimensions:**
Already covered in Section 2. Every `<img>` needs `width` and `height`.

**2. Font swap causing text reflow:**
Already covered in Section 3. Use `font-display: swap` and a metrically similar fallback font.

**3. Dynamically injected content above the fold:**
Never inject content above the fold after page load. If content must load dynamically (e.g., a review widget), reserve space for it:

```css
.review-widget-container {
  min-height: 200px; /* Reserve space */
  contain: layout; /* Isolate layout impact */
}
```

**4. Embeds without reserved space:**
Google Maps, YouTube embeds, and third-party widgets must have explicit dimensions:

```html
<!-- GOOD: Explicit dimensions with aspect ratio -->
<div class="map-container" style="aspect-ratio: 16/9; width: 100%;">
  <iframe src="https://www.google.com/maps/embed?..." 
          width="100%" height="100%" 
          style="border:0;" 
          loading="lazy"
          title="[Business Name] location"></iframe>
</div>

<!-- BAD: No dimensions, causes CLS -->
<iframe src="https://www.google.com/maps/embed?..."></iframe>
```

**5. Sticky bar appearing and pushing content:**
The sticky-footer-bar skill already handles this with `body { padding-bottom: 52px; }`. Confirm this is present.

**6. Late-loading CSS changing layout:**
If CSS is loaded asynchronously (rare for Zeta builds), critical above-the-fold styles must be inlined in a `<style>` block.

### The `contain` Property

Use CSS `contain` to limit the impact of layout changes:

```css
/* Each section is layout-independent */
section {
  contain: layout style;
}

/* Embeds and widgets are fully isolated */
.embed-container, .widget-container {
  contain: layout size style;
}
```

`contain: layout` tells the browser that nothing inside the element affects anything outside it. This limits CLS to the contained area and speeds up layout calculations.

## 7. Third-Party Script Management

Third-party scripts (analytics, chat widgets, maps, pixels) are the most common hidden performance killer. They often load synchronously, add hundreds of KB, and block the main thread.

### Loading Priority

```html
<!-- CRITICAL: Analytics (load async, won't block render) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXX"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-XXXXXXX');
</script>

<!-- DEFERRED: Chat widgets, review widgets (load after page is interactive) -->
<script defer src="https://widget.example.com/chat.js"></script>

<!-- LAZY: Non-essential scripts (load only when needed) -->
<script>
  // Load Google Maps only when map section is scrolled into view
  const mapObserver = new IntersectionObserver((entries) => {
    if (entries[0].isIntersecting) {
      const script = document.createElement('script');
      script.src = 'https://maps.googleapis.com/maps/api/js?key=KEY';
      document.body.appendChild(script);
      mapObserver.disconnect();
    }
  });
  mapObserver.observe(document.getElementById('map-section'));
</script>
```

### Rules for Third-Party Scripts

- Never load third-party scripts synchronously (without `async` or `defer`)
- Load analytics with `async` (needs to fire early for accurate data)
- Load everything else with `defer` or lazy-load on scroll
- If a third-party script adds more than 100KB to the page, question whether it is needed
- Google Maps embed (`<iframe>`) is preferred over the Maps JavaScript API for simple location maps (smaller, no JS overhead)
- Flag to client: every third-party script added after delivery should follow these rules

## 8. Integration with Other Skills

### zeta-web-standards
- Hero `min-height: 100svh` (not `100vh`) is already a performance and UX rule from zeta. This skill reinforces it.
- `text-wrap: balance` has negligible performance cost. Keep using it.
- Scroll-triggered animations must use `IntersectionObserver`, not scroll events (this skill mandates it; zeta-web-standards requires the animations).

### seo-aeo
- Image `alt` text, `width`, `height`, and `loading="lazy"` serve both SEO and performance.
- JSON-LD schema adds minimal bytes (~1-3KB). No performance concern.
- OG image must be compressed per the image specs in Section 2.

### design-system-selector
- Pattern CSS variables add no performance overhead.
- Google Fonts imports in pattern references should follow the font loading rules in Section 3.

### animated-components
- All animations must use `transform` and `opacity` only (GPU composited, no layout thrashing). This is already in the animated-components skill.
- `will-change` should be used sparingly (adds memory overhead). Apply only to elements about to animate, not globally.
- Maximum 6 simultaneous animations on screen. This is a performance mandate, not just aesthetic.

### preloader
- The preloader hides content during load, which naturally prevents CLS on hero images and fonts loading.
- Preloader scripts are inline and small (~0.5KB). No performance concern.

### sticky-footer-bar
- `{ passive: true }` on scroll listener is mandated by both this skill and the sticky-footer-bar skill.
- `transform: translateZ(0)` for GPU compositing is already in the sticky-footer-bar skill.
- Body `padding-bottom` prevents CLS from the bar appearing.

## 9. Performance Pre-Delivery Checklist

Run this after the zeta-web-standards self-review and the seo-aeo checklist.

**Images:**
- [ ] Every `<img>` has `width` and `height` attributes
- [ ] Every below-fold `<img>` has `loading="lazy"`
- [ ] Hero image does NOT have `loading="lazy"`
- [ ] Hero image has `fetchpriority="high"`
- [ ] Hero image is preloaded in `<head>`
- [ ] Every `<img>` has `decoding="async"`
- [ ] Image plan includes recommended formats, dimensions, and max file sizes
- [ ] No base64-encoded images in CSS or HTML (except tiny icons under 1KB)

**Fonts:**
- [ ] Maximum 2 font families loaded
- [ ] Only required font weights are loaded (not full 100-900 range)
- [ ] `display=swap` parameter present on Google Fonts URL
- [ ] `preconnect` hints for `fonts.googleapis.com` and `fonts.gstatic.com`
- [ ] Fallback font stack specified for every custom font

**CSS:**
- [ ] No render-blocking external CSS without preload
- [ ] No deeply nested selectors (max 3 levels)
- [ ] `contain: layout` on independent sections and embed containers
- [ ] Animations use only `transform` and `opacity`

**JavaScript:**
- [ ] Every `<script>` has `defer` or `async` (or is inline and small)
- [ ] No synchronous third-party scripts
- [ ] All scroll listeners use `{ passive: true }`
- [ ] `IntersectionObserver` used for scroll-triggered reveals (not scroll events)
- [ ] No layout thrashing (alternating DOM reads and writes)

**CLS prevention:**
- [ ] Every `<img>` has explicit dimensions
- [ ] Every `<iframe>` has explicit dimensions or aspect-ratio container
- [ ] No content injected above the fold after load
- [ ] Font fallback stack reduces swap shift
- [ ] Body has `padding-bottom` if sticky bar is present

**Resource hints:**
- [ ] `preconnect` for font providers (if using Google Fonts)
- [ ] `preload` for hero image
- [ ] `dns-prefetch` for third-party domains
- [ ] No more than 3 `preconnect` and 3 `preload` hints total

**Third-party scripts:**
- [ ] Analytics loaded with `async`
- [ ] Non-essential widgets loaded with `defer` or lazy-loaded on scroll
- [ ] Google Maps uses `<iframe>` embed (not JS API) unless interactivity is needed
- [ ] Total third-party JS under 200KB
- [ ] Flag to client: any scripts added post-delivery must follow these rules

If any item fails, fix it before delivery.
