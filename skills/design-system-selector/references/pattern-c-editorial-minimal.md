# Pattern C: Editorial Minimal

Restrained, typographic, confident. Almost no animation. The design speaks through spacing, type hierarchy, and intentional whitespace. Feels like a high-end magazine or architecture portfolio.

## Colour Palette

```css
:root {
  --bg: #FFFFFF;
  --bg-alt: #F7F7F5;
  --text: #111111;
  --text-muted: #666666;
  --accent: #111111;           /* Monochrome by default, accent = text */
  --accent-subtle: #999999;
  --border: #E0E0E0;
  --border-strong: #CCCCCC;
  --card-bg: #FFFFFF;
  --shadow: none;              /* No shadows in this pattern */
  --radius: 0px;               /* Sharp corners throughout */
}
```

### Colour customisation per client
- Editorial Minimal is often monochrome (black, white, greys). Accent colour is optional.
- If the client has a brand colour, use it SPARINGLY: one accent per page (a single line, a hover state, or a CTA button).
- For beauty/medspa: add a single warm tone like blush (#C9958A), sage (#8FA882), or champagne (#D4C5A9)
- For professional services: stay monochrome. The lack of colour IS the design.

## Typography

### Font stack
```css
/* Display font: refined serif or editorial sans */
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Instrument+Sans:wght@400;500;600;700&display=swap');

:root {
  --font-display: 'Instrument Serif', Georgia, serif;
  --font-body: 'Instrument Sans', sans-serif;
}
```

### Alternative font pairings (rotate between clients)
- **Option 2**: Display: 'Playfair Display', Body: 'Source Sans 3'
- **Option 3**: Display: 'Cormorant Garamond', Body: 'Montserrat'
- **Option 4**: Display: 'Libre Baskerville', Body: 'Karla'
- **Option 5**: Display: 'DM Serif Display', Body: 'DM Sans'

### Weight and style usage
- Hero headline: 400 (serifs look best at normal weight), italic optional for elegance
- Section headlines: 400
- Sub-headlines: 500 (body font, sans-serif)
- Body text: 400
- Eyebrow/labels: 500, uppercase, letter-spacing 0.1em (body font)
- Pull quotes: 400 italic (display font)

### Type scale
The editorial pattern uses a larger, more dramatic type scale than other patterns.

```css
.hero h1 {
  font-family: var(--font-display);
  font-size: 48px;
  line-height: 1.08;
  font-weight: 400;
  letter-spacing: -0.02em;
}
@media (min-width: 768px) {
  .hero h1 { font-size: 72px; }
}
```

## Animation Specs

### Core principle: Almost no animation

This pattern's identity is stillness. Content is simply there when you scroll to it. The restraint itself is the design choice.

### The only animations allowed

1. **Page load fade**: The entire page fades in once on load (0.6s). That is all.

```css
body {
  opacity: 0;
  animation: pageFade 0.6s ease-out 0.1s forwards;
}
@keyframes pageFade {
  to { opacity: 1; }
}
```

2. **Hover states**: Subtle colour shifts on links and buttons. No transforms, no lifts.

```css
a {
  color: var(--text);
  text-decoration: underline;
  text-underline-offset: 4px;
  text-decoration-thickness: 1px;
  transition: color 0.2s ease;
}
a:hover {
  color: var(--accent-subtle);
}
```

3. **Image hover** (if images are interactive): Subtle opacity shift only.

```css
.image-link img {
  transition: opacity 0.3s ease;
}
.image-link:hover img {
  opacity: 0.85;
}
```

### What NOT to do
- No fade-in-on-scroll
- No translateY reveals
- No staggered animations
- No parallax
- No clip-path reveals
- No scale transforms
- If it moves, question whether it should

## Layout Patterns

### Section structure
- Asymmetric layouts are the signature. Not everything is centred.
- Use a two-column split: 40/60 or 30/70 text-to-image ratios
- Content max-width: 1280px
- Text blocks max-width: 600px (tighter than other patterns for that editorial column feel)
- Sections separated by generous whitespace (120px desktop, 80px mobile) or thin 1px borders
- NO alternating background colours. Keep everything on `--bg`. Use borders to separate.

### Grid pattern: Asymmetric
```css
.split {
  display: grid;
  grid-template-columns: 1fr;
  gap: 40px;
  align-items: center;
}
@media (min-width: 768px) {
  .split { grid-template-columns: 2fr 3fr; gap: 80px; }
  .split.reverse { grid-template-columns: 3fr 2fr; }
  .split.reverse .split-text { order: 2; }
  .split.reverse .split-image { order: 1; }
}
```

### Horizontal rule as design element
```css
hr {
  border: none;
  height: 1px;
  background: var(--border);
  margin: 0;
}
```

### Pull quotes
```css
.pull-quote {
  font-family: var(--font-display);
  font-size: 28px;
  font-style: italic;
  line-height: 1.3;
  color: var(--text);
  border-left: 2px solid var(--text);
  padding-left: 24px;
  margin: 40px 0;
  max-width: 560px;
}
@media (min-width: 768px) {
  .pull-quote { font-size: 32px; }
}
```

### Image treatment
- NO border-radius. All images are sharp-cornered.
- NO shadows.
- Images should be large and full-bleed where possible.
- Use `aspect-ratio` to maintain consistent proportions in grids.

```css
.editorial-image {
  width: 100%;
  aspect-ratio: 4 / 5;
  object-fit: cover;
}
```

## Starter Scaffold

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>[Primary Keyword] | [Business Name]</title>
  <meta name="description" content="[Description under 160 chars]">
  <link rel="canonical" href="[URL]">

  <meta property="og:title" content="[Business Name]">
  <meta property="og:description" content="[Description]">
  <meta property="og:image" content="images/og-share.jpg">
  <meta property="og:url" content="[URL]">
  <meta property="og:type" content="website">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Instrument+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">

  <style>
    /* ========================================
       PATTERN C: EDITORIAL MINIMAL
       Design System: Restrained, typographic
       ======================================== */

    :root {
      --bg: #FFFFFF;
      --bg-alt: #F7F7F5;
      --text: #111111;
      --text-muted: #666666;
      --accent: #111111;
      --accent-subtle: #999999;
      --border: #E0E0E0;
      --border-strong: #CCCCCC;
      --font-display: 'Instrument Serif', Georgia, serif;
      --font-body: 'Instrument Sans', sans-serif;
    }

    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: var(--font-body);
      font-size: 18px;
      line-height: 1.7;
      color: var(--text);
      background: var(--bg);
      -webkit-font-smoothing: antialiased;
      opacity: 0;
      animation: pageFade 0.6s ease-out 0.1s forwards;
    }

    @keyframes pageFade { to { opacity: 1; } }

    h1, h2, h3 { text-wrap: balance; }
    h1, h2 {
      font-family: var(--font-display);
      font-weight: 400;
      letter-spacing: -0.02em;
    }
    h3 { font-family: var(--font-body); font-weight: 500; }

    a {
      color: var(--text);
      text-decoration: underline;
      text-underline-offset: 4px;
      text-decoration-thickness: 1px;
      transition: color 0.2s ease;
    }
    a:hover { color: var(--accent-subtle); }

    .container { max-width: 1280px; margin: 0 auto; padding: 0 24px; }
    @media (min-width: 768px) { .container { padding: 0 48px; } }

    /* --- Hero --- */
    .hero {
      min-height: 90vh;
      min-height: 90svh;
      display: flex;
      align-items: center;
      padding: 120px 0 80px;
    }
    .hero-content { max-width: 720px; }
    .hero-eyebrow {
      font-family: var(--font-body);
      font-size: 14px;
      font-weight: 500;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--text-muted);
      margin-bottom: 16px;
    }
    .hero h1 {
      font-size: 48px;
      line-height: 1.08;
      margin-bottom: 24px;
    }
    .hero-body {
      font-size: 19px;
      color: var(--text-muted);
      max-width: 540px;
      margin-bottom: 32px;
    }

    @media (min-width: 768px) {
      .hero h1 { font-size: 72px; }
    }

    /* --- Buttons --- */
    .btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 14px 28px;
      font-family: var(--font-body);
      font-size: 15px;
      font-weight: 500;
      letter-spacing: 0.04em;
      text-decoration: none;
      cursor: pointer;
      border: none;
      transition: all 0.2s ease;
    }
    .btn-primary {
      background: var(--text);
      color: var(--bg);
    }
    .btn-primary:hover {
      background: var(--accent-subtle);
      color: var(--bg);
    }
    .btn-outline {
      background: transparent;
      border: 1px solid var(--border-strong);
      color: var(--text);
    }
    .btn-outline:hover {
      border-color: var(--text);
    }

    /* --- Sections --- */
    section { padding: 80px 0; }
    @media (min-width: 768px) { section { padding: 120px 0; } }

    hr {
      border: none;
      height: 1px;
      background: var(--border);
      margin: 0;
    }

    .section-eyebrow {
      font-family: var(--font-body);
      font-size: 14px;
      font-weight: 500;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--text-muted);
      margin-bottom: 12px;
    }
    .section-headline {
      font-size: 40px;
      line-height: 1.1;
      margin-bottom: 20px;
    }
    .section-body {
      font-size: 18px;
      color: var(--text-muted);
      max-width: 600px;
      line-height: 1.7;
    }

    @media (min-width: 768px) {
      .section-headline { font-size: 52px; }
    }

    /* --- Split Layout --- */
    .split {
      display: grid;
      grid-template-columns: 1fr;
      gap: 40px;
      align-items: center;
    }
    @media (min-width: 768px) {
      .split { grid-template-columns: 2fr 3fr; gap: 80px; }
      .split.reverse { grid-template-columns: 3fr 2fr; }
      .split.reverse .split-text { order: 2; }
      .split.reverse .split-image { order: 1; }
    }

    /* --- Images --- */
    img {
      max-width: 100%;
      height: auto;
    }
    .editorial-image {
      width: 100%;
      aspect-ratio: 4 / 5;
      object-fit: cover;
    }

    /* --- Pull Quote --- */
    .pull-quote {
      font-family: var(--font-display);
      font-size: 28px;
      font-style: italic;
      line-height: 1.3;
      border-left: 2px solid var(--text);
      padding-left: 24px;
      margin: 48px 0;
      max-width: 560px;
    }
    @media (min-width: 768px) {
      .pull-quote { font-size: 32px; }
    }

    /* --- Reduced Motion --- */
    @media (prefers-reduced-motion: reduce) {
      body { opacity: 1; animation: none; }
    }
  </style>
