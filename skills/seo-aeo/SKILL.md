---
name: seo-aeo
description: Zelix-only skill used by the /noxadevteam:zelix workflow for Zelix client builds; do not auto-apply to general noxadevteam /noxa-build or non-Zelix projects. Implements advanced SEO and Answer Engine Optimization (AEO) for all website and landing page builds. Use this skill when building any client website, landing page, or HTML page. Applies structured data (JSON-LD schemas beyond basic LocalBusiness), AEO content patterns for AI search engines (Google AI Overviews, Perplexity, ChatGPT search), local SEO, OG/social meta tags, and FAQ/HowTo/Service schema. Use this skill in combination with zeta-web-standards, frontend-design, design-system-selector, and all other landing page skills. Triggers on any mention of 'SEO', 'AEO', 'schema', 'structured data', 'rich snippets', 'Google ranking', 'search optimization', 'answer engine', 'AI search', 'local SEO', 'OG tags', 'social sharing', 'meta tags', or when building any client website or landing page, even if SEO is not explicitly mentioned. This skill overrides and extends the basic SEO section in zeta-web-standards with comprehensive, production-grade search optimization.
---

# SEO and Answer Engine Optimization

This skill implements production-grade SEO and AEO (Answer Engine Optimization) for every client website and landing page build. It extends the basic SEO guidance in zeta-web-standards with comprehensive structured data, AI search optimization, local SEO, and social meta.

Read this entire file before writing any frontend code. Apply after the design pattern is selected and alongside zeta-web-standards.

> **Updated October 2026.** Where this file disagrees with the `search-visibility` skill, that
> skill wins: it was checked against current Google, Bing and AI-vendor docs. In short: FAQ and
> HowTo rich results are gone, `llms.txt` has no effect, and only search bots decide AI-search
> visibility.


## Relationship to zeta-web-standards

zeta-web-standards Section 7 covers basic SEO: title tag, meta description, canonical URL, heading hierarchy, alt text, semantic HTML, and basic LocalBusiness schema. **This skill replaces and extends Section 7 entirely.** Everything in zeta Section 7 still applies, but this skill adds layers on top. If there is a conflict, this skill wins for SEO-related decisions.

## Where This Sits in the Build Pipeline

```
Design System Selector → Pattern Reference → HTML Scaffold
  → zeta-web-standards (layout, typography, spacing)
  → THIS SKILL (SEO + AEO)                          ← you are here
  → frontend-design (creative layer)
  → animated-components (motion)
  → preloader
  → sticky-footer-bar
  → self-review pass
```

Apply SEO/AEO rules while building, not as an afterthought. Schema, meta, and content structure should be baked into the HTML from the start.

## 1. Head Section (Enhanced)

Every page must include these in `<head>`. This extends zeta-web-standards Section 7.

### Title Tag
```html
<title>[Primary Keyword] [Modifier] | [Business Name]</title>
```
- Under 60 characters (Google truncates at ~60)
- Primary keyword first, business name last
- Use a pipe `|` or dash `-` as separator
- Every page must have a UNIQUE title

**Good:** `Teeth Whitening in Orchard Road | Smile Dental SG`
**Bad:** `Welcome to Smile Dental` (no keyword, no location)

### Meta Description
```html
<meta name="description" content="[Compelling description with primary keyword and CTA, under 155 characters]">
```
- 120-155 characters (Google truncates around 155)
- Include primary keyword naturally in the first 80 characters
- End with a soft CTA or value proposition
- Must be unique per page

**Good:** `Professional teeth whitening from $299 at Orchard Road. Same-day results with zero sensitivity. Book your free consultation today.`
**Bad:** `We are a dental clinic offering various services.` (vague, no keyword, no CTA)

### Canonical URL
```html
<link rel="canonical" href="https://www.example.com/page-slug">
```
- Always include, even on single-page sites (self-referencing canonical)
- Use the full absolute URL with https
- Pick www or non-www and be consistent

### Viewport (already in zeta-web-standards, but confirming)
```html
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
```
Note: `viewport-fit=cover` is already required by the sticky-footer-bar skill.

### Language
```html
<html lang="en">
```
Use the correct language code for the client's market. For Singapore bilingual sites, use `lang="en"` for English-primary pages.

### Robots
For client-facing websites and landing pages intended for public discovery, do NOT include `noindex`:
```html
<!-- Do NOT add this to public client sites -->
<!-- <meta name="robots" content="noindex, nofollow"> -->
```
Only add `noindex, nofollow` to internal documents, staging sites, or non-public pages.

