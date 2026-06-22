# Resource Hints Reference

Detailed patterns for preconnect, preload, dns-prefetch, and prefetch hints to accelerate page loading.

## Table of Contents

1. [Resource Hint Types](#1-resource-hint-types)
2. [Ordering in the Head](#2-ordering-in-the-head)
3. [Common Third-Party Preconnects](#3-common-third-party-preconnects)
4. [Preload Patterns](#4-preload-patterns)
5. [Full Head Template](#5-full-head-template)
6. [Debugging and Validation](#6-debugging-and-validation)

---

## 1. Resource Hint Types

### preconnect

Performs DNS lookup + TCP connection + TLS handshake with a domain before any resource is requested from it.

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
```

**Cost:** ~100-300ms saved per connection. Each preconnect consumes CPU and keeps a connection open, so limit to 2-3 max.

**The `crossorigin` attribute:** Required when the resource will be fetched with CORS (fonts, fetch API). Without it, the browser opens a second connection, wasting the preconnect.

| Resource Type | Needs `crossorigin`? |
|---|---|
| Google Fonts CSS (`fonts.googleapis.com`) | No |
| Google Fonts files (`fonts.gstatic.com`) | Yes |
| CDN-hosted scripts (cdnjs, unpkg) | No |
| CDN-hosted fonts | Yes |
| Analytics endpoints | No |

### preload

Fetches a specific resource with high priority. The browser starts downloading immediately.

```html
<link rel="preload" as="image" href="images/hero.jpg" fetchpriority="high">
<link rel="preload" as="font" type="font/woff2" href="fonts/display.woff2" crossorigin>
<link rel="preload" as="style" href="critical.css">
```

**The `as` attribute is mandatory.** It tells the browser the resource type so it can set the correct priority and headers.

| Resource | `as` Value | `type` | `crossorigin` |
|---|---|---|---|
| Image | `image` | Not needed | No |
| Font | `font` | `font/woff2` | Yes (always) |
| CSS | `style` | Not needed | No |
| JavaScript | `script` | Not needed | If cross-origin |

**Cost:** High. Each preloaded resource competes for bandwidth during the critical loading phase. Preloading too many resources slows everything down.

**Limit:** Maximum 3 preloads per page. Prioritise:
1. Hero image (LCP element)
2. Critical font (if self-hosted)
3. Critical CSS (if external)

### dns-prefetch

Performs only the DNS lookup for a domain. Much cheaper than preconnect.

```html
<link rel="dns-prefetch" href="https://www.googletagmanager.com">
<link rel="dns-prefetch" href="https://www.google-analytics.com">
<link rel="dns-prefetch" href="https://maps.googleapis.com">
```

**Cost:** Very low (~5ms of CPU). Use generously for any third-party domain on the page.

**When to use `dns-prefetch` vs `preconnect`:**
- **preconnect**: Domains where you KNOW a resource will be loaded immediately (fonts, critical CSS from CDN)
- **dns-prefetch**: Domains where resources load later or conditionally (analytics, maps, chat widgets)

### prefetch

Fetches a resource that will be needed on a future navigation (not the current page).

```html
<link rel="prefetch" href="/services.html">
<link rel="prefetch" as="image" href="/images/services-hero.jpg">
```

**Cost:** Low priority fetch. Only uses idle bandwidth, does not compete with current page resources.

**Use for:** Multi-page sites only. Prefetch the most likely next page (e.g., from homepage, prefetch the services page).

**Do not use for:** Single-page landing pages (there is no next page to prefetch).

---

## 2. Ordering in the Head

Resource hints should be placed early in `<head>`, before the resources they prepare for. Recommended order:

```html
<head>
  <!-- 1. Character encoding (must be first) -->
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">

  <!-- 2. Preconnect (before font/CSS links) -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>

  <!-- 3. Preload critical resources -->
  <link rel="preload" as="image" href="images/hero.jpg" fetchpriority="high">

  <!-- 4. CSS and fonts (benefit from preconnect above) -->
  <link href="https://fonts.googleapis.com/css2?family=..." rel="stylesheet">

  <!-- 5. DNS prefetch for third parties -->
  <link rel="dns-prefetch" href="https://www.googletagmanager.com">
  <link rel="dns-prefetch" href="https://www.google-analytics.com">

  <!-- 6. Title and meta (SEO) -->
  <title>...</title>
  <meta name="description" content="...">

  <!-- 7. OG and social meta -->
  <meta property="og:title" content="...">
  ...

  <!-- 8. Structured data -->
  <script type="application/ld+json">...</script>

  <!-- 9. Inline styles -->
  <style>...</style>
</head>
```

**Why this order matters:**
- Preconnects placed before the Google Fonts `<link>` give the browser a head start on the connection
- Preloads placed early start downloading critical resources before the browser encounters them in the HTML
- DNS prefetches for analytics domains are lower priority and can go after the critical resources

---

## 3. Common Third-Party Preconnects

### Google Fonts
```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
```

### Cloudflare CDN (cdnjs)
```html
<link rel="preconnect" href="https://cdnjs.cloudflare.com">
```

### Google Analytics / GTM
```html
<link rel="dns-prefetch" href="https://www.googletagmanager.com">
<link rel="dns-prefetch" href="https://www.google-analytics.com">
```

Use `dns-prefetch` (not `preconnect`) for analytics because the scripts load with `async` and are not render-critical.

### Google Maps (Embed)
```html
<link rel="dns-prefetch" href="https://maps.googleapis.com">
<link rel="dns-prefetch" href="https://maps.gstatic.com">
```

Maps are typically below the fold and lazy-loaded. DNS prefetch is sufficient.

### Meta Pixel (Facebook)
```html
<link rel="dns-prefetch" href="https://connect.facebook.net">
```

### WhatsApp (Sticky Bar Link)
No resource hint needed. The sticky bar links to `wa.me` which is a redirect, not a resource load. The browser handles this on click.

---

## 4. Preload Patterns

### Hero Image Preload

```html
<!-- Simple hero image -->
<link rel="preload" as="image" href="images/hero.jpg" fetchpriority="high">

<!-- Responsive hero image (preload the most common size) -->
<link rel="preload" as="image" href="images/hero-1200.jpg"
      media="(min-width: 768px)" fetchpriority="high">
<link rel="preload" as="image" href="images/hero-480.jpg"
      media="(max-width: 767px)" fetchpriority="high">
```

### Critical Font Preload

```html
<!-- Only preload ONE font file -->
<link rel="preload" as="font" type="font/woff2"
      href="fonts/display-bold.woff2" crossorigin>
```

**Which font to preload?** The bold/heavy weight of the display font used in the hero headline. This is the most visually impactful font swap.

### CSS Preload (Rare for Zeta Builds)

Only needed if CSS is in an external file:

```html
<link rel="preload" as="style" href="styles.css">
<link rel="stylesheet" href="styles.css">
```

For inline `<style>` blocks (standard in Zeta builds), no preload is needed because the CSS is already in the HTML.

---

## 5. Full Head Template

Complete resource hints section for a typical Zeta landing page:

```html
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">

  <!-- Resource hints -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="preload" as="image" href="images/hero.jpg" fetchpriority="high">
  <link rel="dns-prefetch" href="https://www.googletagmanager.com">

  <!-- Fonts -->
  <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">

  <!-- SEO meta (from seo-aeo skill) -->
  <title>...</title>
  <meta name="description" content="...">
  <link rel="canonical" href="...">

  <!-- Favicon -->
  <link rel="icon" type="image/x-icon" href="images/favicon.ico">
  <link rel="apple-touch-icon" href="images/apple-touch-icon.png">

  <!-- OG tags (from seo-aeo skill) -->
  <meta property="og:type" content="website">
  <meta property="og:title" content="...">
  <meta property="og:description" content="...">
  <meta property="og:image" content="...">
  <meta property="og:url" content="...">
  <meta property="og:site_name" content="...">
  <meta property="og:locale" content="...">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="...">
  <meta name="twitter:description" content="...">
  <meta name="twitter:image" content="...">

  <!-- Structured data (from seo-aeo skill) -->
  <script type="application/ld+json">
    { "@context": "https://schema.org", "@graph": [...] }
  </script>

  <!-- Inline styles -->
  <style>
    /* All CSS here for single-page builds */
  </style>
</head>
```

---

## 6. Debugging and Validation

### Chrome DevTools Checks

**Network tab:**
- Filter by "Initiator: preload" to confirm preloaded resources are being used
- Check the "Priority" column: preloaded resources should show "High"
- Look for unused preloads (browser console will warn: "The resource was preloaded but not used within a few seconds")

**Lighthouse:**
- Run Lighthouse Performance audit
- Check "Eliminate render-blocking resources" — should not flag CSS or fonts if preconnect/preload is correct
- Check "Preconnect to required origins" — should not flag if preconnects are present

**Coverage tab (Cmd+Shift+P → "Coverage"):**
- Check CSS coverage: if more than 50% of CSS bytes are unused, consider splitting or removing dead CSS

### Common Warnings

**"The resource was preloaded using link preload but not used within a few seconds"**
This means a preloaded resource is not actually needed on the page. Either the preload is wrong or the resource reference is broken. Fix: remove the preload or fix the resource path.

**"A preload for X is found, but is not used because the request credentials mode does not match"**
This means the `crossorigin` attribute on the preload does not match the resource request. Fix: add or remove `crossorigin` to match.

### PageSpeed Insights

Flag to client after delivery:
- Test the live URL at pagespeed.web.dev
- Target: Performance score 90+ on both mobile and desktop
- Address any flagged issues in the Lighthouse report
