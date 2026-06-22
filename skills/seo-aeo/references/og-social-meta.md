# OG and Social Meta Reference

Detailed specifications for Open Graph tags, Twitter/X cards, and social sharing optimisation across platforms.

## Table of Contents

1. [Platform-Specific Requirements](#1-platform-specific-requirements)
2. [OG Image Specifications](#2-og-image-specifications)
3. [Writing OG Titles and Descriptions](#3-writing-og-titles-and-descriptions)
4. [Full Head Template](#4-full-head-template)
5. [WhatsApp-Specific Optimisation](#5-whatsapp-specific-optimisation)
6. [Testing and Validation](#6-testing-and-validation)

---

## 1. Platform-Specific Requirements

Each social platform reads OG tags slightly differently. Here is what each platform prioritises:

### WhatsApp (Highest Priority for Zeta Clients)

WhatsApp is typically the primary sharing channel for Singapore-based service businesses. When someone shares the website link in WhatsApp, the preview shows:
- **Image**: `og:image` (displayed as a large card if 1200x630px)
- **Title**: `og:title` (bold, above description)
- **Description**: `og:description` (grey text below title)
- **URL**: displayed as the domain name

WhatsApp caches OG previews aggressively. After the first share, changes to OG tags may not appear for 7-14 days. To force a refresh during development, append a query parameter to the URL (e.g., `?v=2`).

### Facebook / Meta

Uses the full Open Graph protocol. Reads:
- `og:title`, `og:description`, `og:image`, `og:url`, `og:type`, `og:site_name`, `og:locale`
- Image must be at least 600x315px for link preview, 1200x630px for large card
- Use Facebook Sharing Debugger to preview and clear cache

### LinkedIn

Reads standard OG tags. Key differences:
- Truncates `og:title` at ~70 characters
- Truncates `og:description` at ~100 characters (shorter than other platforms)
- Image minimum: 1200x627px for a large card
- Use LinkedIn Post Inspector to preview

### Twitter/X

Uses its own card tags (`twitter:card`, `twitter:title`, `twitter:description`, `twitter:image`). Falls back to OG tags if Twitter tags are missing.
- `twitter:card`: use `summary_large_image` for the full-width image card
- Image minimum: 800x418px, recommended 1200x628px
- Use Twitter Card Validator to preview

### Telegram

Reads standard OG tags. Displays a large preview card with image, title, and description. Similar to WhatsApp in behaviour. Caches aggressively.

---

## 2. OG Image Specifications

### Primary Share Image

| Property | Value |
|---|---|
| Dimensions | 1200 x 630px |
| Aspect ratio | 1.91:1 |
| Format | JPG or PNG |
| Max file size | 1MB (ideally under 300KB) |
| Colour space | sRGB |

### Image Content Guidelines

**Include:**
- Business logo (prominently placed)
- A short headline or value proposition (4-8 words max)
- A relevant background image or brand colour

**Avoid:**
- Small text (anything under ~24pt will be unreadable at mobile preview sizes)
- Busy backgrounds that compete with text
- Text too close to edges (platforms may crop slightly)
- Putting critical content in the outer 10% of the image

### Safe Zone

Platforms may crop the image differently. Keep all critical content within the inner 80% of the image:

```
┌──────────────────────────────────────┐
│  10% margin (may be cropped)         │
│  ┌──────────────────────────────┐    │
│  │                              │    │
│  │   SAFE ZONE (80% inner)     │    │
│  │   Logo + headline here      │    │
│  │                              │    │
│  └──────────────────────────────┘    │
│                                      │
└──────────────────────────────────────┘
```

### When No OG Image Exists

If the client has not provided an OG image, add a note to the image plan:

```
OG SHARE IMAGE (1200x630px)
- Background: [Brand colour or hero image]
- Logo: Centred, white/primary version
- Headline: "[Business tagline or key offering]"
- Style: Clean, minimal. Ensure text is legible at small preview sizes.
```

Also provide an AI image generation prompt if the builder has access to image generation tools.

---

## 3. Writing OG Titles and Descriptions

### OG Title

The `og:title` can differ from the `<title>` tag. The `<title>` is optimised for Google search results. The `og:title` is optimised for social sharing.

**Rules:**
- Under 60 characters (WhatsApp and Facebook truncate around 60-65)
- Lead with the value proposition, not the business name
- Business name at end (if space allows) or omit
- No pipes or separators needed (unlike `<title>`)

**Good examples:**
- `Professional Teeth Whitening from $299 | Smile Dental`
- `Premium Car Detailing in Singapore`
- `Transform Your Home with Expert Renovation`

**Bad examples:**
- `Smile Dental - Welcome to Our Website` (no value)
- `Home` (empty)
- `Best Dental Clinic in Singapore with Years of Experience and Expertise` (too long)

### OG Description

**Rules:**
- 100-155 characters (LinkedIn truncates at ~100, others at ~155)
- Start with the strongest value proposition
- Include one specific detail (price, rating, location)
- End with a soft CTA or outcome

**Good examples:**
- `Teeth whitening from $299. Same-day results with zero sensitivity. 4.9/5 rated by 127 patients in Orchard Road.`
- `XPEL PPF and ceramic coating by certified installers. 10-year warranty. Over 1,200 vehicles protected since 2016.`

**Bad examples:**
- `Welcome to our company. We offer various services at competitive prices.` (vague)
- `Click here to learn more about our services and what we can do for you.` (no value)

---

## 4. Full Head Template

Copy-ready template combining all meta tags. Place in `<head>`:

```html
<!-- Primary Meta -->
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>[Primary Keyword] [Modifier] | [Business Name]</title>
<meta name="description" content="[120-155 char description with keyword and CTA]">
<link rel="canonical" href="https://www.[domain].com/">
<html lang="[LANG_CODE]">

<!-- Favicon -->
<link rel="icon" type="image/x-icon" href="images/favicon.ico">
<link rel="apple-touch-icon" href="images/apple-touch-icon.png">

<!-- Open Graph -->
<meta property="og:type" content="website">
<meta property="og:title" content="[Value proposition under 60 chars]">
<meta property="og:description" content="[Compelling description under 155 chars]">
<meta property="og:image" content="https://www.[domain].com/images/og-share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="https://www.[domain].com/">
<meta property="og:site_name" content="[Business Name]">
<meta property="og:locale" content="[LOCALE_CODE]">

<!-- Twitter/X Card -->
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="[Same as og:title]">
<meta name="twitter:description" content="[Same as og:description]">
<meta name="twitter:image" content="https://www.[domain].com/images/og-share.jpg">
```

---

## 5. WhatsApp-Specific Optimisation

Since many Zeta clients use WhatsApp as their primary CTA channel, optimising the share preview for WhatsApp is critical.

### Pre-filled WhatsApp Message

The sticky bar often links to WhatsApp with a pre-filled message. Optimise this:

```html
<a href="https://wa.me/65XXXXXXXX?text=Hi%2C%20I'd%20like%20to%20enquire%20about%20[SERVICE]."
   class="sticky-bar" target="_blank" rel="noopener">
```

**Message rules:**
- Keep the pre-filled message under 50 characters
- URL-encode the message (spaces = `%20`, commas = `%2C`)
- Start with "Hi" (friendly, not formal)
- Mention the specific service or intent
- Do NOT include the business name (they already know who they are messaging)

**Good pre-filled messages:**
- `Hi, I'd like to enquire about teeth whitening.`
- `Hi, I'm interested in PPF for my car.`
- `Hi, I'd like to book a consultation.`

**Bad pre-filled messages:**
- `Hello Smile Dental, I found your website and I would like to enquire about your dental services and pricing information.` (too long, too formal)
- Empty (no pre-fill means friction; many users don't know what to type)

### WhatsApp Business Link vs Personal

- Use `wa.me/[NUMBER]` format (international format, no + or spaces)
- For Singapore: `wa.me/6581234567`
- Do NOT use `api.whatsapp.com` (deprecated)
- If the client has WhatsApp Business, the same `wa.me` link works

---

## 6. Testing and Validation

Before delivery, flag these tools to the client (or test if access is available):

| Platform | Tool | URL |
|---|---|---|
| Facebook | Sharing Debugger | developers.facebook.com/tools/debug/ |
| Twitter/X | Card Validator | cards-dev.twitter.com/validator |
| LinkedIn | Post Inspector | linkedin.com/post-inspector/ |
| General | OpenGraph.io | opengraph.io |
| WhatsApp | Manual test | Share URL in a WhatsApp chat |

### Common Issues

**Image not showing:**
- URL must be absolute (not relative)
- Image must be publicly accessible (not behind auth or on localhost)
- Image must be under 1MB
- HTTPS required

**Old preview showing:**
- Platforms cache previews aggressively
- Use the platform's debug tool to force a cache refresh
- Append `?v=2` to the URL as a temporary workaround

**Preview looks different per platform:**
- This is expected. Each platform has different truncation rules and display layouts.
- Optimise for WhatsApp first (primary channel for most Zeta clients), then Facebook, then LinkedIn.