### Favicon
```html
<link rel="icon" type="image/x-icon" href="images/favicon.ico">
<link rel="apple-touch-icon" href="images/apple-touch-icon.png">
```
- Flag to client if no favicon is provided
- Apple touch icon: 180x180px

## 2. Open Graph and Social Meta

Every page needs OG tags for social sharing (WhatsApp, Facebook, LinkedIn, Telegram) and Twitter/X cards.

### Required OG Tags
```html
<!-- Open Graph -->
<meta property="og:type" content="website">
<meta property="og:title" content="[Same as or similar to title tag, under 60 chars]">
<meta property="og:description" content="[Compelling share description, under 155 chars]">
<meta property="og:image" content="https://www.example.com/images/og-share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="https://www.example.com/">
<meta property="og:site_name" content="[Business Name]">
<meta property="og:locale" content="en_SG">

<!-- Twitter/X Card -->
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="[Same as og:title]">
<meta name="twitter:description" content="[Same as og:description]">
<meta name="twitter:image" content="https://www.example.com/images/og-share.jpg">
```

### OG Image Specs
- Dimensions: 1200x630px (landscape, 1.91:1 ratio) for the primary share image
- Format: JPG or PNG, under 1MB
- Include the business logo and a short headline or tagline on the image
- No small text (it gets compressed on mobile previews)
- If the client has no OG image, flag it in the image plan and provide an AI prompt for generating one
- Reference the image with a full absolute URL (relative paths break on social platforms)

### Locale Codes
Use the correct locale for the client's primary market:
- Singapore: `en_SG`
- Malaysia: `en_MY`
- Australia: `en_AU`
- UK: `en_GB`
- US: `en_US`

For detailed OG and social meta patterns per platform, read `references/og-social-meta.md`.

## 3. Structured Data (JSON-LD)

Structured data tells search engines exactly what the page is about. It powers rich snippets, knowledge panels, and AI search answers. Use JSON-LD format exclusively (not Microdata or RDFa).

### Schema Selection by Vertical

Choose schemas based on the client's vertical. Most pages need 2-4 schema types layered together.

| Vertical | Primary Schema | Supporting Schemas |
|---|---|---|
| Dental / Medical | `Dentist` or `MedicalBusiness` | `FAQPage`, `Service`, `Review`, `BreadcrumbList` |
| Beauty / Aesthetics | `BeautySalon` or `HealthAndBeautyBusiness` | `FAQPage`, `Service`, `Review`, `BreadcrumbList` |
| Automotive / Detailing | `AutoRepair` or `LocalBusiness` | `FAQPage`, `Service`, `Review`, `BreadcrumbList` |
| Home Services / Renovation | `HomeAndConstructionBusiness` | `FAQPage`, `Service`, `Review`, `BreadcrumbList` |
| F&B / Restaurant | `Restaurant` | `FAQPage`, `Menu`, `Review`, `BreadcrumbList` |
| Fitness / Gym | `SportsActivityLocation` or `HealthClub` | `FAQPage`, `Service`, `Review`, `BreadcrumbList` |
| Real Estate | `RealEstateAgent` | `FAQPage`, `Service`, `Review`, `BreadcrumbList` |
| Education / Tuition | `EducationalOrganization` | `FAQPage`, `Course`, `Review`, `BreadcrumbList` |
| Professional Services | `ProfessionalService` | `FAQPage`, `Service`, `Review`, `BreadcrumbList` |
| E-commerce / Retail | `Store` | `Product`, `FAQPage`, `Review`, `BreadcrumbList`, `Offer` |
| Pet Care / Vet | `VeterinaryCare` or `LocalBusiness` | `FAQPage`, `Service`, `Review`, `BreadcrumbList` |
| Private Aviation | `LocalBusiness` | `FAQPage`, `Service`, `Review`, `BreadcrumbList` |
| Events / Entertainment | `EntertainmentBusiness` | `FAQPage`, `Event`, `Review`, `BreadcrumbList` |

### Mandatory Schemas (Every Build)

**1. Primary Business Schema** — always include. Use the most specific `@type` from the table above.

**2. FAQPage Schema** — optional. Google ended FAQ rich results on 7 May 2026, and the markup showed no AI-citation lift in studies. A visible FAQ section still helps answers (AEO): keep every question and answer in the page text.

