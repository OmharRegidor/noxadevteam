# Pattern E: Cinematic Luxe

Slow, rich, immersive. Full-bleed imagery, cinematic transitions, muted palettes, serif typography, and unhurried pacing. Every element breathes. This pattern feels like a luxury brand film.

## Colour Palette

```css
:root {
  --bg: #0C0C0C;
  --bg-alt: #141414;
  --bg-warm: #1A1812;
  --text: #E8E4DD;
  --text-muted: #9A9489;
  --accent: #C4A265;           /* Warm gold/champagne */
  --accent-light: rgba(196, 162, 101, 0.12);
  --border: rgba(232, 228, 221, 0.08);
  --card-bg: rgba(255, 255, 255, 0.03);
  --shadow: 0 4px 40px rgba(0, 0, 0, 0.3);
  --radius: 0px;               /* No border radius, everything sharp */
}
```

### Colour customisation per client
- Private aviation: deep navy (#0A0E1A) with gold (#C4A265)
- Luxury real estate: charcoal (#1A1A1A) with champagne (#D4C5A9)
- Premium clinics: deep emerald tint (#0C1410) with rose gold (#C9958A)
- Luxury retail: pure black (#000000) with cream (#F5F0E8)

### Key principle
Cinematic Luxe uses muted, desaturated colours. Nothing is bright. The accent colour is warm but never vivid. Think candlelight, not neon.

## Typography

### Font stack
```css
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400&family=Montserrat:wght@300;400;500&display=swap');

:root {
  --font-display: 'Cormorant Garamond', Georgia, serif;
  --font-body: 'Montserrat', sans-serif;
}
```

### Alternative font pairings (rotate between clients)
- **Option 2**: Display: 'Playfair Display', Body: 'Lato'
- **Option 3**: Display: 'DM Serif Display', Body: 'DM Sans'
- **Option 4**: Display: 'Noto Serif Display', Body: 'Noto Sans'
- **Option 5**: Display: 'Libre Baskerville', Body: 'Karla'

### Weight and style usage
- Hero headline: 300 or 400 (light weight serifs at large sizes = luxurious)
- Section headlines: 400
- Sub-headlines: 400 (body font)
- Body text: 300-400 (body font, light weight for elegance)
- Eyebrow/labels: 500, uppercase, letter-spacing 0.15em (body font, wider tracking)
- The italic variant of the display font is a powerful accent: use it for pull quotes, hero sub-headlines, or single emphasis words

### Type scale: oversized and cinematic
```css
.hero h1 {
  font-family: var(--font-display);
  font-size: 52px;
  font-weight: 300;
  line-height: 1.05;
  letter-spacing: -0.01em;
}
@media (min-width: 768px) {
  .hero h1 { font-size: 84px; }
}
```

## Animation Specs

### Core principle: Slow and deliberate
Every animation in Cinematic Luxe is slow. Minimum duration: 0.8s. Preferred: 1.0s-1.4s. The unhurried pace IS the luxury.

### Core animation: Slow fade with subtle rise
```css
.reveal {
  opacity: 0;
  transform: translateY(20px);
  transition: opacity 1.2s ease-out, transform 1.2s cubic-bezier(0.22, 1, 0.36, 1);
}
.reveal.visible {
  opacity: 1;
  transform: translateY(0);
}
```

### Hero animation: Cinematic sequence
The hero loads in a slow, layered sequence. Each element takes its time.

```css
.hero-eyebrow {
  opacity: 0;
  animation: cinematicFade 1.0s ease-out 0.6s forwards;
}
.hero h1 {
  opacity: 0;
  transform: translateY(24px);
  animation: cinematicReveal 1.4s cubic-bezier(0.22, 1, 0.36, 1) 0.9s forwards;
}
.hero-body {
  opacity: 0;
  animation: cinematicFade 1.0s ease-out 1.5s forwards;
}
.hero .btn {
  opacity: 0;
  animation: cinematicFade 0.8s ease-out 2.0s forwards;
}

@keyframes cinematicFade {
  to { opacity: 1; }
}
@keyframes cinematicReveal {
  to { opacity: 1; transform: translateY(0); }
}
```

### Image reveal: Ken Burns effect
Hero and feature images use a slow zoom that starts on load and continues subtly.

```css
.cinematic-image {
  overflow: hidden;
}
.cinematic-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transform: scale(1.08);
  transition: transform 8s cubic-bezier(0.22, 1, 0.36, 1);
}
.cinematic-image.visible img {
  transform: scale(1.0);
}
```

### Horizontal line animation
Thin accent lines that draw themselves across the page:

```css
.line-reveal {
  width: 0;
  height: 1px;
  background: var(--accent);
  transition: width 1.5s cubic-bezier(0.22, 1, 0.36, 1);
}
.line-reveal.visible {
  width: 80px;
}
```

### Button hover: understated
```css
.btn {
  transition: all 0.4s ease;
}
.btn-primary:hover {
  background: var(--accent);
  color: var(--bg);
}
```

### Scroll trigger script
```javascript
document.addEventListener('DOMContentLoaded', function() {
  var reveals = document.querySelectorAll('.reveal, .cinematic-image, .line-reveal');
  var observer = new IntersectionObserver(function(entries) {
    entries.forEach(function(entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1, rootMargin: '0px 0px -80px 0px' });
  reveals.forEach(function(el) { observer.observe(el); });
});
```

## Layout Patterns

### Section structure
- Full-bleed imagery dominates. Text is secondary to visuals.
- Sections use extreme vertical spacing: 140px desktop, 100px mobile
- Content max-width: 1400px (wider than other patterns for cinematic feel)
- Text blocks max-width: 560px (narrow column, lots of surrounding space)
- Use the asymmetric split layout: text on one side, large image on the other
- Thin accent lines (1px, --accent colour, 80px wide) above headings as a luxury marker

### Full-bleed image section
```css
.full-bleed {
  width: 100%;
  height: 70vh;
  height: 70svh;
  overflow: hidden;
  position: relative;
}
.full-bleed img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.full-bleed-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, var(--bg) 0%, transparent 50%);
}
```

### Split layout (image dominant)
```css
.split {
  display: grid;
  grid-template-columns: 1fr;
  gap: 40px;
  align-items: center;
}
@media (min-width: 768px) {
  .split { grid-template-columns: 5fr 4fr; gap: 80px; }
  .split.reverse { grid-template-columns: 4fr 5fr; }
  .split.reverse .split-text { order: 2; }
  .split.reverse .split-image { order: 1; }
}
```

### Image treatment
- NO border-radius. Sharp edges throughout.
- NO shadows. Clean edges against dark backgrounds.
- Images should be large, full-bleed or near-full-bleed
- Desaturated or slightly muted image treatment (can be done with CSS):

```css
.muted-image {
  filter: saturate(0.85) contrast(1.05);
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
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400&family=Montserrat:wght@300;400;500&display=swap" rel="stylesheet">

  <style>
    /* ========================================
       PATTERN E: CINEMATIC LUXE
       Design System: Slow, rich, immersive
       ======================================== */

    :root {
      --bg: #0C0C0C;
      --bg-alt: #141414;
      --bg-warm: #1A1812;
      --text: #E8E4DD;
      --text-muted: #9A9489;
      --accent: #C4A265;
      --accent-light: rgba(196, 162, 101, 0.12);
      --border: rgba(232, 228, 221, 0.08);
      --card-bg: rgba(255, 255, 255, 0.03);
      --font-display: 'Cormorant Garamond', Georgia, serif;
      --font-body: 'Montserrat', sans-serif;
    }

    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: var(--font-body);
      font-size: 16px;
      font-weight: 300;
      line-height: 1.8;
      color: var(--text);
      background: var(--bg);
      -webkit-font-smoothing: antialiased;
    }

    h1, h2, h3 { text-wrap: balance; }
    h1, h2 {
      font-family: var(--font-display);
      font-weight: 300;
      letter-spacing: -0.01em;
    }
    h3 { font-family: var(--font-body); font-weight: 400; }

    .container { max-width: 1400px; margin: 0 auto; padding: 0 24px; }
    @media (min-width: 768px) { .container { padding: 0 60px; } }

    /* --- Hero --- */
    .hero {
      min-height: 100vh;
      min-height: 100svh;
      display: flex;
      align-items: center;
      position: relative;
      overflow: hidden;
    }
    .hero-bg {
      position: absolute;
      inset: 0;
    }
    .hero-bg img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      filter: saturate(0.85) contrast(1.05);
      transform: scale(1.08);
      animation: kenBurns 12s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }
    @keyframes kenBurns {
      to { transform: scale(1.0); }
    }
    .hero-overlay {
      position: absolute;
      inset: 0;
      background: linear-gradient(to right, rgba(12,12,12,0.85) 30%, rgba(12,12,12,0.3) 70%);
    }
    .hero-content {
      position: relative;
      z-index: 2;
      max-width: 640px;
    }

    .hero-eyebrow {
      font-family: var(--font-body);
      font-size: 13px;
      font-weight: 500;
      letter-spacing: 0.15em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 20px;
      opacity: 0;
      animation: cinematicFade 1.0s ease-out 0.6s forwards;
    }
    .hero h1 {
      font-size: 52px;
      line-height: 1.05;
      margin-bottom: 24px;
      opacity: 0; transform: translateY(24px);
      animation: cinematicReveal 1.4s cubic-bezier(0.22, 1, 0.36, 1) 0.9s forwards;
    }
    .hero-body {
      font-size: 17px;
      color: var(--text-muted);
      max-width: 480px;
      margin-bottom: 36px;
      opacity: 0;
      animation: cinematicFade 1.0s ease-out 1.5s forwards;
    }
    .hero .btn {
      opacity: 0;
      animation: cinematicFade 0.8s ease-out 2.0s forwards;
    }

    @media (min-width: 768px) {
      .hero h1 { font-size: 84px; }
    }

    @keyframes cinematicFade { to { opacity: 1; } }
    @keyframes cinematicReveal { to { opacity: 1; transform: translateY(0); } }

    /* --- Buttons --- */
    .btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 14px 32px;
      font-family: var(--font-body);
      font-size: 13px;
      font-weight: 500;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      text-decoration: none;
      cursor: pointer;
      border: none;
      transition: all 0.4s ease;
    }
    .btn-primary {
      background: transparent;
      border: 1px solid var(--accent);
      color: var(--accent);
    }
    .btn-primary:hover {
      background: var(--accent);
      color: var(--bg);
    }

    /* --- Sections --- */
    section { padding: 100px 0; }
    section.alt { background: var(--bg-alt); }
    @media (min-width: 768px) { section { padding: 140px 0; } }

    .section-eyebrow {
      font-family: var(--font-body);
      font-size: 13px;
      font-weight: 500;
      letter-spacing: 0.15em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 16px;
    }
    .line-reveal {
      width: 0;
      height: 1px;
      background: var(--accent);
      margin-bottom: 20px;
      transition: width 1.5s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .line-reveal.visible { width: 80px; }

    .section-headline {
      font-size: 40px;
      line-height: 1.08;
      margin-bottom: 20px;
    }
    .section-body {
      font-size: 16px;
      font-weight: 300;
      color: var(--text-muted);
      max-width: 560px;
      line-height: 1.8;
    }

    @media (min-width: 768px) {
      .section-headline { font-size: 56px; }
    }

    /* --- Split Layout --- */
    .split {
      display: grid;
      grid-template-columns: 1fr;
      gap: 40px;
      align-items: center;
    }
    @media (min-width: 768px) {
      .split { grid-template-columns: 5fr 4fr; gap: 80px; }
      .split.reverse { grid-template-columns: 4fr 5fr; }
      .split.reverse .split-text { order: 2; }
      .split.reverse .split-image { order: 1; }
    }

    /* --- Full-bleed Image --- */
    .full-bleed {
      width: 100%;
      height: 60vh;
      height: 60svh;
      overflow: hidden;
      position: relative;
    }
    .full-bleed img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      filter: saturate(0.85);
    }
    .full-bleed-overlay {
      position: absolute;
      inset: 0;
      background: linear-gradient(to top, var(--bg) 0%, transparent 40%);
    }

    /* --- Cinematic Image --- */
    .cinematic-image { overflow: hidden; }
    .cinematic-image img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      transform: scale(1.08);
      transition: transform 8s cubic-bezier(0.22, 1, 0.36, 1);
      filter: saturate(0.85) contrast(1.05);
    }
    .cinematic-image.visible img { transform: scale(1.0); }

    /* --- Scroll Reveal --- */
    .reveal {
      opacity: 0;
      transform: translateY(20px);
      transition: opacity 1.2s ease-out, transform 1.2s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .reveal.visible {
      opacity: 1;
      transform: translateY(0);
    }

    /* --- Images --- */
    img { max-width: 100%; height: auto; }

    /* --- Reduced Motion --- */
    @media (prefers-reduced-motion: reduce) {
      .reveal, .cinematic-image img, .line-reveal {
        opacity: 1; transform: none; transition: none; width: 80px;
      }
      .hero-eyebrow, .hero h1, .hero-body, .hero .btn {
        opacity: 1; transform: none; animation: none;
      }
      .hero-bg img { transform: none; animation: none; }
    }
  </style>
</head>
<body>

  <!-- PRELOADER: Use preloader skill. Dark theme. Gold accent. Slow timing (5s). -->

  <header>
    <nav class="container">
      <!-- Minimal nav. Logo left, 2-3 links right. -->
    </nav>
  </header>

  <main>
    <!-- HERO with cinematic background -->
    <section class="hero">
      <div class="hero-bg">
        <img src="images/hero.jpg" alt="[Description]">
      </div>
      <div class="hero-overlay"></div>
      <div class="container">
        <div class="hero-content">
          <p class="hero-eyebrow">[Eyebrow]</p>
          <h1>[Hero headline, elegant and aspirational]</h1>
          <p class="hero-body">[Supporting text, unhurried tone]</p>
          <a href="#" class="btn btn-primary">[CTA]</a>
        </div>
      </div>
    </section>

    <!-- SPLIT SECTION -->
    <section>
      <div class="container">
        <div class="split">
          <div class="split-text">
            <div class="line-reveal"></div>
            <p class="section-eyebrow reveal">[Eyebrow]</p>
            <h2 class="section-headline reveal">[Headline]</h2>
            <p class="section-body reveal">[Body text]</p>
          </div>
          <div class="split-image cinematic-image">
            <img src="images/section-1.jpg" alt="[Description]">
          </div>
        </div>
      </div>
    </section>

    <!-- FULL-BLEED IMAGE BREAK -->
    <div class="full-bleed">
      <img src="images/full-bleed.jpg" alt="[Description]">
      <div class="full-bleed-overlay"></div>
    </div>

    <!-- SPLIT SECTION (reversed) -->
    <section>
      <div class="container">
        <div class="split reverse">
          <div class="split-text">
            <div class="line-reveal"></div>
            <p class="section-eyebrow reveal">[Eyebrow]</p>
            <h2 class="section-headline reveal">[Headline]</h2>
            <p class="section-body reveal">[Body text]</p>
          </div>
          <div class="split-image cinematic-image">
            <img src="images/section-2.jpg" alt="[Description]">
          </div>
        </div>
      </div>
    </section>

    <!-- Additional sections -->
  </main>

  <footer>
    <div class="container">
      <!-- Minimal footer. Muted text. -->
    </div>
  </footer>

  <script>
    document.addEventListener('DOMContentLoaded', function() {
      var reveals = document.querySelectorAll('.reveal, .cinematic-image, .line-reveal');
      var observer = new IntersectionObserver(function(entries) {
        entries.forEach(function(entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            observer.unobserve(entry.target);
          }
        });
      }, { threshold: 0.1, rootMargin: '0px 0px -80px 0px' });
      reveals.forEach(function(el) { observer.observe(el); });
    });
  </script>

</body>
</html>
```

## When to Deviate

Cinematic Luxe risks feeling too slow or too dark. Push it further by:
- Using a single word in the hero headline in italic serif as an emphasis accent
- Adding a video background to the hero instead of a static image (autoplay, muted, loop)
- Using a cream/warm white text colour instead of pure white for warmth
- Adding a subtle grain/noise texture overlay on dark backgrounds for film-like depth
- Using extra-wide letter spacing on eyebrow text (0.2em+) for a haute couture feel
- Including a full-bleed image section between content sections as a visual breathing point
