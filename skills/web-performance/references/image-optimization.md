# Image Optimization Reference

Detailed patterns for responsive images, modern formats, compression, and art direction.

## Table of Contents

1. [Responsive Image Recipes](#1-responsive-image-recipes)
2. [Art Direction with picture](#2-art-direction-with-picture)
3. [Background Image Optimization](#3-background-image-optimization)
4. [Image Compression Workflow](#4-image-compression-workflow)
5. [Icon and Logo Optimization](#5-icon-and-logo-optimization)
6. [Image Plan Template](#6-image-plan-template)

---

## 1. Responsive Image Recipes

### Full-Width Hero Image

The hero image spans the full viewport. Serve different sizes based on screen width:

```html
<img src="images/hero-1200.jpg"
     srcset="images/hero-480.jpg 480w,
             images/hero-768.jpg 768w,
             images/hero-1200.jpg 1200w,
             images/hero-1600.jpg 1600w"
     sizes="100vw"
     alt="[Descriptive alt text with keyword]"
     width="1600"
     height="900"
     decoding="async"
     fetchpriority="high">
```

**Breakpoints:** 480, 768, 1200, 1600px. These cover mobile (375-480), tablet (768), laptop (1200), and desktop/retina (1600).

### Half-Width Section Image

An image that sits beside text in a 50/50 layout:

```html
<img src="images/service-detail-800.jpg"
     srcset="images/service-detail-480.jpg 480w,
             images/service-detail-800.jpg 800w,
             images/service-detail-1200.jpg 1200w"
     sizes="(max-width: 767px) 100vw,
            50vw"
     alt="[Descriptive alt text]"
     width="800"
     height="600"
     loading="lazy"
     decoding="async">
```

**`sizes` explanation:** On mobile (under 768px), the image is full width. On desktop, it is half the viewport width. The browser picks the best `srcset` image based on this.

### Card Thumbnail

Small images in a grid of cards:

```html
<img src="images/card-thumb-400.jpg"
     srcset="images/card-thumb-300.jpg 300w,
             images/card-thumb-400.jpg 400w,
             images/card-thumb-600.jpg 600w"
     sizes="(max-width: 767px) 50vw,
            (max-width: 1200px) 33vw,
            300px"
     alt="[Descriptive alt text]"
     width="400"
     height="300"
     loading="lazy"
     decoding="async">
```

### Before/After Comparison Images

Used in automotive detailing, dental, beauty verticals:

```html
<div class="comparison" style="aspect-ratio: 16/9;">
  <img src="images/before-800.jpg"
       alt="Vehicle paint before ceramic coating"
       width="800" height="450"
       loading="lazy" decoding="async">
  <img src="images/after-800.jpg"
       alt="Vehicle paint after ceramic coating showing mirror finish"
       width="800" height="450"
       loading="lazy" decoding="async">
</div>
```

Both images should be the same dimensions. Wrap in a container with `aspect-ratio` to prevent CLS.

---

## 2. Art Direction with picture

Use `<picture>` when you need different crops or compositions at different breakpoints (art direction), not just different sizes.

### Different Crop for Mobile vs Desktop

```html
<picture>
  <!-- Mobile: tighter crop, portrait orientation -->
  <source media="(max-width: 767px)"
          srcset="images/hero-mobile-480.jpg 480w,
                  images/hero-mobile-768.jpg 768w"
          sizes="100vw">

  <!-- Desktop: wide landscape crop -->
  <source media="(min-width: 768px)"
          srcset="images/hero-desktop-1200.jpg 1200w,
                  images/hero-desktop-1600.jpg 1600w"
          sizes="100vw">

  <!-- Fallback -->
  <img src="images/hero-desktop-1200.jpg"
       alt="[Descriptive alt text]"
       width="1600" height="900"
       decoding="async" fetchpriority="high">
</picture>
```

**When to use art direction:**
- Hero images where the subject is centred on desktop but needs a tighter crop on mobile
- Team photos where faces would be too small on mobile without cropping
- Product shots where the product needs to fill more of the frame on mobile

**When NOT to use art direction:**
- Simple full-width images where the same crop works at all sizes (use `srcset` instead)
- Decorative backgrounds (use CSS `background-image` with `background-position`)

### Format Fallback with picture

Serve modern formats with JPEG fallback:

```html
<picture>
  <source srcset="images/hero.avif" type="image/avif">
  <source srcset="images/hero.webp" type="image/webp">
  <img src="images/hero.jpg" alt="..." width="1600" height="900" decoding="async">
</picture>
```

### Combined: Format + Art Direction

```html
<picture>
  <!-- Mobile, AVIF -->
  <source media="(max-width: 767px)" srcset="images/hero-mobile.avif" type="image/avif">
  <!-- Mobile, WebP -->
  <source media="(max-width: 767px)" srcset="images/hero-mobile.webp" type="image/webp">
  <!-- Mobile, JPEG fallback -->
  <source media="(max-width: 767px)" srcset="images/hero-mobile.jpg">

  <!-- Desktop, AVIF -->
  <source srcset="images/hero-desktop.avif" type="image/avif">
  <!-- Desktop, WebP -->
  <source srcset="images/hero-desktop.webp" type="image/webp">

  <!-- Final fallback -->
  <img src="images/hero-desktop.jpg" alt="..." width="1600" height="900" decoding="async">
</picture>
```

This is comprehensive but verbose. Use this level of detail only for the hero image (LCP element). For other images, `srcset` with a single format is sufficient.

---

## 3. Background Image Optimization

For CSS background images (hero sections using `background-image`), standard `<img>` optimization does not apply. Use these patterns instead.

### Responsive Background Images

```css
.hero {
  background-image: url('images/hero-800.jpg');
  background-size: cover;
  background-position: center;
  background-attachment: scroll; /* mandatory per zeta-web-standards */
}

@media (min-width: 768px) {
  .hero {
    background-image: url('images/hero-1200.jpg');
  }
}

@media (min-width: 1200px) {
  .hero {
    background-image: url('images/hero-1600.jpg');
  }
}
```

### Background Image Preload

CSS background images are only discovered after the CSS is parsed, which delays them. Preload the hero background:

```html
<!-- In <head>: preload the desktop version -->
<link rel="preload" as="image" href="images/hero-1200.jpg"
      media="(min-width: 768px)" fetchpriority="high">

<!-- Preload mobile version -->
<link rel="preload" as="image" href="images/hero-800.jpg"
      media="(max-width: 767px)" fetchpriority="high">
```

### Prefer <img> Over background-image When Possible

`<img>` tags offer better optimization options (`srcset`, `loading="lazy"`, `fetchpriority`, `<picture>` format fallback). Use CSS `background-image` only when:
- The image is purely decorative and has no meaningful alt text
- Text overlays the image and you need `background-size: cover` behaviour
- The image is a texture or pattern

For hero sections, consider using `<img>` with `object-fit: cover` instead of `background-image`:

```html
<section class="hero">
  <img src="images/hero.jpg" alt="" role="presentation"
       class="hero-bg" width="1600" height="900"
       decoding="async" fetchpriority="high">
  <div class="hero-content">
    <h1>Headline here</h1>
  </div>
</section>
```

```css
.hero {
  position: relative;
  min-height: 100svh;
  overflow: hidden;
}

.hero-bg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  z-index: -1;
}
```

This gives you all the `<img>` optimization benefits while maintaining the visual `background-image` effect.

---

## 4. Image Compression Workflow

### Recommended Tools

For the builder (when actual images are provided):
- **Squoosh** (squoosh.app) — browser-based, supports WebP and AVIF
- **Sharp** (Node.js) — CLI batch processing
- **ImageMagick** — server-side batch processing

### Compression Settings by Format

| Format | Quality Setting | Notes |
|---|---|---|
| JPEG | 75-85 | 80 is the sweet spot for most photos |
| WebP | 75-80 | Produces smaller files than JPEG at same visual quality |
| AVIF | 60-70 | Much more efficient; lower number still looks good |
| PNG | - | Use only for transparency; consider WebP with alpha instead |

### Target File Sizes

| Use Case | Target Size | Max Size |
|---|---|---|
| Hero image (full-width) | 100-150KB | 200KB |
| Section image | 60-100KB | 150KB |
| Card thumbnail | 30-50KB | 80KB |
| Logo (PNG/SVG) | 10-30KB | 50KB |
| OG share image | 150-200KB | 300KB |
| Total page images | 500-800KB | 1.2MB |

### Command Line Examples

```bash
# Convert to WebP with Sharp
sharp -i input.jpg -o output.webp --webp-quality 80

# Batch resize with ImageMagick
convert input.jpg -resize 1600x -quality 80 output-1600.jpg
convert input.jpg -resize 1200x -quality 80 output-1200.jpg
convert input.jpg -resize 800x -quality 80 output-800.jpg
convert input.jpg -resize 480x -quality 80 output-480.jpg
```

---

## 5. Icon and Logo Optimization

### SVG for Icons and Logos

SVG is the preferred format for icons and logos:
- Infinitely scalable (no srcset needed)
- Typically smaller than PNG for simple graphics
- Can be styled with CSS (colour, size)
- Can be inlined in HTML for zero network requests

```html
<!-- Inline SVG (best for icons used once, eliminates network request) -->
<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
  <path d="..."/>
</svg>

<!-- External SVG (best for logos used in multiple places) -->
<img src="images/logo.svg" alt="[Business Name]" width="200" height="60">
```

### Favicon Set

Minimum favicon set for every build:

```html
<link rel="icon" type="image/x-icon" href="images/favicon.ico">
<link rel="icon" type="image/png" sizes="32x32" href="images/favicon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="images/apple-touch-icon.png">
```

---

## 6. Image Plan Template

Include this in the deliverable notes for every build. Replace placeholders with actual specs:

```
IMAGE PLAN
==========

HERO IMAGE
- Filename: hero-[description].jpg
- Dimensions: 1600x900px (desktop), 800x900px (mobile crop)
- Format: WebP primary, JPEG fallback
- Max size: 200KB (WebP), 300KB (JPEG)
- Subject: [Description of what the image should show]
- AI prompt (if generating): "[Detailed prompt for image generation]"

SECTION IMAGES
- service-[name].jpg — 1200x800px, WebP, max 150KB
- team-photo.jpg — 1200x800px, WebP, max 150KB
- [additional images...]

CARD THUMBNAILS
- card-[name].jpg — 600x400px, WebP, max 80KB
- [additional cards...]

LOGO
- logo.svg (preferred) or logo.png (400x max width, transparent)
- logo-white.svg for dark backgrounds (if needed)

OG SHARE IMAGE
- og-share.jpg — 1200x630px, JPEG, max 300KB
- Content: Logo + headline on brand-colour background
- AI prompt: "[Prompt for generating OG image]"

FAVICON
- favicon.ico — 32x32
- favicon-32.png — 32x32
- apple-touch-icon.png — 180x180

TOTAL PAGE WEIGHT TARGET: Under 1MB for all images combined
```
