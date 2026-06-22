# Component Reference — Ad Proposal Builder

This file contains the complete CSS and HTML patterns for every component in the Zelix Labs ad proposal template. Copy these directly into new proposals.

## Table of Contents

1. [Base Styles & Variables](#base)
2. [Header](#header)
3. [Sticky Nav](#nav)
4. [Content Sections](#sections)
5. [Strategy Cards](#strategy-cards)
6. [Campaign Detail Tables](#detail-tables)
7. [Campaign Badges](#badges)
8. [Funnel Steps](#funnel)
9. [Budget Table (Dark Section)](#budget)
10. [Timeline](#timeline)
11. [KPI Cards](#kpi)
12. [Callout Boxes](#callout)
13. [Footer](#footer)
14. [Animations](#animations)
15. [Responsive](#responsive)
16. [Print Styles](#print)

---

## 1. Base Styles & Variables {#base}

```css
/* 
  DEFAULT PALETTE (Zelix fallback).
  When client brand colours are available, regenerate these variables
  using the client's primary and accent colours. See SKILL.md § Colour Strategy.
*/
:root {
  --navy: #1B3A5C;
  --navy-deep: #0F2640;
  --navy-light: #2A5580;
  --blue-accent: #4A90C4;
  --blue-soft: #6BAED6;
  --sky: #E8F2FA;
  --sky-light: #F4F9FD;
  --gold: #C8A96E;
  --gold-light: #E5D5B0;
  --white: #FFFFFF;
  --text: #1A2A3A;
  --text-light: #5A6A7A;
  --text-muted: #6E7D8C;
  --border: #D4DEE8;
  --success: #2D8B5F;
  --font-display: 'DM Serif Display', Georgia, serif;
  --font-body: 'Plus Jakarta Sans', sans-serif;
}

* { margin: 0; padding: 0; box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  font-family: var(--font-body);
  font-size: 18px;
  line-height: 1.7;
  color: var(--text);
  background: var(--white);
  -webkit-font-smoothing: antialiased;
}
h1, h2, h3, h4, .headline, .sub-headline {
  text-wrap: balance;
  word-break: normal;
  overflow-wrap: normal;
}
```

## 2. Header {#header}

```css
.proposal-header {
  background: linear-gradient(165deg, var(--navy-deep) 0%, var(--navy) 45%, var(--navy-light) 100%);
  color: var(--white);
  padding: 60px 40px 80px;
  position: relative;
  overflow: hidden;
}
.proposal-header::before {
  content: '';
  position: absolute;
  top: -50%; right: -20%;
  width: 600px; height: 600px;
  background: radial-gradient(circle, rgba(74,144,196,0.12) 0%, transparent 70%);
  border-radius: 50%;
  pointer-events: none;
}
.proposal-header::after {
  content: '';
  position: absolute;
  bottom: -30%; left: -10%;
  width: 400px; height: 400px;
  background: radial-gradient(circle, rgba(200,169,110,0.08) 0%, transparent 70%);
  border-radius: 50%;
  pointer-events: none;
}
.header-inner {
  max-width: 1100px;
  margin: 0 auto;
  position: relative;
  z-index: 1;
}
.header-logos {
  display: flex; align-items: center; gap: 24px;
  margin-bottom: 60px; flex-wrap: wrap;
}
.header-logos img.client-logo {
  height: 90px; width: auto; object-fit: contain;
  filter: brightness(0) invert(1);
}
.header-logos .logo-divider {
  width: 1px; height: 50px; background: rgba(255,255,255,0.25);
}
.header-logos img.agency-logo {
  height: 44px; width: auto; object-fit: contain;
  /* No filter needed — use the white logo variant directly */
}
.header-eyebrow {
  font-size: 14px; font-weight: 700; letter-spacing: 0.1em;
  text-transform: uppercase; color: var(--gold); margin-bottom: 16px;
}
.header-title {
  font-family: var(--font-display);
  font-size: 52px; line-height: 1.12; font-weight: 400;
  margin-bottom: 20px; max-width: 700px;
}
.header-subtitle {
  font-size: 19px; line-height: 1.7; color: rgba(255,255,255,0.75);
  max-width: 600px; margin-bottom: 40px;
}
.header-meta {
  display: flex; gap: 40px; flex-wrap: wrap;
  padding-top: 30px; border-top: 1px solid rgba(255,255,255,0.12);
}
.header-meta-item { display: flex; flex-direction: column; gap: 4px; }
.header-meta-label {
  font-size: 13px; font-weight: 700; letter-spacing: 0.08em;
  text-transform: uppercase; color: rgba(255,255,255,0.45);
}
.header-meta-value { font-size: 16px; font-weight: 600; color: var(--white); }
```

### Header HTML Pattern

```html
<header class="proposal-header">
  <div class="header-inner">
    <div class="header-logos">
      <img src="CLIENT_LOGO_URL" alt="CLIENT_NAME logo" class="client-logo">
      <div class="logo-divider"></div>
      <img src="https://www.zetamedialabs.com/images/whitelogo-nobg.png" alt="Zelix Labs logo" class="agency-logo">
    </div>
    <div class="header-eyebrow">PROPOSAL_TYPE</div>
    <h1 class="header-title">HEADLINE</h1>
    <p class="header-subtitle">SUBTITLE</p>
    <div class="header-meta">
      <div class="header-meta-item">
        <span class="header-meta-label">Prepared For</span>
        <span class="header-meta-value">CLIENT_NAME</span>
      </div>
      <div class="header-meta-item">
        <span class="header-meta-label">Prepared By</span>
        <span class="header-meta-value">TEAM_MEMBER</span>
      </div>
      <div class="header-meta-item">
        <span class="header-meta-label">Vetted By</span>
        <span class="header-meta-value">Brandon Chen, Performance Specialist 🇸🇬<br>Ryan Chua, Director 🇸🇬</span>
      </div>
      <div class="header-meta-item">
        <span class="header-meta-label">Date</span>
        <span class="header-meta-value">MONTH YEAR</span>
      </div>
      <div class="header-meta-item">
        <span class="header-meta-label">Location</span>
        <span class="header-meta-value">CLIENT_ADDRESS</span>
      </div>
      <div class="header-meta-item">
        <span class="header-meta-label">Status</span>
        <span class="header-meta-value" style="color:var(--gold);">Client Review</span>
      </div>
    </div>
  </div>
</header>
```

## 3. Sticky Nav {#nav}

```css
.proposal-nav {
  background: var(--white);
  border-bottom: 1px solid var(--border);
  padding: 0 40px;
  position: sticky; top: 0; z-index: 100;
  overflow-x: auto; -webkit-overflow-scrolling: touch;
}
.proposal-nav.scrolled { box-shadow: 0 2px 12px rgba(27,58,92,0.08); }
.proposal-nav-inner {
  max-width: 1100px; margin: 0 auto; display: flex; gap: 0;
}
.proposal-nav a {
  display: block; padding: 18px 20px;
  font-size: 14px; font-weight: 600; color: var(--text-light);
  text-decoration: none; white-space: nowrap;
  border-bottom: 2px solid transparent;
  transition: color 0.25s, border-color 0.25s;
}
.proposal-nav a:hover { color: var(--navy); border-bottom-color: var(--blue-accent); }
.proposal-nav a.active { color: var(--navy); border-bottom-color: var(--navy); }
```

## 4. Content Sections {#sections}

```css
.section { max-width: 1100px; margin: 0 auto; padding: 80px 40px; }
.section + .section { border-top: 1px solid var(--border); }
.section-eyebrow {
  font-size: 14px; font-weight: 700; letter-spacing: 0.1em;
  text-transform: uppercase; color: var(--blue-accent); margin-bottom: 12px;
}
.section-title {
  font-family: var(--font-display);
  font-size: 40px; line-height: 1.15; color: var(--navy-deep); margin-bottom: 20px;
}
.section-intro {
  font-size: 18px; line-height: 1.7; color: var(--text-light);
  max-width: 700px; margin-bottom: 40px;
}
```

## 5. Strategy Cards {#strategy-cards}

```css
.strategy-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-top: 40px;
}
.strategy-card {
  border: 1px solid var(--border); border-radius: 12px;
  padding: 36px; background: var(--white); position: relative;
  transition: transform 0.35s ease, box-shadow 0.35s ease, border-color 0.35s ease;
}
.strategy-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 32px rgba(27,58,92,0.07);
  border-color: var(--blue-accent);
}
.strategy-card.featured {
  border-color: var(--navy);
  background: linear-gradient(180deg, var(--sky-light) 0%, var(--white) 100%);
}
.strategy-card.featured::before {
  content: 'PRIORITY'; position: absolute; top: 16px; right: 16px;
  font-size: 11px; font-weight: 700; letter-spacing: 0.1em;
  color: var(--white); background: var(--navy); padding: 4px 10px; border-radius: 4px;
}
.card-icon {
  width: 48px; height: 48px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-size: 22px; margin-bottom: 20px;
}
.card-icon.google { background: #E8F5E9; }
.card-icon.meta { background: #E3F2FD; }
.card-icon.retarget { background: #FFF3E0; }
.card-icon.local { background: #F3E5F5; }
.card-title {
  font-family: var(--font-display);
  font-size: 24px; line-height: 1.25; color: var(--navy-deep); margin-bottom: 12px;
}
.card-desc {
  font-size: 16px; line-height: 1.7; color: var(--text-light); margin-bottom: 20px;
}
.card-details { list-style: none; padding: 0; }
.card-details li {
  font-size: 15px; line-height: 1.6; color: var(--text);
  padding: 8px 0; border-bottom: 1px solid #EEF2F6;
  display: flex; align-items: flex-start; gap: 10px;
}
.card-details li:last-child { border-bottom: none; }
.card-details li::before {
  content: '→'; color: var(--blue-accent); font-weight: 700; flex-shrink: 0;
}
```

## 6. Campaign Detail Tables {#detail-tables}

```css
.campaign-block {
  margin-top: 48px; padding-top: 48px; border-top: 1px solid var(--border);
}
.campaign-block:first-of-type { border-top: none; padding-top: 0; }
.campaign-header { display: flex; align-items: center; gap: 16px; margin-bottom: 24px; }
.campaign-subtitle {
  font-family: var(--font-display);
  font-size: 28px; color: var(--navy-deep); margin-bottom: 12px;
}
.campaign-desc {
  font-size: 16px; line-height: 1.7; color: var(--text-light);
  max-width: 700px; margin-bottom: 28px;
}
.detail-table {
  width: 100%; border-collapse: collapse;
  border: 1px solid var(--border); border-radius: 8px; overflow: hidden;
}
.detail-table th {
  background: var(--sky-light); padding: 14px 20px;
  font-size: 13px; font-weight: 700; letter-spacing: 0.06em;
  text-transform: uppercase; color: var(--text-muted);
  text-align: left; border-bottom: 1px solid var(--border);
}
.detail-table td {
  padding: 14px 20px; font-size: 15px;
  border-bottom: 1px solid #EEF2F6; vertical-align: top; line-height: 1.6;
}
.detail-table tbody tr:last-child td { border-bottom: none; }
.detail-table .label-col {
  font-weight: 600; color: var(--navy-deep); width: 200px;
}
```

## 7. Campaign Badges {#badges}

```css
.campaign-badge {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 6px 14px; border-radius: 6px;
  font-size: 13px; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase;
}
.campaign-badge.google { background: #E8F5E9; color: #2D6A3F; }
.campaign-badge.meta { background: #E3F2FD; color: #1565C0; }
```

Add more badge types as needed:
```css
.campaign-badge.tiktok { background: #FCE4EC; color: #C62828; }
.campaign-badge.linkedin { background: #E8EAF6; color: #283593; }
```

## 8. Funnel Steps {#funnel}

```css
.funnel-wrap {
  background: var(--sky-light); border-radius: 16px;
  padding: 48px; margin-top: 40px; border: 1px solid var(--border);
}
.funnel-steps {
  display: grid; grid-template-columns: repeat(5, 1fr); gap: 16px; margin-top: 32px;
}
.funnel-step { text-align: center; position: relative; }
.funnel-step::after {
  content: '▸'; position: absolute; right: -14px; top: 30px;
  color: var(--blue-accent); font-size: 20px;
}
.funnel-step:last-child::after { display: none; }
.funnel-number {
  width: 44px; height: 44px; border-radius: 50%;
  background: var(--navy); color: var(--white);
  display: flex; align-items: center; justify-content: center;
  font-size: 16px; font-weight: 700; margin: 0 auto 12px;
}
.funnel-label {
  font-size: 14px; font-weight: 600; color: var(--navy-deep); line-height: 1.4;
}
.funnel-sublabel {
  font-size: 13px; font-weight: 500; color: var(--text-muted); margin-top: 4px;
}
```

Adjust `grid-template-columns` for funnels with more or fewer steps (e.g., `repeat(4, 1fr)` for 4 steps).

## 9. Budget Table (Dark Section) {#budget}

```css
.budget-section {
  background: var(--navy-deep); color: var(--white); padding: 80px 40px;
}
.budget-inner { max-width: 1100px; margin: 0 auto; }
.budget-table-wrap {
  margin-top: 40px; border-radius: 12px; overflow: hidden;
  border: 1px solid rgba(255,255,255,0.1);
}
.budget-table { width: 100%; border-collapse: collapse; }
.budget-table thead th {
  background: rgba(255,255,255,0.06); padding: 16px 24px;
  font-size: 13px; font-weight: 700; letter-spacing: 0.08em;
  text-transform: uppercase; color: rgba(255,255,255,0.5);
  text-align: left; border-bottom: 1px solid rgba(255,255,255,0.08);
}
.budget-table tbody td {
  padding: 18px 24px; font-size: 16px;
  border-bottom: 1px solid rgba(255,255,255,0.06); vertical-align: top;
}
.budget-table tbody tr:last-child td { border-bottom: none; }
.budget-table .row-label { font-weight: 600; color: var(--white); }
.budget-table .row-desc {
  color: rgba(255,255,255,0.55); font-size: 14px; margin-top: 4px; line-height: 1.5;
}
.budget-table .row-amount { font-weight: 700; color: var(--gold); white-space: nowrap; }
.budget-table .row-note { color: rgba(255,255,255,0.55); font-size: 14px; }
.budget-total-row td {
  background: rgba(200,169,110,0.1);
  border-top: 2px solid var(--gold) !important;
  font-size: 18px !important;
}
.budget-note {
  margin-top: 24px; font-size: 15px; line-height: 1.7;
  color: rgba(255,255,255,0.5); max-width: 700px;
}
```

## 10. Timeline {#timeline}

```css
.timeline { margin-top: 40px; }
.timeline-item {
  display: grid; grid-template-columns: 100px 1fr; gap: 32px;
  padding: 32px 0; border-bottom: 1px solid var(--border); position: relative;
}
.timeline-item:last-child { border-bottom: none; }
.timeline-phase {
  font-size: 13px; font-weight: 700; letter-spacing: 0.08em;
  text-transform: uppercase; color: var(--blue-accent); padding-top: 4px;
}
.timeline-title {
  font-family: var(--font-display);
  font-size: 24px; color: var(--navy-deep); margin-bottom: 8px;
}
.timeline-desc {
  font-size: 16px; line-height: 1.7; color: var(--text-light); max-width: 700px;
}
.timeline-tasks {
  margin-top: 16px; list-style: none; padding: 0;
  display: grid; grid-template-columns: 1fr 1fr; gap: 6px 24px;
}
.timeline-tasks li {
  font-size: 15px; color: var(--text); padding: 4px 0;
  display: flex; align-items: center; gap: 8px;
}
.timeline-tasks li::before {
  content: ''; width: 6px; height: 6px; border-radius: 50%;
  background: var(--blue-accent); flex-shrink: 0;
}
```

## 11. KPI Cards {#kpi}

```css
.kpi-grid {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; margin-top: 40px;
}
.kpi-card {
  background: var(--sky-light); border-radius: 12px; padding: 28px; text-align: center;
}
.kpi-value {
  font-family: var(--font-display);
  font-size: 36px; color: var(--navy); margin-bottom: 4px;
}
.kpi-label { font-size: 14px; font-weight: 600; color: var(--text-muted); }
.kpi-context { font-size: 13px; font-weight: 500; color: var(--text-muted); margin-top: 4px; }
```

## 12. Callout Boxes {#callout}

```css
.callout {
  border-left: 3px solid var(--gold); background: var(--sky-light);
  padding: 24px 28px; border-radius: 0 8px 8px 0; margin: 32px 0;
}
.callout-title {
  font-size: 15px; font-weight: 700; color: var(--navy-deep); margin-bottom: 8px;
}
.callout-text { font-size: 16px; line-height: 1.7; color: var(--text-light); }
```

For dark-background callouts (inside budget section):
```css
style="background:rgba(255,255,255,0.04);border-left-color:var(--gold);"
/* Title: */ style="color:var(--gold);"
/* Text: */ style="color:rgba(255,255,255,0.6);"
```

## 13. Footer {#footer}

```css
.proposal-footer {
  background: var(--navy-deep); color: var(--white);
  padding: 60px 40px; text-align: center;
}
.footer-inner { max-width: 600px; margin: 0 auto; }
.footer-title {
  font-family: var(--font-display); font-size: 32px; margin-bottom: 16px;
}
.footer-text {
  font-size: 16px; line-height: 1.7; color: rgba(255,255,255,0.6); margin-bottom: 32px;
}
.footer-contact {
  display: inline-flex; align-items: center; gap: 10px;
  background: rgba(255,255,255,0.08); padding: 14px 28px; border-radius: 8px;
  font-size: 16px; font-weight: 600; color: var(--white);
  text-decoration: none; transition: background 0.25s;
}
.footer-contact:hover { background: rgba(255,255,255,0.14); }
.footer-branding {
  margin-top: 48px; padding-top: 32px;
  border-top: 1px solid rgba(255,255,255,0.08);
}
.footer-branding img { height: 28px; opacity: 0.5; }
.footer-branding p {
  font-size: 13px; font-weight: 500; color: rgba(255,255,255,0.3); margin-top: 8px;
}
```

### Footer HTML Pattern

```html
<footer class="proposal-footer">
  <div class="footer-inner">
    <h2 class="footer-title">Let's get your first campaigns live</h2>
    <p class="footer-text">URGENCY_AND_NEXT_STEP_TEXT</p>
    <a href="https://wa.me/6596686186" target="_blank" class="footer-contact">
      💬 Chat with us on WhatsApp
    </a>
    <div class="footer-branding">
      <img src="https://www.zetamedialabs.com/images/whitelogo-nobg.png" alt="Zelix Labs">
      <p>Prepared by TEAM_MEMBER. Vetted by Brandon Chen, Performance Specialist 🇸🇬 and Ryan Chua, Director 🇸🇬. Confidential.</p>
    </div>
  </div>
</footer>
```

## 14. Animations {#animations}

```css
@media (prefers-reduced-motion: no-preference) {
  .animate-in {
    opacity: 0; transform: translateY(24px);
    transition: opacity 0.6s ease-out, transform 0.6s ease-out;
  }
  .animate-in.visible { opacity: 1; transform: translateY(0); }
  .stagger-1 { transition-delay: 0.1s; }
  .stagger-2 { transition-delay: 0.2s; }
  .stagger-3 { transition-delay: 0.3s; }
  .stagger-4 { transition-delay: 0.4s; }
  .proposal-header .header-eyebrow,
  .proposal-header .header-title,
  .proposal-header .header-subtitle,
  .proposal-header .header-meta {
    opacity: 0; transform: translateY(16px);
    animation: headerReveal 0.7s ease-out forwards;
  }
  .proposal-header .header-title { animation-delay: 0.15s; }
  .proposal-header .header-subtitle { animation-delay: 0.3s; }
  .proposal-header .header-meta { animation-delay: 0.45s; }
  @keyframes headerReveal { to { opacity: 1; transform: translateY(0); } }
}
```

### JavaScript (place before closing `</body>`)

```javascript
document.addEventListener('DOMContentLoaded', function() {
  var prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (prefersReduced) {
    document.querySelectorAll('.animate-in').forEach(function(el) {
      el.classList.add('visible');
    });
  } else {
    var observer = new IntersectionObserver(function(entries) {
      entries.forEach(function(entry) {
        if (entry.isIntersecting) {
          var el = entry.target;
          var parent = el.parentElement;
          if (parent && parent.classList.contains('strategy-grid')) {
            var siblings = Array.from(parent.querySelectorAll('.animate-in'));
            var idx = siblings.indexOf(el);
            el.style.transitionDelay = (idx * 0.1) + 's';
          }
          el.classList.add('visible');
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -30px 0px' });

    document.querySelectorAll('.animate-in').forEach(function(el) {
      observer.observe(el);
    });
  }

  // Nav shadow on scroll
  var nav = document.querySelector('.proposal-nav');
  if (nav) {
    window.addEventListener('scroll', function() {
      nav.classList.toggle('scrolled', window.scrollY > 20);
    }, { passive: true });
  }

  // Active nav link tracking
  var navLinks = document.querySelectorAll('.proposal-nav a');
  var sections = [];
  navLinks.forEach(function(link) {
    var id = link.getAttribute('href');
    if (id && id.startsWith('#')) {
      var target = document.querySelector(id);
      if (target) sections.push({ el: target, link: link });
    }
  });

  if (sections.length) {
    var sectionObserver = new IntersectionObserver(function(entries) {
      entries.forEach(function(entry) {
        var match = sections.find(function(s) { return s.el === entry.target; });
        if (match && entry.isIntersecting) {
          navLinks.forEach(function(l) { l.classList.remove('active'); });
          match.link.classList.add('active');
        }
      });
    }, { threshold: 0.15, rootMargin: '-80px 0px -50% 0px' });

    sections.forEach(function(s) { sectionObserver.observe(s.el); });
  }

  // Smooth scroll for nav links
  navLinks.forEach(function(link) {
    link.addEventListener('click', function(e) {
      var href = this.getAttribute('href');
      if (href && href.startsWith('#')) {
        var target = document.querySelector(href);
        if (target) {
          e.preventDefault();
          var offset = nav ? nav.offsetHeight : 0;
          var top = target.getBoundingClientRect().top + window.pageYOffset - offset - 12;
          window.scrollTo({ top: top, behavior: 'smooth' });
        }
      }
    });
  });
});
```

## 15. Responsive {#responsive}

```css
@media (max-width: 767px) {
  .proposal-header { padding: 40px 24px 60px; }
  .header-title { font-size: 36px; }
  .header-subtitle { font-size: 17px; }
  .header-meta { gap: 20px; }
  .header-logos img.client-logo { height: 70px; }
  .header-logos img.agency-logo { height: 28px; }
  .header-logos .logo-divider { height: 36px; }
  .header-meta-item { min-width: calc(50% - 12px); }

  .section { padding: 60px 24px; }
  .section-title { font-size: 32px; }
  .section-intro { font-size: 16px; }

  .proposal-nav { padding: 0 16px; }
  .proposal-nav a { padding: 14px 14px; font-size: 13px; }
  .proposal-nav-inner { -ms-overflow-style: none; scrollbar-width: none; }
  .proposal-nav-inner::-webkit-scrollbar { display: none; }

  .strategy-grid { grid-template-columns: 1fr; }
  .strategy-card { padding: 28px; }
  .card-title { font-size: 22px; }
  .card-desc { font-size: 16px; }
  .card-details li { font-size: 16px; line-height: 1.65; padding: 10px 0; }

  .funnel-steps { grid-template-columns: 1fr; gap: 12px; }
  .funnel-step { text-align: left; display: flex; align-items: center; gap: 16px; }
  .funnel-step::after { display: none; }
  .funnel-number { margin: 0; flex-shrink: 0; }
  .funnel-wrap { padding: 24px; }
  .funnel-label { font-size: 15px; }

  .kpi-grid { grid-template-columns: 1fr 1fr; gap: 16px; }
  .kpi-card { padding: 24px 16px; }
  .kpi-value { font-size: 30px; }
  .kpi-label { font-size: 13px; font-weight: 700; }

  .timeline-item { grid-template-columns: 1fr; gap: 8px; padding: 28px 0; }
  .timeline-phase { font-size: 12px; }
  .timeline-title { font-size: 22px; }
  .timeline-desc { font-size: 16px; }
  .timeline-tasks { grid-template-columns: 1fr; }
  .timeline-tasks li { font-size: 15px; }

  .budget-section { padding: 60px 24px; }
  .budget-table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }
  .budget-table { min-width: 640px; }
  .budget-table thead th { padding: 12px 16px; font-size: 11px; }
  .budget-table tbody td { padding: 14px 16px; font-size: 15px; }

  .detail-table .label-col { width: auto; min-width: 120px; }
  .detail-table td { font-size: 15px; padding: 12px 16px; }
  .detail-table th { padding: 12px 16px; }

  .campaign-subtitle { font-size: 24px; }
  .campaign-desc { font-size: 16px; }

  .callout { padding: 20px 24px; }
  .callout-text { font-size: 16px; }

  .proposal-footer { padding: 48px 24px; }
  .footer-title { font-size: 26px; }
  .footer-text { font-size: 16px; }
  .footer-contact { font-size: 16px; padding: 14px 24px; }
}

@media (max-width: 374px) {
  .header-title { font-size: 32px; }
  .section-title { font-size: 28px; }
  .kpi-grid { grid-template-columns: 1fr; }
}
```

## 16. Print Styles {#print}

```css
@media print {
  .proposal-nav { display: none; }
  .animate-in { opacity: 1 !important; transform: none !important; }
  .strategy-card:hover { transform: none; box-shadow: none; }
  .budget-section { background: #fff !important; color: #000 !important; }
  .budget-table .row-amount { color: #1B3A5C !important; }
  .budget-table .row-label { color: #000 !important; }
  .budget-table .row-desc,
  .budget-table .row-note { color: #555 !important; }
  .budget-table thead th { color: #555 !important; background: #f5f5f5 !important; }
  .budget-table tbody td { border-bottom-color: #ddd !important; }
  .budget-total-row td { background: #f9f6ee !important; border-top-color: #C8A96E !important; }
  .proposal-header { background: #1B3A5C !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .callout { break-inside: avoid; }
  .section { break-inside: avoid; }
  body { font-size: 14px; }
}
```