**3. BreadcrumbList Schema** — include on all pages. Even single-page sites benefit from a breadcrumb showing Home > Page Name.

**4. Service Schema** — include when the page describes specific services with pricing or descriptions.

### Implementation Rules

- Place ALL JSON-LD in a single `<script type="application/ld+json">` block using `@graph` to combine multiple schemas
- Position the script block at the end of `<head>` or just before `</body>`
- Never duplicate schemas on the same page
- Use absolute URLs for all `url` and `image` fields
- Validate with Google's Rich Results Test before delivery (flag to client)

For copy-ready JSON-LD templates for every schema type, read `references/schema-templates.md`.

## 4. Answer Engine Optimization (AEO)

AEO is about structuring content so AI search engines (Google AI Overviews, Perplexity, ChatGPT search, Bing Copilot) can extract, summarise, and cite your client's page as a source.

### Why This Matters

AI search engines pull answers from pages that:
1. Answer specific questions concisely near the top of a section
2. Use clear heading hierarchy that maps to search intent
3. Have structured data that confirms what the page is about
4. Provide authoritative, specific content (numbers, names, credentials)

Pages that only have marketing copy with no concrete answers get skipped by AI engines.

### AEO Content Rules

**Rule 1: Lead every section with an answer-ready paragraph.**

The first paragraph under every `<h2>` should directly answer the implied question of that heading in 2-3 sentences. This is the paragraph AI engines will extract.

```html
<!-- GOOD: Answer-ready -->
<h2>How Much Does Teeth Whitening Cost in Singapore?</h2>
<p>Professional teeth whitening in Singapore typically costs between $299 and $899 per session, depending on the method used. In-clinic laser whitening starts from $499, while custom take-home trays start from $299. Most patients see results in a single 60-minute session.</p>

<!-- BAD: Marketing fluff first -->
<h2>Our Whitening Services</h2>
<p>At Smile Dental, we believe everyone deserves a brighter smile. Our team of experienced professionals uses the latest technology to deliver outstanding results.</p>
```

**Rule 2: Use question-format headings for FAQ and service sections.**

AI search engines match user queries to headings. Headings phrased as questions have significantly higher match rates.

```html
<!-- GOOD: Question format -->
<h2>How Long Does Car Paint Protection Film Last?</h2>
<h2>What Is the Difference Between PPF and Ceramic Coating?</h2>

<!-- BAD: Feature format -->
<h2>Our PPF Services</h2>
<h2>Why Choose Us</h2>
```

**Rule 3: Include specific numbers, credentials, and evidence.**

AI engines prefer authoritative content. Generic claims get deprioritised.

```html
<!-- GOOD: Specific and authoritative -->
<p>Our clinic has performed over 2,400 Invisalign treatments since 2018. Dr. Sarah Chen holds advanced certification from the American Academy of Cosmetic Dentistry and has 14 years of clinical experience.</p>

<!-- BAD: Vague and unverifiable -->
<p>Our experienced team has years of expertise in dental care.</p>
```

**Rule 4: Create concise definition blocks for key terms.**

For any industry-specific term or service, include a 1-2 sentence plain-language definition. These get pulled into AI answer boxes.

```html
<h3>What Is Ceramic Coating?</h3>
<p>Ceramic coating is a liquid polymer applied to a vehicle's exterior that chemically bonds with the paint, creating a permanent or semi-permanent protective layer. It provides hydrophobic properties, UV protection, and enhanced gloss that lasts 2-5 years with proper maintenance.</p>
```

**Rule 5: Structure FAQ content for extraction.**

FAQ sections are the highest-value AEO content. Structure them so each Q&A pair is independently extractable:

```html
<section id="faq">
  <h2>Frequently Asked Questions</h2>

  <div class="faq-item" itemscope itemprop="mainEntity" itemtype="https://schema.org/Question">
    <h3 itemprop="name">How long does a teeth whitening session take?</h3>
    <div itemscope itemprop="acceptedAnswer" itemtype="https://schema.org/Answer">
      <p itemprop="text">A professional teeth whitening session takes approximately 60 minutes from start to finish. This includes a 15-minute preparation phase where we protect your gums, followed by a 45-minute whitening treatment. Most patients see their teeth lighten by 3-8 shades in a single visit.</p>
    </div>
  </div>
</section>
```

Note: Use BOTH the Microdata attributes on the HTML (for legacy crawlers) AND the JSON-LD FAQPage schema (for modern crawlers). They can coexist.

