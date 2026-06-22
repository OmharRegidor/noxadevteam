# Pattern A: Clean Aura

Light, airy, trustworthy. Smooth fade-in animations, soft border radius, generous whitespace, warm neutrals. This is the 'safe' pattern that works for any client who needs to feel approachable and professional.

## Colour Palette

```css
:root {
  --bg: #FAFAF8;
  --bg-alt: #F2F0EC;
  --text: #1A1A1A;
  --text-muted: #6B6B6B;
  --accent: #2A7D5F;         /* Warm sage green, swap per client brand */
  --accent-light: #E8F5EE;
  --border: rgba(0, 0, 0, 0.06);
  --card-bg: #FFFFFF;
  --shadow: 0 2px 20px rgba(0, 0, 0, 0.04);
  --shadow-hover: 0 8px 30px rgba(0, 0, 0, 0.08);
  --radius: 12px;
  --radius-sm: 8px;
  --radius-lg: 20px;
}
```

### Colour customisation per client
- The accent colour is the main variable to swap. Pick from the client's brand.
- If no brand colour exists, use warm greens, soft blues, or terracotta tones. Avoid saturated primaries.
- `--bg` stays in the warm off-white range. Pure white (#FFFFFF) feels clinical. Off-white feels welcoming.

## Typography

### Font stack
```css
/* Display font: clean geometric sans */
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap');

/* Body font: same family for cohesion, or swap to a softer option */
:root {
  --font-display: 'DM Sans', sans-serif;
  --font-body: 'DM Sans', sans-serif;
}
```

### Alternative font pairings (rotate between clients)
- **Option 2**: Display: 'Plus Jakarta Sans', Body: 'Plus Jakarta Sans'
- **Option 3**: Display: 'Outfit', Body: 'Source Sans 3'
- **Option 4**: Display: 'Sora', Body: 'DM Sans'

Pick a different pairing for each client to avoid repetition.

### Weight usage
- Hero headline: 700
- Section headlines: 600
- Sub-headlines: 500
- Body text: 400
- Eyebrow/labels: 600, uppercase, letter-spacing 0.08em

## Animation Specs

### Core animation: Fade-in-up
The signature animation for Clean Aura. Elements fade in and rise gently into position.

```css
/* Base animation class */
.reveal {
  opacity: 0;
  transform: translateY(24px);
  transition: opacity 0.7s ease-out, transform 0.7s ease-out;
}

.reveal.visible {
  opacity: 1;
  transform: translateY(0);
}
```

### Stagger delays for grouped elements
When multiple elements in the same section animate in, stagger them:

```css
.reveal-group .reveal:nth-child(1) { transition-delay: 0s; }
.reveal-group .reveal:nth-child(2) { transition-delay: 0.12s; }
.reveal-group .reveal:nth-child(3) { transition-delay: 0.15s; }
.reveal-group .reveal:nth-child(4) { transition-delay: 0.18s; }
```

### Hero animation sequence
The hero section uses a slightly different sequence: elements cascade in from top to bottom.

```css
.hero-eyebrow {
  opacity: 0;
  transform: translateY(16px);
  animation: heroFadeIn 0.6s ease-out 0.2s forwards;
}
.hero-headline {
  opacity: 0;
  transform: translateY(20px);
  animation: heroFadeIn 0.7s ease-out 0.35s forwards;
}
.hero-body {
  opacity: 0;
  transform: translateY(16px);
  animation: heroFadeIn 0.6s ease-out 0.5s forwards;
}
.hero-cta {
  opacity: 0;
  transform: translateY(12px);
  animation: heroFadeIn 0.5s ease-out 0.65s forwards;
}

@keyframes heroFadeIn {
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
```

### Button hover
```css
.btn {
  transition: all 0.3s ease;
  border-radius: var(--radius);
}
.btn:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-hover);
}
```

### Card hover
```css
.card {
  transition: all 0.3s ease;
  box-shadow: var(--shadow);
  border-radius: var(--radius);
}
.card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-hover);
}
```

### Scroll trigger script
```javascript
document.addEventListener('DOMContentLoaded', function() {
  const reveals = document.querySelectorAll('.reveal');
  const observer = new IntersectionObserver(function(entries) {
    entries.forEach(function(entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });

  reveals.forEach(function(el) { observer.observe(el); });
});
```

## Layout Patterns

### Section structure
- Sections alternate between `--bg` and `--bg-alt` backgrounds
- Content max-width: 1200px, centred
- Text blocks max-width: 680px (within the 720px zeta-web-standards limit)
- Cards use a 3-column grid on desktop, single column on mobile
- Generous padding: 100px vertical on desktop, 64px on mobile

### Grid pattern
```css
.grid-3 {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}
@media (max-width: 767px) {
  .grid-3 {
    grid-template-columns: 1fr;
    gap: 20px;
  }
}
```

### Image treatment
- All images use `border-radius: var(--radius)`
- Soft shadow beneath: `box-shadow: var(--shadow)`
- On hover (if interactive): subtle scale `transform: scale(1.02)` with 0.4s transition

## Starter Scaffold

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>[Primary Keyword] | [Business Name]</title>
  <meta name="description" content="[Compelling description under 160 chars]">
  <link rel="canonical" href="[URL]">

  <!-- OG Tags -->
  <meta property="og:title" content="[Business Name]">
  <meta property="og:description" content="[Description]">
  <meta property="og:image" content="images/og-share.jpg">
  <meta property="og:url" content="[URL]">
  <meta property="og:type" content="website">

  <!-- Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap" rel="stylesheet">

  <style>
    /* ========================================
       PATTERN A: CLEAN AURA
       Design System: Light, airy, trustworthy
       ======================================== */

    :root {
      --bg: #FAFAF8;
      --bg-alt: #F2F0EC;
      --text: #1A1A1A;
      --text-muted: #6B6B6B;
      --accent: #2A7D5F;
      --accent-light: #E8F5EE;
      --border: rgba(0, 0, 0, 0.06);
      --card-bg: #FFFFFF;
      --shadow: 0 2px 20px rgba(0, 0, 0, 0.04);
      --shadow-hover: 0 8px 30px rgba(0, 0, 0, 0.08);
      --radius: 12px;
      --radius-sm: 8px;
      --radius-lg: 20px;
      --font-display: 'DM Sans', sans-serif;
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

    h1, h2, h3 { font-family: var(--font-display); text-wrap: balance; }

    .container { max-width: 1200px; margin: 0 auto; padding: 0 24px; }
    @media (min-width: 768px) { .container { padding: 0 48px; } }

    /* --- Hero --- */
    .hero {
      min-height: 100vh;
      min-height: 100svh;
      display: flex;
      align-items: center;
      background: var(--bg);
      overflow: hidden;
      padding: 120px 0 80px;
    }
    .hero-content { max-width: 680px; }
    .hero-eyebrow {
      font-size: 14px;
      font-weight: 600;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 12px;
      opacity: 0; transform: translateY(16px);
      animation: heroFadeIn 0.6s ease-out 0.2s forwards;
    }
    .hero h1 {
      font-size: 48px;
      font-weight: 700;
      line-height: 1.1;
      margin-bottom: 20px;
      opacity: 0; transform: translateY(20px);
      animation: heroFadeIn 0.7s ease-out 0.35s forwards;
    }
    .hero-body {
      font-size: 19px;
      color: var(--text-muted);
      max-width: 560px;
      margin-bottom: 28px;
      opacity: 0; transform: translateY(16px);
      animation: heroFadeIn 0.6s ease-out 0.5s forwards;
    }
    .hero .btn {
      opacity: 0; transform: translateY(12px);
      animation: heroFadeIn 0.5s ease-out 0.65s forwards;
    }

    @media (min-width: 768px) {
      .hero h1 { font-size: 60px; }
    }

    @keyframes heroFadeIn {
      to { opacity: 1; transform: translateY(0); }
    }

    /* --- Buttons --- */
    .btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 14px 28px;
      font-size: 16px;
      font-weight: 600;
      border-radius: var(--radius);
      text-decoration: none;
      transition: all 0.3s ease;
      cursor: pointer;
      border: none;
    }
    .btn-primary {
      background: var(--accent);
      color: #fff;
    }
    .btn-primary:hover {
      transform: translateY(-2px);
      box-shadow: var(--shadow-hover);
    }
    .btn-secondary {
      background: transparent;
      color: var(--text);
      border: 1.5px solid var(--border);
    }
    .btn-secondary:hover {
      border-color: var(--accent);
      color: var(--accent);
    }

    /* --- Sections --- */
    section { padding: 80px 0; }
    section.alt { background: var(--bg-alt); }
    @media (min-width: 768px) { section { padding: 100px 0; } }

    .section-eyebrow {
      font-size: 14px;
      font-weight: 600;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 10px;
    }
    .section-headline {
      font-size: 36px;
      font-weight: 600;
      line-height: 1.15;
      margin-bottom: 16px;
    }
    .section-body {
      font-size: 18px;
      color: var(--text-muted);
      max-width: 600px;
      line-height: 1.7;
    }

    @media (min-width: 768px) {
      .section-headline { font-size: 42px; }
    }

    /* --- Cards --- */
    .grid-3 {
      display: grid;
      grid-template-columns: 1fr;
      gap: 20px;
      margin-top: 40px;
    }
    @media (min-width: 768px) {
      .grid-3 { grid-template-columns: repeat(3, 1fr); gap: 24px; }
    }

    .card {
      background: var(--card-bg);
      border-radius: var(--radius);
      padding: 32px;
      box-shadow: var(--shadow);
      transition: all 0.3s ease;
    }
    .card:hover {
      transform: translateY(-4px);
      box-shadow: var(--shadow-hover);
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
      transform: translateY(24px);
      transition: opacity 0.7s ease-out, transform 0.7s ease-out;
    }
    .reveal.visible {
      opacity: 1;
      transform: translateY(0);
    }
    .reveal-group .reveal:nth-child(2) { transition-delay: 0.12s; }
    .reveal-group .reveal:nth-child(3) { transition-delay: 0.15s; }
    .reveal-group .reveal:nth-child(4) { transition-delay: 0.18s; }

    /* --- Images --- */
    img {
      max-width: 100%;
      height: auto;
      border-radius: var(--radius);
    }

    /* --- Reduced Motion --- */
    @media (prefers-reduced-motion: reduce) {
      .reveal { opacity: 1; transform: none; transition: none; }
      .hero-eyebrow, .hero h1, .hero-body, .hero .btn {
        opacity: 1; transform: none; animation: none;
      }
    }
  </style>
</head>
<body>

  <!-- PRELOADER: Use preloader skill. Match --bg and --accent vars. -->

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
          <p class="hero-eyebrow">[Eyebrow text]</p>
          <h1>[Hero headline, 12 words max]</h1>
          <p class="hero-body">[Supporting text, 2 sentences max]</p>
          <a href="#" class="btn btn-primary">[CTA: what happens next]</a>
        </div>
      </div>
    </section>

    <!-- SECTION: Services / Features -->
    <section class="alt">
      <div class="container">
        <p class="section-eyebrow reveal">[Eyebrow]</p>
        <h2 class="section-headline reveal">[Section headline]</h2>
        <p class="section-body reveal">[Section body text]</p>
        <div class="grid-3 reveal-group">
          <div class="card reveal">
            <h3>[Card title]</h3>
            <p>[Card description]</p>
          </div>
          <div class="card reveal">
            <h3>[Card title]</h3>
            <p>[Card description]</p>
          </div>
          <div class="card reveal">
            <h3>[Card title]</h3>
            <p>[Card description]</p>
          </div>
        </div>
      </div>
    </section>

    <!-- SECTION: About / Story -->
    <section>
      <div class="container">
        <p class="section-eyebrow reveal">[Eyebrow]</p>
        <h2 class="section-headline reveal">[Headline]</h2>
        <p class="section-body reveal">[Body text]</p>
      </div>
    </section>

    <!-- SECTION: Social Proof -->
    <section class="alt">
      <div class="container">
        <p class="section-eyebrow reveal">[Eyebrow]</p>
        <h2 class="section-headline reveal">[Headline]</h2>
        <!-- Testimonials, stats, logos -->
      </div>
    </section>

    <!-- SECTION: FAQ -->
    <section>
      <div class="container">
        <h2 class="section-headline reveal">[FAQ headline]</h2>
        <!-- FAQ items: 3-5 sentence answers, paragraph spacing -->
      </div>
    </section>

    <!-- SECTION: Final CTA -->
    <section class="alt">
      <div class="container" style="text-align: center;">
        <h2 class="section-headline reveal">[Final CTA headline]</h2>
        <p class="section-body reveal" style="margin: 0 auto 28px;">[Supporting text]</p>
        <a href="#" class="btn btn-primary reveal">[CTA]</a>
      </div>
    </section>
  </main>

  <footer>
    <div class="container">
      <!-- Footer content -->
    </div>
  </footer>

  <!-- STICKY BAR: Use sticky-footer-bar skill if needed -->

  <script>
    // Scroll reveal
    document.addEventListener('DOMContentLoaded', function() {
      var reveals = document.querySelectorAll('.reveal');
      var observer = new IntersectionObserver(function(entries) {
        entries.forEach(function(entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            observer.unobserve(entry.target);
          }
        });
      }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });
      reveals.forEach(function(el) { observer.observe(el); });
    });
  </script>

</body>
</html>
```

## When to Deviate

Clean Aura is the most versatile pattern but can feel generic if overused. Push it further by:
- Swapping the accent colour to something unexpected (terracotta, dusty rose, deep teal)
- Using an asymmetric hero layout with a large image on one side
- Adding a subtle grain or noise texture to the background
- Using a more distinctive font pairing (Sora + Source Sans, or Outfit + DM Sans)
