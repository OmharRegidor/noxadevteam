# Pattern B: Dark Prestige

Dark, bold, premium. Deep backgrounds, condensed bold typography, metallic or neon accent colours, subtle parallax movement, strong contrast. This pattern commands attention and feels expensive.

## Colour Palette

```css
:root {
  --bg: #0A0A0A;
  --bg-alt: #111111;
  --bg-card: #1A1A1A;
  --text: #F0F0F0;
  --text-muted: #8A8A8A;
  --accent: #D4A853;           /* Warm gold, swap per client */
  --accent-glow: rgba(212, 168, 83, 0.15);
  --border: rgba(255, 255, 255, 0.08);
  --shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
  --shadow-hover: 0 12px 40px rgba(0, 0, 0, 0.6);
  --radius: 4px;               /* Sharper corners = more aggressive */
  --radius-sm: 2px;
  --radius-lg: 8px;
}
```

### Colour customisation per client
- Automotive detailing: gold (#D4A853), copper (#C87941), or ice blue (#4DA8DA)
- Car workshops: red (#D4453A), orange (#E8752A), or electric green (#3AD4A0)
- Premium services: gold or platinum (#C0C0C0)
- Nightlife/events: neon pink (#FF3366), electric blue (#3366FF), or violet (#8B5CF6)

## Typography

### Font stack
```css
/* Display font: condensed, bold, impactful */
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@400;500;600&display=swap');

:root {
  --font-display: 'Bebas Neue', sans-serif;
  --font-body: 'Inter', sans-serif;
}
```

### Alternative font pairings (rotate between clients)
- **Option 2**: Display: 'Oswald', Body: 'Source Sans 3'
- **Option 3**: Display: 'Anton', Body: 'DM Sans'
- **Option 4**: Display: 'Barlow Condensed' (weight 700), Body: 'Barlow'

### Weight usage
- Hero headline: 400 (Bebas Neue only has one weight, it reads as bold naturally)
- Section headlines: 400 (Bebas) or 700 if using Oswald/Barlow
- Sub-headlines: 600 (body font)
- Body text: 400
- Eyebrow/labels: 600, uppercase, letter-spacing 0.12em

### Special type treatment
Condensed display fonts at large sizes are the signature of this pattern. Hero headlines should feel oversized and commanding.

```css
.hero h1 {
  font-family: var(--font-display);
  font-size: 56px;
  line-height: 1.0;
  letter-spacing: 0.02em;
  text-transform: uppercase;
}
@media (min-width: 768px) {
  .hero h1 { font-size: 80px; }
}
```

## Animation Specs

### Core animation: Slide-reveal with mask
Elements slide in from behind a clip-path mask, creating a premium reveal effect.

```css
.reveal {
  opacity: 0;
  clip-path: inset(0 0 100% 0);
  transition: opacity 0.8s ease-out, clip-path 0.8s cubic-bezier(0.16, 1, 0.3, 1);
}
.reveal.visible {
  opacity: 1;
  clip-path: inset(0 0 0% 0);
}
```

### Hero animation: Staggered type reveal
Headlines reveal character by character (via word wrapping) with a mask effect.

```css
.hero-eyebrow {
  opacity: 0;
  transform: translateX(-20px);
  animation: heroSlideIn 0.5s ease-out 0.3s forwards;
}
.hero h1 {
  opacity: 0;
  clip-path: inset(0 100% 0 0);
  animation: heroReveal 0.8s cubic-bezier(0.16, 1, 0.3, 1) 0.5s forwards;
}
.hero-body {
  opacity: 0;
  transform: translateY(16px);
  animation: heroFadeUp 0.6s ease-out 0.9s forwards;
}
.hero .btn {
  opacity: 0;
  transform: translateY(12px);
  animation: heroFadeUp 0.5s ease-out 1.1s forwards;
}

@keyframes heroSlideIn {
  to { opacity: 1; transform: translateX(0); }
}
@keyframes heroReveal {
  to { opacity: 1; clip-path: inset(0 0% 0 0); }
}
@keyframes heroFadeUp {
  to { opacity: 1; transform: translateY(0); }
}
```

### Accent glow on hover
Cards and interactive elements get a subtle glow from the accent colour.

```css
.card {
  transition: all 0.35s ease;
  border: 1px solid var(--border);
}
.card:hover {
  border-color: var(--accent);
  box-shadow: 0 0 30px var(--accent-glow);
  transform: translateY(-2px);
}
```

### Button hover: fill sweep
```css
.btn-primary {
  background: transparent;
  border: 1.5px solid var(--accent);
  color: var(--accent);
  position: relative;
  overflow: hidden;
  z-index: 1;
}
.btn-primary::before {
  content: '';
  position: absolute;
  top: 0; left: -100%; width: 100%; height: 100%;
  background: var(--accent);
  transition: left 0.35s cubic-bezier(0.16, 1, 0.3, 1);
  z-index: -1;
}
.btn-primary:hover { color: var(--bg); }
.btn-primary:hover::before { left: 0; }
```

### Parallax on hero (desktop only)
```css
@media (min-width: 768px) {
  .hero-bg {
    background-attachment: scroll; /* Fixed attachment set via JS for smooth parallax */
    will-change: transform;
  }
}
```

```javascript
// Smooth parallax for hero background (desktop only)
if (window.innerWidth >= 768) {
  var heroBg = document.querySelector('.hero-bg');
  if (heroBg) {
    window.addEventListener('scroll', function() {
      var scroll = window.pageYOffset;
      heroBg.style.transform = 'translateY(' + (scroll * 0.3) + 'px)';
    }, { passive: true });
  }
}
```

### Scroll trigger script
```javascript
document.addEventListener('DOMContentLoaded', function() {
  var reveals = document.querySelectorAll('.reveal');
  var observer = new IntersectionObserver(function(entries) {
    entries.forEach(function(entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -60px 0px' });
  reveals.forEach(function(el) { observer.observe(el); });
});
```

## Layout Patterns

### Section structure
- All sections use dark backgrounds. Alternate between `--bg` and `--bg-alt` for subtle depth.
- Content max-width: 1200px, centred
- Text blocks max-width: 640px
- Use strong horizontal dividers (1px lines at 8% opacity) between sections
- Generous padding: 100px vertical on desktop, 72px on mobile

### Grid pattern
```css
.grid-3 {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}
@media (min-width: 768px) {
  .grid-3 { grid-template-columns: repeat(3, 1fr); gap: 20px; }
}
```

### Cards: bordered, not filled
In Dark Prestige, cards use borders instead of filled backgrounds for a more open feel.

```css
.card {
  background: transparent;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 32px;
}
```

### Image treatment
- No border-radius on hero images (full bleed, sharp edges)
- Gallery/portfolio images: `border-radius: var(--radius)` (4px, subtle)
- Before/after images for detailing: side-by-side with a thin divider line

### Accent line detail
A thin accent-coloured line above section headings adds a premium touch:

```css
.section-eyebrow::before {
  content: '';
  display: block;
  width: 40px;
  height: 2px;
  background: var(--accent);
  margin-bottom: 16px;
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
  <link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">

  <style>
    /* ========================================
       PATTERN B: DARK PRESTIGE
       Design System: Dark, bold, premium
       ======================================== */

    :root {
      --bg: #0A0A0A;
      --bg-alt: #111111;
      --bg-card: #1A1A1A;
      --text: #F0F0F0;
      --text-muted: #8A8A8A;
      --accent: #D4A853;
      --accent-glow: rgba(212, 168, 83, 0.15);
      --border: rgba(255, 255, 255, 0.08);
      --shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
      --shadow-hover: 0 12px 40px rgba(0, 0, 0, 0.6);
      --radius: 4px;
      --radius-sm: 2px;
      --radius-lg: 8px;
      --font-display: 'Bebas Neue', sans-serif;
      --font-body: 'Inter', sans-serif;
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

    h1, h2, h3 { text-wrap: balance; }
    h1, h2 { font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.02em; }
    h3 { font-family: var(--font-body); }

    .container { max-width: 1200px; margin: 0 auto; padding: 0 24px; }
    @media (min-width: 768px) { .container { padding: 0 48px; } }

    /* --- Hero --- */
    .hero {
      min-height: 100vh;
      min-height: 100svh;
      display: flex;
      align-items: center;
      position: relative;
      overflow: hidden;
      background: var(--bg);
    }
    .hero-bg {
      position: absolute;
      inset: 0;
      background-size: cover;
      background-position: center;
      opacity: 0.35;
    }
    .hero-overlay {
      position: absolute;
      inset: 0;
      background: linear-gradient(to right, var(--bg) 30%, transparent 70%);
    }
    .hero-content { position: relative; z-index: 2; max-width: 680px; }

    .hero-eyebrow {
      font-family: var(--font-body);
      font-size: 14px;
      font-weight: 600;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 16px;
      opacity: 0; transform: translateX(-20px);
      animation: heroSlideIn 0.5s ease-out 0.3s forwards;
    }
    .hero h1 {
      font-size: 56px;
      line-height: 1.0;
      margin-bottom: 20px;
      opacity: 0; clip-path: inset(0 100% 0 0);
      animation: heroReveal 0.8s cubic-bezier(0.16, 1, 0.3, 1) 0.5s forwards;
    }
    .hero-body {
      font-size: 18px;
      color: var(--text-muted);
      max-width: 520px;
      margin-bottom: 32px;
      opacity: 0; transform: translateY(16px);
      animation: heroFadeUp 0.6s ease-out 0.9s forwards;
    }
    .hero .btn {
      opacity: 0; transform: translateY(12px);
      animation: heroFadeUp 0.5s ease-out 1.1s forwards;
    }

    @media (min-width: 768px) {
      .hero h1 { font-size: 80px; }
    }

    @keyframes heroSlideIn { to { opacity: 1; transform: translateX(0); } }
    @keyframes heroReveal { to { opacity: 1; clip-path: inset(0 0% 0 0); } }
    @keyframes heroFadeUp { to { opacity: 1; transform: translateY(0); } }

    /* --- Buttons --- */
    .btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 14px 32px;
      font-family: var(--font-body);
      font-size: 14px;
      font-weight: 600;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      border-radius: var(--radius);
      text-decoration: none;
      cursor: pointer;
      border: none;
      position: relative;
      overflow: hidden;
      z-index: 1;
      transition: color 0.35s ease;
    }
    .btn-primary {
      background: transparent;
      border: 1.5px solid var(--accent);
      color: var(--accent);
    }
    .btn-primary::before {
      content: '';
      position: absolute;
      top: 0; left: -100%; width: 100%; height: 100%;
      background: var(--accent);
      transition: left 0.35s cubic-bezier(0.16, 1, 0.3, 1);
      z-index: -1;
    }
    .btn-primary:hover { color: var(--bg); }
    .btn-primary:hover::before { left: 0; }

    /* --- Sections --- */
    section { padding: 72px 0; }
    section.alt { background: var(--bg-alt); }
    @media (min-width: 768px) { section { padding: 100px 0; } }

    .section-eyebrow {
      font-size: 14px;
      font-weight: 600;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 12px;
    }
    .section-eyebrow::before {
      content: '';
      display: block;
      width: 40px;
      height: 2px;
      background: var(--accent);
      margin-bottom: 16px;
    }
    .section-headline {
      font-size: 40px;
      line-height: 1.05;
      margin-bottom: 16px;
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

    /* --- Cards --- */
    .grid-3 {
      display: grid;
      grid-template-columns: 1fr;
      gap: 16px;
      margin-top: 40px;
    }
    @media (min-width: 768px) {
      .grid-3 { grid-template-columns: repeat(3, 1fr); gap: 20px; }
    }

    .card {
      background: transparent;
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 32px;
      transition: all 0.35s ease;
    }
    .card:hover {
      border-color: var(--accent);
      box-shadow: 0 0 30px var(--accent-glow);
      transform: translateY(-2px);
    }
    .card h3 {
      font-size: 22px;
      font-weight: 600;
      margin-bottom: 10px;
    }
    .card p {
      font-size: 16px;
      color: var(--text-muted);
      line-height: 1.6;
    }

    /* --- Scroll Reveal --- */
    .reveal {
      opacity: 0;
      clip-path: inset(0 0 100% 0);
      transition: opacity 0.8s ease-out, clip-path 0.8s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .reveal.visible {
      opacity: 1;
      clip-path: inset(0 0 0% 0);
    }
    .reveal-group .reveal:nth-child(2) { transition-delay: 0.1s; }
    .reveal-group .reveal:nth-child(3) { transition-delay: 0.2s; }

    /* --- Dividers --- */
    .divider {
      height: 1px;
      background: var(--border);
      border: none;
      margin: 0;
    }

    /* --- Reduced Motion --- */
    @media (prefers-reduced-motion: reduce) {
      .reveal { opacity: 1; clip-path: none; transition: none; }
      .hero-eyebrow, .hero h1, .hero-body, .hero .btn {
        opacity: 1; transform: none; clip-path: none; animation: none;
      }
    }
  </style>
</head>
<body>

  <!-- PRELOADER: Use preloader skill. Dark theme. Match --bg and --accent. -->

  <header>
    <nav class="container">
      <!-- Logo + nav links (white text on dark) -->
    </nav>
  </header>

  <main>
    <!-- HERO with background image -->
    <section class="hero">
      <div class="hero-bg" style="background-image: url('images/hero.jpg');"></div>
      <div class="hero-overlay"></div>
      <div class="container">
        <div class="hero-content">
          <p class="hero-eyebrow">[Eyebrow text]</p>
          <h1>[Hero headline]</h1>
          <p class="hero-body">[Supporting text]</p>
          <a href="#" class="btn btn-primary">[CTA]</a>
        </div>
      </div>
    </section>

    <hr class="divider">

    <!-- SECTION -->
    <section>
      <div class="container">
        <p class="section-eyebrow reveal">[Eyebrow]</p>
        <h2 class="section-headline reveal">[Headline]</h2>
        <p class="section-body reveal">[Body]</p>
        <div class="grid-3 reveal-group">
          <div class="card reveal"><h3>[Title]</h3><p>[Description]</p></div>
          <div class="card reveal"><h3>[Title]</h3><p>[Description]</p></div>
          <div class="card reveal"><h3>[Title]</h3><p>[Description]</p></div>
        </div>
      </div>
    </section>

    <hr class="divider">

    <!-- Additional sections follow same pattern -->
  </main>

  <footer>
    <div class="container">
      <!-- Footer: light text on dark -->
    </div>
  </footer>

  <script>
    document.addEventListener('DOMContentLoaded', function() {
      var reveals = document.querySelectorAll('.reveal');
      var observer = new IntersectionObserver(function(entries) {
        entries.forEach(function(entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            observer.unobserve(entry.target);
          }
        });
      }, { threshold: 0.12, rootMargin: '0px 0px -60px 0px' });
      reveals.forEach(function(el) { observer.observe(el); });

      // Parallax (desktop only)
      if (window.innerWidth >= 768) {
        var heroBg = document.querySelector('.hero-bg');
        if (heroBg) {
          window.addEventListener('scroll', function() {
            heroBg.style.transform = 'translateY(' + (window.pageYOffset * 0.3) + 'px)';
          }, { passive: true });
        }
      }
    });
  </script>

</body>
</html>
```

## When to Deviate

Dark Prestige is the most dramatic pattern. Push it further by:
- Using a single neon accent on near-black for maximum contrast
- Adding a subtle noise/grain overlay on the background for texture
- Using full-bleed before/after image sliders for detailing work
- Oversizing the hero headline even further (100px+ on desktop) for impact