**Rule 6: Add a "summary block" near the top of the page.**

Below the hero section, include a brief (3-4 sentence) summary of what the business does, where it is, and what makes it different. This acts as an AEO "answer block" for broad queries.

```html
<section class="summary-block">
  <p>[Business Name] is a [what they do] based in [location]. Specialising in [2-3 core services], we have served over [number] clients since [year]. [One key differentiator or credential].</p>
</section>
```

This block can be visually styled as an intro paragraph, a card, or integrated into the hero sub-headline. The important thing is that the information is present in the HTML.

For detailed AEO content patterns and templates per vertical, read `references/aeo-content-patterns.md`.

## 5. Local SEO

For businesses serving a specific geographic area (which is most Zeta clients), local SEO is critical.

### NAP Consistency

NAP = Name, Address, Phone. These must be IDENTICAL everywhere they appear: on the website, in schema, and on Google Business Profile.

```html
<!-- Footer NAP block -->
<footer>
  <div class="nap">
    <strong>[Exact Business Name as on Google Business Profile]</strong><br>
    [Exact Street Address]<br>
    [City, Postal Code]<br>
    <a href="tel:+65XXXXXXXX">[Phone in consistent format]</a>
  </div>
</footer>
```

Rules:
- Use the exact business name from Google Business Profile (not a shortened version)
- Phone number format must be consistent (pick one: +65 8123 4567 or 8123 4567, use it everywhere)
- Address format must match GBP exactly (including unit numbers, building names)
- Include NAP in the footer of every page AND in the JSON-LD schema

### Geo-Targeted Keywords

Include location-specific keywords naturally in:
- The `<title>` tag (e.g., "Teeth Whitening in Orchard Road, Singapore")
- The `<h1>` (e.g., "Professional Teeth Whitening in Central Singapore")
- The meta description
- At least one `<h2>` heading
- Image alt text where relevant (e.g., "dental clinic interior in Tanjong Pagar")
- The JSON-LD schema `areaServed` field

### Service Area Schema

For businesses that serve multiple areas, add `areaServed` to the primary business schema:

```json
"areaServed": [
  {
    "@type": "City",
    "name": "Singapore"
  },
  {
    "@type": "AdministrativeArea",
    "name": "Orchard"
  }
]
```

### Google Maps Embed

If the page includes a map, use the Google Maps Embed API (not a screenshot). The embed should show the business location with the correct pin:

```html
<iframe
  src="https://www.google.com/maps/embed?pb=[EMBED_CODE]"
  width="100%"
  height="300"
  style="border:0;"
  allowfullscreen=""
  loading="lazy"
  referrerpolicy="no-referrer-when-downgrade"
  title="[Business Name] location map">
</iframe>
```

Always include `loading="lazy"`, a descriptive `title`, and `referrerpolicy`.

## 6. Technical SEO

### Heading Hierarchy

- One `<h1>` per page only. It must contain the primary keyword naturally.
- Logical hierarchy: `h1 > h2 > h3`. Never skip levels (no `h1` then `h3`).
- Every `<h2>` should target a secondary keyword or address a common search query.
- Use `<h3>` for sub-points within a section, not for visual styling.

### Image SEO

- All images must have descriptive `alt` attributes that include relevant keywords naturally
- Alt text should describe what is in the image (for accessibility) AND include a keyword where natural
- File names: lowercase, hyphenated, descriptive (e.g., `teeth-whitening-results-before-after.jpg`)
- Use `loading="lazy"` on all images below the fold
- Include `width` and `height` attributes to prevent CLS (Cumulative Layout Shift)

```html
<img src="images/teeth-whitening-results-before-after.jpg"
     alt="Before and after teeth whitening results at Smile Dental Singapore"
     width="600" height="400"
     loading="lazy">
```

### Semantic HTML

Use semantic elements correctly (this reinforces zeta-web-standards):
- `<header>` — site header with nav
- `<nav>` — navigation (with `aria-label` if multiple navs)
- `<main>` — primary page content (one per page)
- `<section>` — thematic groupings with headings
- `<article>` — self-contained content (blog posts, reviews)
- `<aside>` — supplementary content
- `<footer>` — site footer with NAP and links

### Internal Linking

For multi-page sites:
- Every page should link to at least 2 other pages on the site
- Use descriptive anchor text (not "click here")
- The homepage should link to all key service pages
- Service pages should cross-link to related services