</head>
<body>

  <!-- PRELOADER: Use preloader skill. Light theme. Minimal, no accent colour. -->

  <header>
    <nav class="container">
      <!-- Logo + nav links -->
    </nav>
  </header>

  <main>
    <!-- HERO -->
    <section class="hero">
      <div class="container">
        <div class="hero-content">
          <p class="hero-eyebrow">[Eyebrow]</p>
          <h1>[Hero headline, elegant and concise]</h1>
          <p class="hero-body">[Supporting text]</p>
          <a href="#" class="btn btn-primary">[CTA]</a>
        </div>
      </div>
    </section>

    <hr>

    <!-- SPLIT SECTION -->
    <section>
      <div class="container">
        <div class="split">
          <div class="split-text">
            <p class="section-eyebrow">[Eyebrow]</p>
            <h2 class="section-headline">[Headline]</h2>
            <p class="section-body">[Body text]</p>
          </div>
          <div class="split-image">
            <img src="images/section-1.jpg" alt="[Description]" class="editorial-image">
          </div>
        </div>
      </div>
    </section>

    <hr>

    <!-- SPLIT SECTION (reversed) -->
    <section>
      <div class="container">
        <div class="split reverse">
          <div class="split-text">
            <p class="section-eyebrow">[Eyebrow]</p>
            <h2 class="section-headline">[Headline]</h2>
            <p class="section-body">[Body text]</p>
          </div>
          <div class="split-image">
            <img src="images/section-2.jpg" alt="[Description]" class="editorial-image">
          </div>
        </div>
      </div>
    </section>

    <hr>

    <!-- PULL QUOTE -->
    <section>
      <div class="container">
        <blockquote class="pull-quote">
          "[Client testimonial or brand statement]"
        </blockquote>
      </div>
    </section>

    <hr>

    <!-- Additional sections follow same pattern -->
  </main>

  <footer>
    <div class="container">
      <!-- Minimal footer -->
    </div>
  </footer>

</body>
</html>
```

## When to Deviate

Editorial Minimal risks feeling cold or sparse. Push it further by:
- Using one unexpected serif italic for headlines (Cormorant Garamond italic is stunning at large sizes)
- Adding one single brand colour as a thin accent line or hover state
- Using oversized hero type (80px+) that dominates the viewport
- Breaking the grid with one full-bleed image that spans edge to edge
- Using a single pull quote as an entire section, taking up generous vertical space
