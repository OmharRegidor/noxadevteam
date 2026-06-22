# Component Reference — Interactive Proposal (Style B)

This file contains the CSS variables, design patterns, and HTML structures for the Interactive Proposal style. This is the lighter, scroll-based format with video embeds, ad mockups, interactive sliders, and payment sections.

## Table of Contents

1. [Base Styles & Variables](#base)
2. [Hero / Header](#hero)
3. [Team Metadata Cards](#meta-cards)
4. [Status Row & At-a-Glance](#status)
5. [Photo Gallery Grid](#gallery)
6. [Campaign Scope Cards](#scope-cards)
7. [4-Layer Ad Structure](#four-layer)
8. [Facebook Feed Ad Mockups](#fb-mockups)
9. [Instagram Reels Ad Mockups](#ig-mockups)
10. [Google Search Ad Mockups](#google-mockups)
11. [Interactive Budget Slider](#slider)
12. [Pricing Plan Comparison](#pricing)
13. [Payment / SGQR Section](#payment)
14. [Footer](#footer)

---

## 1. Base Styles & Variables {#base}

```css
:root {
  --bg: #FAF8F5;
  --ink: #1A1A1A;
  --ink-soft: #5A5A5A;
  --accent: #2D5BFF;
  --accent-light: #EBF0FF;
  --green: #0FA958;
  --green-light: #E8F8EF;
  --gold: #D4A843;
  --gold-light: #FFF8E7;
  --border: #E8E4DF;
  --card: #FFFFFF;
  --whatsapp: #25D366;
  --meta-blue: #1877F2;
  --radius: 12px;
  --radius-lg: 20px;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
  font-family: 'DM Sans', sans-serif;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.65;
  -webkit-font-smoothing: antialiased;
}
```

**Fonts**: Load `DM Sans` (body) and `Fraunces` (display) from Google Fonts.

```html
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,500;0,9..144,700;1,9..144,400&display=swap" rel="stylesheet">
```

**Container**: max-width 800px, centered.

---

## 2. Hero / Header {#hero}

Light background, centered text. Includes Zelix logo, badge pill, headline, subtitle, prepared-for card.

```css
.hero { padding: 60px 0 48px; text-align: center; }

.badge {
  display: inline-flex; align-items: center; gap: 8px;
  background: var(--accent-light); color: var(--accent);
  font-size: 13px; font-weight: 600; padding: 6px 16px;
  border-radius: 100px; letter-spacing: 0.02em; margin-bottom: 24px;
}

.hero h1 {
  font-family: 'Fraunces', serif;
  font-size: clamp(32px, 5vw, 48px); font-weight: 700;
  line-height: 1.15; margin-bottom: 16px;
}

.hero h1 span {
  background: linear-gradient(135deg, var(--whatsapp), #128C7E);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
```

**Logo**: Use `colorlogo-nobg.png` with `display: block; margin: 0 auto;` and height 44px.

**Prepared-for card**: `display: inline-flex` with avatar circle + label/name.

---

## 3. Team Metadata Cards {#meta-cards}

Two-column grid with photo avatars, name, role.

```css
.proposal-meta {
  display: grid; grid-template-columns: 1fr 1fr;
  gap: 16px; margin-top: 28px;
}

.meta-card {
  background: var(--card); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 16px 20px;
  display: flex; align-items: center; gap: 14px;
  text-align: left; /* Critical: override hero text-align: center */
}

.meta-card .meta-avatar {
  width: 48px; height: 48px; border-radius: 50%;
  overflow: hidden; flex-shrink: 0;
}

.meta-card .meta-avatar img {
  width: 100%; height: 100%; object-fit: cover;
}
```

**Team photos** (hosted):
- Brandon Chen: `https://www.zelixlabs.com/images/team/brandon-chen.png`
- Ryan Chua: `https://www.zelixlabs.com/images/team/ryan-chua.png`

---

## 4. Status Row & At-a-Glance {#status}

```css
.status-row {
  display: flex; align-items: center; justify-content: center;
  gap: 16px; margin-top: 24px; flex-wrap: wrap;
}

.status-pill {
  display: inline-flex; align-items: center; gap: 6px;
  font-size: 12px; font-weight: 600; padding: 5px 14px;
  border-radius: 100px; letter-spacing: 0.02em;
}

.status-pill.review { background: #FFF8E7; color: #B8860B; border: 1px solid #F0DFA0; }
.status-pill.date { background: var(--bg); color: var(--ink-soft); border: 1px solid var(--border); }

/* Pulsing dot for Client Review */
.status-pill.review .dot {
  width: 7px; height: 7px; border-radius: 50%;
  background: #D4A843; animation: pulse-dot 2s infinite;
}
```

**At-a-glance strip**: 5-column grid inside a card showing Client, Scope, Platforms, Launch, Setup Fee at a glance.

---

## 5. Campaign Scope Cards {#scope-cards}

3-column grid, colour-coded per audience. Each card shows campaign name, description, trial offer price.

Colours: green for kids, accent-blue for group adults, gold for private/trial adults.

---

## 6. 4-Layer Ad Structure {#four-layer}

2×2 grid showing the budget allocation strategy:

| Layer | Name | Budget | Colour |
|-------|------|--------|--------|
| 1 | 🧊 Cold Traffic → Landing Page | 45-50% | accent-blue |
| 2 | 💬 Cold CTWA → WhatsApp | 20-25% | green |
| 3 | 🔥 Retargeting → CTWA | 20-25% | gold |
| 4 | 🔄 Retargeting → Traffic | 5-10% | purple #7C3AED |

Each card has: numbered circle, emoji + title, description, budget percentage badge.

Below the grid: flywheel explanation box.

---

## 7. Facebook Feed Ad Mockups {#fb-mockups}

Horizontal scroll row of fixed-width cards (320-340px). Each card replicates a real Facebook feed ad:

- **Header**: 40px avatar circle + page name (bold, 15px) + "Sponsored · globe-icon" + dots menu
- **Body**: left-aligned, 15px, Helvetica/Arial
- **Media**: square aspect-ratio video with muted autoplay loop
- **CTA bar**: grey #F0F2F5 background, domain + headline + "Learn More" button
- **Reactions**: SVG reaction circles (not emoji) + count
- **Actions**: Like / Comment / Share bar with border-top inset

Key CSS: `text-align: left` on `.fb-ad`, `font-family: Helvetica, Arial, sans-serif`.

**Platform icons** (hosted):
- Facebook: `https://www.zelixlabs.com/images/assets/facebook-icon.webp`
- Google: `https://www.zelixlabs.com/images/assets/google-mini-icon.webp`

---

## 8. Instagram Reels Ad Mockups {#ig-mockups}

3-column grid of 9:16 aspect-ratio cards. Each overlay includes:
- Gradient overlay (dark at bottom)
- "Sponsored" pill top-left
- Sidebar icons (heart, comment, share, music)
- Account row with avatar + name + "Follow"
- Caption text (2-line clamp)
- White "Learn More" CTA button at bottom

---

## 9. Google Search Ad Mockups {#google-mockups}

Vertical stack of cards, each replicating a Google SERP:

- **Search bar**: Coloured "Google" logo (each letter separately coloured) + rounded input with query text + search icon
- **Tab bar**: All | Images | Maps | Videos (active state with blue underline)
- **Ad result**: "Sponsored" label + favicon circle + URL path + blue headline (20px, #1a0dab) + grey description (14px, #4d5156) + optional sitelinks grid (2×2)
- **Optional faded competitor**: 50% opacity below the main ad

Key CSS: `font-family: Arial, sans-serif` for all Google elements.

---

## 10. Interactive Budget Slider {#slider}

Range input from min to max ad spend. Updates in real-time:

- **Budget split bar**: 4-segment coloured bar matching the 4-layer structure
- **3 result cards**: WhatsApp conversations, Landing page visits, Trial bookings
- **Contextual note**: appears at higher spend thresholds

JS calculates separately for:
- Cold CTWA: SGD 10-15 per convo, 25% booking rate
- Retargeted CTWA: SGD 5-8 per convo, 40% booking rate
- Cold traffic: SGD 1-2 per visit, 2% booking rate
- Retargeted traffic: SGD 1-2 per visit, 4% booking rate

Slider thumb CSS needs both `-webkit-slider-thumb` and `-moz-range-thumb`.

---

## 11. Pricing Plan Comparison {#pricing}

Side-by-side cards:

**Left card (basic)**: plain border, regular pricing, feature list, platform icons (one greyed out).

**Right card (recommended)**: accent border (2px), box-shadow, "Recommended" badge top-right (border-radius: 0 0 8px 8px), "SAVE" pill top-left, feature list building on left card ("Everything in X, plus:"), both platform icons active.

---

## 12. Payment / SGQR Section {#payment}

```css
.payment-card { background: var(--card); border: 1.5px solid var(--border); border-radius: var(--radius-lg); overflow: hidden; }
.payment-header { background: linear-gradient(135deg, #1A1A1A, #2D2D2D); padding: 28px 32px; color: #fff; text-align: center; }
.payment-body { display: grid; grid-template-columns: 1fr 1fr; }
.payment-qr { padding: 32px; border-right: 1px solid var(--border); text-align: center; }
.payment-details { padding: 32px; display: flex; flex-direction: column; gap: 20px; }
```

**SGQR image**: `https://www.zetamedialabs.com/images/sgqr-zeta-media.png`

**UEN**: 201200615E (NEVER get this wrong)

**Payment methods** as pills: PayNow, DBS PayLah!, OCBC Pay Anyone, UOB Mighty, GrabPay, Bank of China, Citi, Standard Chartered.

**Payment reference**: Always include a note asking client to include a shortcode (e.g. "GAD") in the payment reference, and that a receipt will be sent via WhatsApp.

---

## 13. Footer {#footer}

3-column metadata grid (Prepared by, Vetted by, Document info) + Zelix logo (`colorlogo-nobg.png`, height 40px) + links + confidentiality notice.

---

## General Notes

- **No em-dashes** anywhere in copy. Use commas, colons, or periods instead.
- **No "AI" language**. Use "WhatsApp automation", "automated assistant", "respond.io" etc.
- All sections use `animation: fadeUp 0.6s ease-out both` with staggered delays.
- `@media (max-width: 600px)` collapses all grids to single column.
- Videos use `autoplay muted loop playsinline`.