### Sitemap

For multi-page sites, include a reference to a sitemap:
```html
<!-- In <head> -->
<link rel="sitemap" type="application/xml" href="/sitemap.xml">
```

Flag to client that a sitemap.xml should be created and submitted to Google Search Console.

## 7. Integration with Other Skills

### zeta-web-standards
- This skill **extends** zeta-web-standards Section 7 (SEO). All other zeta rules still apply.
- Title tag, meta description, heading hierarchy, alt text rules from zeta still apply but are expanded here.
- The pre-delivery checklist in zeta should be augmented with the SEO checklist below.

### design-system-selector
- Schema type and AEO content patterns should align with the selected vertical from the design system.
- Use the vertical from the design system to auto-select schema types from Section 3's table.

### frontend-design
- AEO summary blocks and answer-ready paragraphs are content requirements. The frontend-design skill handles how they look.
- FAQ sections should be designed as interactive accordions that are also crawlable (content in the HTML, not loaded via JS).

### animated-components
- FAQ accordions can use animated open/close transitions, but the content must be present in the DOM at load time (not injected via JS on click). Search engines need to see the content in the initial HTML.
- Number counters are great for AEO (specific numbers = authoritative content), but the actual numbers should also be in a `<noscript>` fallback or in the HTML as data attributes.

### preloader
- No SEO impact. Preloader does not affect crawling since content is in the DOM.

### sticky-footer-bar
- The phone number in the sticky bar should match the NAP phone number exactly.
- If the sticky bar links to WhatsApp, include the WhatsApp number in the LocalBusiness schema as `sameAs` or `contactPoint`.

## 8. SEO Pre-Delivery Checklist

Run this checklist after the zeta-web-standards self-review pass. Every item must pass.

**Head section:**
- [ ] `<title>` is unique, under 60 chars, primary keyword first, business name last
- [ ] `<meta name="description">` is unique, 120-155 chars, includes keyword and CTA
- [ ] `<link rel="canonical">` is present with full absolute URL
- [ ] OG tags present: `og:type`, `og:title`, `og:description`, `og:image`, `og:url`, `og:site_name`, `og:locale`
- [ ] OG image is 1200x630px and referenced with absolute URL
- [ ] Twitter card tags present: `twitter:card`, `twitter:title`, `twitter:description`, `twitter:image`
- [ ] `<html lang="[code]">` is set correctly
- [ ] Favicon and apple-touch-icon referenced
- [ ] No `noindex` tag on public client pages

**Structured data:**
- [ ] Primary business schema present (most specific `@type` for the vertical)
- [ ] FAQ answers are visible page text (FAQPage schema optional: no rich result since May 2026)
- [ ] BreadcrumbList schema present
- [ ] Service schema present (if page describes services)
- [ ] All schemas combined in a single `@graph` JSON-LD block
- [ ] All URLs in schema are absolute
- [ ] NAP in schema matches footer and Google Business Profile exactly
- [ ] `areaServed` included for local businesses
- [ ] Flag to client: validate with Google Rich Results Test

**AEO content:**
- [ ] Every `<h2>` section has an answer-ready first paragraph (2-3 sentences, concrete)
- [ ] FAQ headings are phrased as questions
- [ ] FAQ answers are 3-5 sentences with specific information
- [ ] Summary block present near top of page (what, where, differentiator)
- [ ] Content includes specific numbers, credentials, and evidence (not vague claims)
- [ ] Key industry terms have plain-language definitions

**Local SEO:**
- [ ] NAP (Name, Address, Phone) in footer matches GBP exactly
- [ ] Location keyword in `<title>`, `<h1>`, and meta description
- [ ] At least one `<h2>` includes a location reference
- [ ] Phone number format is consistent across page and schema
- [ ] Google Maps embed (if present) has `loading="lazy"` and descriptive `title`

**Technical:**
- [ ] One `<h1>` only, contains primary keyword
- [ ] Heading hierarchy is logical (h1 > h2 > h3, no skips)
- [ ] All images have descriptive `alt` text with natural keyword inclusion
- [ ] Images below the fold have `loading="lazy"`
- [ ] Images have `width` and `height` attributes
- [ ] Image filenames are lowercase, hyphenated, descriptive
- [ ] Semantic HTML used throughout (`header`, `nav`, `main`, `section`, `footer`)
- [ ] FAQ content is in the DOM at load time (not JS-injected on click)

If any item fails, fix it before delivery.
