# Pattern D: Dynamic Pulse

Energetic, bold, playful. Staggered grid animations, clip-path reveals, vibrant colour pops, dynamic layouts. This pattern feels alive and moves with purpose. Best for brands that want to feel youthful and exciting.

## Colour Palette

```css
:root {
  --bg: #FAFAFA;
  --bg-alt: #F0F0F0;
  --bg-dark: #1A1A2E;
  --text: #1A1A1A;
  --text-muted: #555555;
  --text-on-dark: #F0F0F0;
  --accent: #FF4D4D;           /* Vibrant red/coral, swap per client */
  --accent-secondary: #FFD93D; /* Supporting pop colour */
  --accent-bg: rgba(255, 77, 77, 0.08);
  --border: rgba(0, 0, 0, 0.08);
  --card-bg: #FFFFFF;
  --shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
  --shadow-hover: 0 12px 32px rgba(0, 0, 0, 0.12);
  --radius: 16px;
  --radius-sm: 10px;
  --radius-lg: 24px;
  --radius-pill: 100px;
}
```

### Colour customisation per client
- F&B: coral (#FF6B6B), warm yellow (#FFD93D), fresh green (#4CAF50)
- Fitness: electric orange (#FF6D00), deep purple (#6200EA), neon green (#00E676)
- Lifestyle/events: hot pink (#FF1493), electric blue (#2979FF), lime (#C6FF00)
- Youth brands: mix two high-contrast colours for a duo-tone feel

### Key difference from other patterns
Dynamic Pulse uses TWO accent colours. The primary accent is for CTAs and key elements. The secondary accent is for decorative pops, backgrounds, and surprise moments.

## Typography

### Font stack
```css
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=DM+Sans:wght@400;500&display=swap');

:root {
  --font-display: 'Space Grotesk', sans-serif;
  --font-body: 'DM Sans', sans-serif;
}
```

### Alternative font pairings (rotate between clients)
- **Option 2**: Display: 'Clash Display' (from Fontshare CDN), Body: 'Satoshi'
- **Option 3**: Display: 'General Sans', Body: 'Inter'
- **Option 4**: Display: 'Cabinet Grotesk', Body: 'Plus Jakarta Sans'
- **Option 5**: Display: 'Urbanist', Body: 'Nunito Sans'

Note: If using Fontshare fonts, import via `https://api.fontshare.com/v2/css?f[]=clash-display@400,500,600,700&display=swap`

### Weight usage
- Hero headline: 700
- Section headlines: 600-700
- Sub-headlines: 600
- Body text: 400
- Eyebrow/labels: 600, uppercase, letter-spacing 0.06em
- Tags/badges: 500

## Animation Specs

### Core animation: Staggered grid reveal with clip-path
Elements enter from different directions with varied timing, creating an energetic cascade.

```css
/* Reveal from bottom */
.reveal-up {
  opacity: 0;
  transform: translateY(40px);
  transition: opacity 0.6s ease-out, transform 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}
.reveal-up.visible {
  opacity: 1;
  transform: translateY(0);
}

/* Reveal with clip from left */
.reveal-clip {
  opacity: 0;
  clip-path: inset(0 100% 0 0);
  transition: opacity 0.7s ease-out, clip-path 0.7s cubic-bezier(0.16, 1, 0.3, 1);
}
.reveal-clip.visible {
  opacity: 1;
  clip-path: inset(0 0% 0 0);
}

/* Scale reveal (for images and cards) */
.reveal-scale {
  opacity: 0;
  transform: scale(0.92);
  transition: opacity 0.6s ease-out, transform 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}
.reveal-scale.visible {
  opacity: 1;
  transform: scale(1);
}
```

### Stagger pattern for grids
Each card in a grid enters with increasing delay, creating a wave effect:

```css
.stagger-grid > *:nth-child(1) { transition-delay: 0s; }
.stagger-grid > *:nth-child(2) { transition-delay: 0.08s; }
.stagger-grid > *:nth-child(3) { transition-delay: 0.16s; }
.stagger-grid > *:nth-child(4) { transition-delay: 0.24s; }
.stagger-grid > *:nth-child(5) { transition-delay: 0.32s; }
.stagger-grid > *:nth-child(6) { transition-delay: 0.4s; }
```

### Hero animation: Bouncy entrance
```css
.hero-eyebrow {
  opacity: 0; transform: translateY(20px);
  animation: bounceIn 0.6s cubic-bezier(0.34, 1.56, 0.64, 1) 0.2s forwards;
}
.hero h1 {
  opacity: 0; transform: translateY(30px);
  animation: bounceIn 0.7s cubic-bezier(0.34, 1.56, 0.64, 1) 0.35s forwards;
}
.hero-body {
  opacity: 0; transform: translateY(20px);
  animation: bounceIn 0.6s cubic-bezier(0.34, 1.56, 0.64, 1) 0.5s forwards;
}
.hero .btn {
  opacity: 0; transform: translateY(16px) scale(0.95);
  animation: bounceIn 0.5s cubic-bezier(0.34, 1.56, 0.64, 1) 0.65s forwards;
}

@keyframes bounceIn {
  to { opacity: 1; transform: translateY(0) scale(1); }
}
```

### Button hover: energetic
```css
.btn {
  transition: all 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.btn:hover {
  transform: translateY(-3px) scale(1.02);
  box-shadow: var(--shadow-hover);
}
.btn:active {
  transform: translateY(0) scale(0.98);
}
```

### Card hover: lift and glow
```css
.card {
  transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.card:hover {
  transform: translateY(-6px);
  box-shadow: var(--shadow-hover);
}
```

### Scroll trigger script
```javascript
document.addEventListener('DOMContentLoaded', function() {
  var reveals = document.querySelectorAll('.reveal-up, .reveal-clip, .reveal-scale');
  var observer = new IntersectionObserver(function(entries) {
    entries.forEach(function(entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1, rootMargin: '0px 0px -30px 0px' });
  reveals.forEach(function(el) { observer.observe(el); });
});
```

## Layout Patterns

### Section structure
- Mix light and dark sections for contrast and energy
- Use full-width accent-coloured bands to break up content
- Content max-width: 1200px, centred
- Cards use varied grid layouts: 2-col, 3-col, and 2x2 masonry
- Generous padding but slightly tighter than other patterns: 80px desktop, 56px mobile
- Use pill-shaped badges and tags as decorative elements

### Grid patterns
```css
/* Standard 3-col */
.grid-3 {
  display: grid;
  grid-template-columns: 1fr;
  gap: 20px;
}
@media (min-width: 768px) {
  .grid-3 { grid-template-columns: repeat(3, 1fr); gap: 24px; }
}

/* 2-col feature grid */
.grid-2 {
  display: grid;
  grid-template-columns: 1fr;
  gap: 20px;
}
@media (min-width: 768px) {
  .grid-2 { grid-template-columns: repeat(2, 1fr); gap: 24px; }
}

/* Masonry-style stagger (CSS only) */
.masonry {
  columns: 1;
  column-gap: 20px;
}
.masonry > * {
  break-inside: avoid;
  margin-bottom: 20px;
}
@media (min-width: 768px) {
  .masonry { columns: 2; }
}
```

### Tags and badges
```css
.tag {
  display: inline-flex;
  padding: 6px 14px;
  font-size: 13px;
  font-weight: 500;
  border-radius: var(--radius-pill);
  background: var(--accent-bg);
  color: var(--accent);
}
```

### Accent band section
```css
.accent-band {
  background: var(--accent);
  color: #fff;
  padding: 48px 0;
  text-align: center;
}
.accent-band h2 {
  color: #fff;
}
```

### Image treatment
- Rounded corners: `border-radius: var(--radius)` (16px)
- Images can overlap grid boundaries slightly for a dynamic feel
- Use `aspect-ratio: 3/4` or `1/1` for consistency in grids
- On hover: subtle scale `transform: scale(1.03)` with 0.4s transition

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
  <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=DM+Sans:wght@400;500&display=swap" rel="stylesheet">

  <style>
    /* ========================================
       PATTERN D: DYNAMIC PULSE
       Design System: Energetic, bold, playful
       ======================================== */

    :root {
      --bg: #FAFAFA;
      --bg-alt: #F0F0F0;
      --bg-dark: #1A1A2E;
      --text: #1A1A1A;
      --text-muted: #555555;
      --text-on-dark: #F0F0F0;
      --accent: #FF4D4D;
      --accent-secondary: #FFD93D;
      --accent-bg: rgba(255, 77, 77, 0.08);
      --border: rgba(0, 0, 0, 0.08);
      --card-bg: #FFFFFF;
      --shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
      --shadow-hover: 0 12px 32px rgba(0, 0, 0, 0.12);
      --radius: 16px;
      --radius-sm: 10px;
      --radius-lg: 24px;
      --radius-pill: 100px;
      --font-display: 'Space Grotesk', sans-serif;
      --font-body: 'DM Sans', sans-serif;
    }

    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: var(--font-body);
      font-size: 18px;
      line-height: 1.7;
      color: var(--text);
      background: var(--bg);
      -webkit-font-smoothing: antialiased;
    }

    h1, h2, h3 {
      font-family: var(--font-display);
      text-wrap: balance;
    }

    .container { max-width: 1200px; margin: 0 auto; padding: 0 24px; }
    @media (min-width: 768px) { .container { padding: 0 48px; } }

    /* --- Hero --- */
    .hero {
      min-height: 100vh;
      min-height: 100svh;
      display: flex;
      align-items: center;
      overflow: hidden;
      padding: 120px 0 80px;
    }
    .hero-content { max-width: 680px; }
    .hero-eyebrow {
      display: inline-flex;
      padding: 6px 14px;
      font-size: 14px;
      font-weight: 600;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      border-radius: var(--radius-pill);
      background: var(--accent-bg);
      color: var(--accent);
      margin-bottom: 16px;
      opacity: 0; transform: translateY(20px);
      animation: bounceIn 0.6s cubic-bezier(0.34, 1.56, 0.64, 1) 0.2s forwards;
    }
    .hero h1 {
      font-size: 48px;
      font-weight: 700;
      line-height: 1.08;
      margin-bottom: 20px;
      opacity: 0; transform: translateY(30px);
      animation: bounceIn 0.7s cubic-bezier(0.34, 1.56, 0.64, 1) 0.35s forwards;
    }
    .hero-body {
      font-size: 19px;
      color: var(--text-muted);
      max-width: 540px;
      margin-bottom: 28px;
      opacity: 0; transform: translateY(20px);
      animation: bounceIn 0.6s cubic-bezier(0.34, 1.56, 0.64, 1) 0.5s forwards;
    }
    .hero .btn {
      opacity: 0; transform: translateY(16px) scale(0.95);
      animation: bounceIn 0.5s cubic-bezier(0.34, 1.56, 0.64, 1) 0.65s forwards;
    }

    @media (min-width: 768px) {
      .hero h1 { font-size: 64px; }
    }

    @keyframes bounceIn {
      to { opacity: 1; transform: translateY(0) scale(1); }
    }

    /* --- Buttons --- */
    .btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 14px 28px;
      font-family: var(--font-display);
      font-size: 16px;
      font-weight: 600;
      border-radius: var(--radius-pill);
      text-decoration: none;
      cursor: pointer;
      border: none;
      transition: all 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
    }
    .btn-primary {
      background: var(--accent);
      color: #fff;
    }
    .btn-primary:hover {
      transform: translateY(-3px) scale(1.02);
      box-shadow: var(--shadow-hover);
    }
    .btn-primary:active {
      transform: translateY(0) scale(0.98);
    }
    .btn-secondary {
      background: var(--card-bg);
      color: var(--text);
      border: 1.5px solid var(--border);
    }
    .btn-secondary:hover {
      border-color: var(--accent);
      color: var(--accent);
      transform: translateY(-2px);
    }

    /* --- Sections --- */
    section { padding: 56px 0; }
    section.alt { background: var(--bg-alt); }
    section.dark { background: var(--bg-dark); color: var(--text-on-dark); }
    @media (min-width: 768px) { section { padding: 80px 0; } }

    .section-eyebrow {
      display: inline-flex;
      padding: 6px 14px;
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      border-radius: var(--radius-pill);
      background: var(--accent-bg);
      color: var(--accent);
      margin-bottom: 12px;
    }
    .section-headline {
      font-size: 36px;
      font-weight: 700;
      line-height: 1.1;
      margin-bottom: 16px;
    }
    .section-body {
      font-size: 18px;
      color: var(--text-muted);
      max-width: 600px;
      line-height: 1.7;
    }

    @media (min-width: 768px) {
      .section-headline { font-size: 48px; }
    }

    /* --- Cards --- */
    .grid-3 {
      display: grid;
      grid-template-columns: 1fr;
      gap: 20px;
      margin-top: 36px;
    }
    @media (min-width: 768px) {
      .grid-3 { grid-template-columns: repeat(3, 1fr); gap: 24px; }
    }

    .card {
      background: var(--card-bg);
      border-radius: var(--radius);
      padding: 28px;
      box-shadow: var(--shadow);
      transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    }
    .card:hover {
      transform: translateY(-6px);
      box-shadow: var(--shadow-hover);
    }
    .card h3 {
      font-size: 22px;
      font-weight: 600;
      margin-bottom: 8px;
    }
    .card p {
      font-size: 16px;
      color: var(--text-muted);
      line-height: 1.6;
    }

    /* --- Tags --- */
    .tag {
      display: inline-flex;
      padding: 6px 14px;
      font-size: 13px;
      font-weight: 500;
      border-radius: var(--radius-pill);
      background: var(--accent-bg);
      color: var(--accent);
    }

    /* --- Scroll Reveals --- */
    .reveal-up {
      opacity: 0; transform: translateY(40px);
      transition: opacity 0.6s ease-out, transform 0.6s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .reveal-up.visible { opacity: 1; transform: translateY(0); }

    .reveal-clip {
      opacity: 0; clip-path: inset(0 100% 0 0);
      transition: opacity 0.7s ease-out, clip-path 0.7s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .reveal-clip.visible { opacity: 1; clip-path: inset(0 0% 0 0); }

    .reveal-scale {
      opacity: 0; transform: scale(0.92);
      transition: opacity 0.6s ease-out, transform 0.6s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .reveal-scale.visible { opacity: 1; transform: scale(1); }

    .stagger-grid > *:nth-child(2) { transition-delay: 0.08s; }
    .stagger-grid > *:nth-child(3) { transition-delay: 0.16s; }
    .stagger-grid > *:nth-child(4) { transition-delay: 0.24s; }
    .stagger-grid > *:nth-child(5) { transition-delay: 0.32s; }
    .stagger-grid > *:nth-child(6) { transition-delay: 0.4s; }

    /* --- Images --- */
    img {
      max-width: 100%;
      height: auto;
      border-radius: var(--radius);
    }

    /* --- Accent Band --- */
    .accent-band {
      background: var(--accent);
      color: #fff;
      padding: 48px 0;
      text-align: center;
    }
    .accent-band h2 { color: #fff; }

    /* --- Reduced Motion --- */
    @media (prefers-reduced-motion: reduce) {
      .reveal-up, .reveal-clip, .reveal-scale {
        opacity: 1; transform: none; clip-path: none; transition: none;
      }
      .hero-eyebrow, .hero h1, .hero-body, .hero .btn {
        opacity: 1; transform: none; animation: none;
      }
    }
  </style>
</head>
<body>

  <!-- PRELOADER: Use preloader skill. Light or dark depending on hero. Vibrant accent. -->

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
          <span class="hero-eyebrow">[Eyebrow as pill badge]</span>
          <h1>[Hero headline, punchy and bold]</h1>
          <p class="hero-body">[Supporting text]</p>
          <div style="display: flex; gap: 12px; flex-wrap: wrap;">
            <a href="#" class="btn btn-primary">[Primary CTA]</a>
            <a href="#" class="btn btn-secondary">[Secondary CTA]</a>
          </div>
        </div>
      </div>
    </section>

    <!-- SECTION with staggered grid -->
    <section class="alt">
      <div class="container">
        <span class="section-eyebrow reveal-up">[Eyebrow]</span>
        <h2 class="section-headline reveal-up">[Headline]</h2>
        <p class="section-body reveal-up">[Body]</p>
        <div class="grid-3 stagger-grid">
          <div class="card reveal-scale"><h3>[Title]</h3><p>[Desc]</p></div>
          <div class="card reveal-scale"><h3>[Title]</h3><p>[Desc]</p></div>
          <div class="card reveal-scale"><h3>[Title]</h3><p>[Desc]</p></div>
        </div>
      </div>
    </section>

    <!-- ACCENT BAND -->
    <section class="accent-band">
      <div class="container">
        <h2 class="reveal-up">[Bold stat or callout]</h2>
      </div>
    </section>

    <!-- Additional sections -->
  </main>

  <footer>
    <div class="container">
      <!-- Footer -->
    </div>
  </footer>

  <script>
    document.addEventListener('DOMContentLoaded', function() {
      var reveals = document.querySelectorAll('.reveal-up, .reveal-clip, .reveal-scale');
      var observer = new IntersectionObserver(function(entries) {
        entries.forEach(function(entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            observer.unobserve(entry.target);
          }
        });
      }, { threshold: 0.1, rootMargin: '0px 0px -30px 0px' });
      reveals.forEach(function(el) { observer.observe(el); });
    });
  </script>

</body>
</html>
```

## When to Deviate

Dynamic Pulse is the most energetic pattern. Push it further by:
- Using a duo-tone colour scheme (two bold colours, no neutrals for accents)
- Adding micro-interactions on card icons (rotate, bounce, pulse on hover)
- Using pill-shaped everything: buttons, tags, image masks
- Breaking the grid with one oversized hero image that bleeds off-screen
- Adding a scrolling text marquee for social proof or brand values
