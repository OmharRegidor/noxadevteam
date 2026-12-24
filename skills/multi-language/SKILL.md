---
name: multi-language
description: Zelix-only skill used by the /noxadevteam:zelix workflow for Zelix client builds; do not auto-apply to general noxadevteam /noxa-build or non-Zelix projects. Implements multi-language support for website and landing page builds. Use this skill when building any bilingual or multilingual client website, or when the client serves audiences in multiple languages. Covers language switcher UI, hreflang SEO tags, content structure (single-page toggle vs multi-page), RTL support, translation-ready HTML patterns, CJK typography, and multilingual schema. Common for Singapore builds (English + Chinese/Malay/Tamil). Triggers on 'multi-language', 'bilingual', 'multilingual', 'language switcher', 'Chinese version', 'Malay version', 'translate', 'hreflang', 'i18n', 'localization', '中文', 'bahasa', or when the client brief mentions serving audiences in more than one language.
---

# Multi-Language Website Builds

This skill implements multi-language support for client websites and landing pages. It covers the full scope: content architecture, language switcher UI, SEO (hreflang), typography for non-Latin scripts, and multilingual structured data.

Read this entire file before starting any multi-language build. Apply alongside all other landing page skills.

## Where This Sits in the Build Pipeline

```
Design System Selector → Pattern Reference → HTML Scaffold
  → THIS SKILL (language architecture decision)       ← EARLY DECISION
  → zeta-web-standards (layout, typography, spacing)
  → seo-aeo (hreflang, multilingual schema)
  → web-performance (font loading for CJK)
  → analytics-tracking (language-aware events)
  → frontend-design (creative layer)
  → animated-components (motion)
  → preloader
  → sticky-footer-bar
  → self-review pass
```

**Important:** The language architecture decision must happen BEFORE building. It affects HTML structure, file naming, CSS, font loading, and schema. Do not bolt it on after.

## 1. Architecture Decision

There are two approaches for multi-language landing pages. Choose one before writing any code.

### Option A: Single-Page Language Toggle (Recommended for Landing Pages)

One HTML file with all language content. A JavaScript toggle switches visible content.

**Best for:**
- Single-page landing pages (most Zeta builds)
- 2 languages
- Content that is structurally identical across languages (same sections, same order)
- Fast turnaround builds

**How it works:**
- All content exists in the HTML in both languages
- Elements are tagged with `data-lang="en"` or `data-lang="zh"` (etc.)
- JavaScript shows one language and hides the other
- A language switcher button toggles between them
- Default language loads first, no page reload needed

### Option B: Separate Pages Per Language

Separate HTML files for each language (e.g., `index.htm` for English, `zh/index.htm` for Chinese).

**Best for:**
- Multi-page websites
- 3+ languages
- Content that differs significantly between languages (different sections, different imagery)
- SEO-critical builds where each language version needs its own URL for indexing

**How it works:**
- Each language has its own HTML file(s) in a language-prefixed folder
- `hreflang` tags connect the language versions
- Language switcher links to the other version's URL
- Each page can be independently optimised for its language's search terms

### Decision Matrix

| Factor | Single-Page Toggle (A) | Separate Pages (B) |
|---|---|---|
| Number of languages | 2 | 2+ |
| Page count | Single landing page | Multi-page site |
| Content structure | Identical across languages | May differ |
| SEO importance | Lower (single URL) | Higher (separate URLs indexed) |
| Build complexity | Lower | Higher |
| Maintenance | Easier (one file) | Harder (sync changes across files) |
| Page weight | Heavier (carries both languages) | Lighter per page |
| User experience | Instant switch, no reload | Page reload on switch |

**Default for Zeta builds:** Option A (single-page toggle) unless the client specifically needs separate URLs or 3+ languages.

## 2. Single-Page Language Toggle (Option A)

### HTML Structure

Tag every piece of visible text content with `data-lang`:

```html
<section id="hero">
  <h1 data-lang="en">Professional Teeth Whitening in Singapore</h1>
  <h1 data-lang="zh">新加坡专业牙齿美白</h1>

  <p data-lang="en">Brighten your smile in just 60 minutes. From $299.</p>
  <p data-lang="zh">仅需60分钟，焕亮您的笑容。价格从$299起。</p>

  <a href="#contact" class="cta-button" data-lang="en">Book Your Free Consultation</a>
  <a href="#contact" class="cta-button" data-lang="zh">预约免费咨询</a>
</section>
```

**Rules:**
- Every visible text element gets a `data-lang` attribute
- Paired elements must be adjacent in the DOM (English then target language)
- Non-text elements (images, videos, maps, icons) do NOT need `data-lang` unless the image contains text
- The `alt` attribute on images DOES need language variants if it contains meaningful text
- Links (`href`) stay the same across languages (same WhatsApp number, same phone, same booking URL)
- Form `placeholder` text needs language variants

### Image Alt Text

```html
<img src="images/clinic-interior.jpg"
     data-alt-en="Modern dental clinic interior in Orchard Road"
     data-alt-zh="乌节路现代牙科诊所内部"
     alt="Modern dental clinic interior in Orchard Road"
     width="800" height="600" loading="lazy" decoding="async">
```

The JavaScript switcher updates `alt` attributes on toggle. The default `alt` should be in the default language.

### CSS for Language Toggle

```css
/* Hide non-active language content */
[data-lang] {
  display: none;
}

/* Show active language */
[data-lang="en"] {
  display: revert;
}

/* When Chinese is active */
html[lang="zh"] [data-lang="en"] {
  display: none;
}
html[lang="zh"] [data-lang="zh"] {
  display: revert;
}
```

**Why `display: revert`?** It restores the element's display to its default for that element type (`block` for `<div>`, `inline` for `<span>`, etc.). Using `display: block` would break inline elements.

**Alternative: class-based approach**
```css
.lang-zh [data-lang="en"] { display: none; }
.lang-zh [data-lang="zh"] { display: revert; }
.lang-en [data-lang="zh"] { display: none; }
.lang-en [data-lang="en"] { display: revert; }
```

Apply the class to `<html>` or `<body>`.

### JavaScript Switcher

```javascript
function switchLanguage(lang) {
  const html = document.documentElement;
  html.setAttribute('lang', lang);
  html.className = html.className.replace(/lang-\w+/, '') + ' lang-' + lang;

  // Update alt text on images
  document.querySelectorAll('img[data-alt-' + lang + ']').forEach(img => {
    img.alt = img.getAttribute('data-alt-' + lang);
  });

  // Update form placeholders
  document.querySelectorAll('[data-placeholder-' + lang + ']').forEach(el => {
    el.placeholder = el.getAttribute('data-placeholder-' + lang);
  });

  // Update page title
  const titles = {
    'en': document.querySelector('title').dataset.titleEn,
    'zh': document.querySelector('title').dataset.titleZh
  };
  if (titles[lang]) document.title = titles[lang];

  // Update meta description
  const metaDesc = document.querySelector('meta[name="description"]');
  const descs = {
    'en': metaDesc?.dataset.descEn,
    'zh': metaDesc?.dataset.descZh
  };
  if (descs[lang]) metaDesc.content = descs[lang];

  // Store preference
  try { localStorage.setItem('preferred_lang', lang); } catch(e) {}

  // Track language switch
  if (window.dataLayer) {
    dataLayer.push({
      'event': 'language_switch',
      'event_category': 'engagement',
      'event_label': lang
    });
  }
}

// Initialise: check stored preference, then browser language, then default
document.addEventListener('DOMContentLoaded', function() {
  let lang = 'en'; // default
  try {
    const stored = localStorage.getItem('preferred_lang');
    if (stored) lang = stored;
  } catch(e) {}
  switchLanguage(lang);
});
```

### Language Switcher UI

The switcher should be a small, unobtrusive button in the top-right of the navigation bar.

```html
<nav>
  <div class="nav-content">
    <a href="/" class="nav-logo">
      <img src="images/logo.svg" alt="[Business Name]" width="140" height="40">
    </a>

    <div class="nav-right">
      <button class="lang-switch" onclick="switchLanguage(this.dataset.target)"
              data-target="zh" aria-label="Switch to Chinese">
        <span data-lang="en">中文</span>
        <span data-lang="zh">EN</span>
      </button>

      <a href="#contact" class="nav-cta" data-lang="en">Book Now</a>
      <a href="#contact" class="nav-cta" data-lang="zh">立即预约</a>
    </div>
  </div>
</nav>
```

**Switcher design rules:**
- Show the OTHER language's name (when viewing English, show "中文"; when viewing Chinese, show "EN")
- Use the native script for the language name (中文, not "Chinese"; BM, not "Bahasa Melayu")
- Position: top-right of navigation, before the primary CTA
- Style: text button or pill shape, not a dropdown (for 2 languages). Use a dropdown for 3+ languages.
- Size: 14-16px, matching nav link styles
- Do NOT use flag icons (flags represent countries, not languages; Singapore has 4 official languages)

### Preloader Copy

The preloader headline should be in the default language. On language switch, the preloader has already been dismissed, so no dynamic update is needed.

If the client wants a bilingual preloader:
```html
<div class="preloader-headline" data-lang="en">Confidence starts here</div>
<div class="preloader-headline" data-lang="zh">自信从这里开始</div>
```

For a detailed language switcher UI component and styling patterns, read `references/language-switcher-ui.md`.

## 3. Separate Pages (Option B)

### File Structure

```
/
├── index.htm           (English - default)
├── zh/
│   └── index.htm       (Chinese)
├── ms/
│   └── index.htm       (Malay)
├── images/
│   └── ...
└── fonts/
    └── ...
```

### Language Code Reference

| Language | Folder | hreflang Code | html lang |
|---|---|---|---|
| English | `/` (root) | `en` | `en` |
| Simplified Chinese | `/zh/` | `zh-Hans` | `zh-Hans` |
| Traditional Chinese | `/zh-tw/` | `zh-Hant` | `zh-Hant` |
| Malay | `/ms/` | `ms` | `ms` |
| Tamil | `/ta/` | `ta` | `ta` |
| Japanese | `/ja/` | `ja` | `ja` |
| Korean | `/ko/` | `ko` | `ko` |
| Thai | `/th/` | `th` | `th` |

### hreflang Tags

Every page in every language must include hreflang tags pointing to ALL language versions, including itself:

```html
<!-- On the English page -->
<link rel="alternate" hreflang="en" href="https://www.example.com/">
<link rel="alternate" hreflang="zh-Hans" href="https://www.example.com/zh/">
<link rel="alternate" hreflang="x-default" href="https://www.example.com/">
```

```html
<!-- On the Chinese page -->
<link rel="alternate" hreflang="en" href="https://www.example.com/">
<link rel="alternate" hreflang="zh-Hans" href="https://www.example.com/zh/">
<link rel="alternate" hreflang="x-default" href="https://www.example.com/">
```

**Rules:**
- `x-default` points to the default/fallback language version (usually English)
- Every page must reference ALL versions including itself
- Use absolute URLs
- hreflang codes must match the content language exactly
- Place in `<head>` after canonical tag

### Language Switcher for Separate Pages

```html
<!-- On English page -->
<a href="/zh/" class="lang-switch" hreflang="zh-Hans" lang="zh-Hans">中文</a>

<!-- On Chinese page -->
<a href="/" class="lang-switch" hreflang="en" lang="en">EN</a>
```

Use `hreflang` and `lang` attributes on the link itself for SEO.

## 4. CJK Typography

Chinese, Japanese, and Korean text requires different typography rules than Latin text.

### Font Loading for CJK

CJK fonts are MUCH larger than Latin fonts (10-20MB for a full character set vs 20-100KB for Latin). Loading a full CJK web font is impractical for most landing pages.

**Recommended approach:**
```css
/* Use system CJK fonts — no download needed */
font-family: 'Inter', 'PingFang SC', 'Microsoft YaHei', 'Hiragino Sans GB', sans-serif;
```

| Language | System Font Stack |
|---|---|
| Simplified Chinese | `'PingFang SC', 'Microsoft YaHei', 'Hiragino Sans GB', 'Noto Sans SC', sans-serif` |
| Traditional Chinese | `'PingFang TC', 'Microsoft JhengHei', 'Noto Sans TC', sans-serif` |
| Japanese | `'Hiragino Kaku Gothic Pro', 'Meiryo', 'Noto Sans JP', sans-serif` |
| Korean | `'Apple SD Gothic Neo', 'Malgun Gothic', 'Noto Sans KR', sans-serif` |
| Malay / Tamil (Latin) | Same as English stack (Latin script) |

**Google Fonts CJK (if custom font needed):**
Google Fonts serves CJK fonts with automatic subsetting (only downloading characters used on the page). This makes CJK web fonts viable:

```html
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;700&display=swap" rel="stylesheet">
```

Only use this if the design requires a specific CJK font. System fonts are faster and look native.

### Typography Adjustments for CJK

CJK text needs different spacing and sizing than Latin:

```css
/* CJK-specific adjustments */
html[lang="zh"], html[lang="ja"], html[lang="ko"],
html.lang-zh, html.lang-ja, html.lang-ko {
  /* CJK characters are wider; reduce line length */
  --body-max-width: 640px; /* vs 720px for Latin */

  /* CJK needs more line height for readability */
  --body-line-height: 1.8; /* vs 1.6 for Latin */

  /* CJK characters at small sizes are harder to read */
  --body-min-size: 17px; /* vs 16px for Latin on mobile */
}
```

### Text Wrapping for CJK

CJK text does not use spaces between words. Browsers break lines between any two characters. This requires different wrapping rules:

```css
/* CJK line breaking */
html[lang="zh"] h1, html[lang="zh"] h2, html[lang="zh"] h3,
html.lang-zh h1, html.lang-zh h2, html.lang-zh h3 {
  text-wrap: balance; /* still applies */
  word-break: normal;
  overflow-wrap: anywhere; /* allows break at any CJK character */
  line-break: strict; /* prevents breaks before certain punctuation */
}
```

### Punctuation

CJK uses full-width punctuation (。，！？) not half-width (.,!?). Ensure the content provided by the client uses the correct punctuation for the language. Do not "fix" CJK punctuation to Latin equivalents.

## 5. Multilingual SEO

### Title and Meta Description

Each language needs its own title and meta description.

**Single-page toggle (Option A):**
```html
<title data-title-en="Teeth Whitening Singapore | Smile Dental"
       data-title-zh="新加坡牙齿美白 | Smile Dental">
  Teeth Whitening Singapore | Smile Dental
</title>

<meta name="description"
      data-desc-en="Professional teeth whitening from $299. Same-day results."
      data-desc-zh="专业牙齿美白，价格从$299起。当天即可见效。"
      content="Professional teeth whitening from $299. Same-day results.">
```

The JavaScript switcher updates these on toggle. The default values are for the default language.

**Separate pages (Option B):**
Each page has its own `<title>` and `<meta description>` in the correct language. No JavaScript needed.

### Multilingual Schema

For separate pages, each language version should have its own schema with content in that language:

```json
{
  "@type": "Dentist",
  "name": "Smile Dental SG",
  "description": "新加坡乌节路专业牙科诊所，专注于牙齿美白和隐适美矫正。",
  "inLanguage": "zh-Hans",
  ...
}
```

For single-page toggle, the schema should be in the default language. Add `"inLanguage": "en"` to the business schema.

### OG Tags for Multilingual

For separate pages, each language version has its own OG tags:

```html
<!-- Chinese page -->
<meta property="og:title" content="新加坡专业牙齿美白 | Smile Dental">
<meta property="og:description" content="专业牙齿美白，价格从$299起。">
<meta property="og:locale" content="zh_SG">
<meta property="og:locale:alternate" content="en_SG">
```

For single-page toggle, the OG tags reflect the default language. Social platforms will scrape the default state.

## 6. RTL (Right-to-Left) Support

For Arabic, Hebrew, or Urdu content, the entire layout must flip.

### Basic RTL Setup

```html
<html lang="ar" dir="rtl">
```

```css
/* RTL layout flip */
html[dir="rtl"] {
  direction: rtl;
  text-align: right;
}

/* Flip flex and grid layouts */
html[dir="rtl"] .nav-content,
html[dir="rtl"] .service-card,
html[dir="rtl"] .sticky-bar-inner {
  flex-direction: row-reverse;
}

/* Flip margins and paddings that are directional */
html[dir="rtl"] .icon-left {
  margin-left: 0;
  margin-right: 8px;
}

/* Use logical properties where possible */
.element {
  margin-inline-start: 16px; /* replaces margin-left in LTR, margin-right in RTL */
  padding-inline-end: 24px;
}
```

**CSS Logical Properties** are the modern approach. They automatically flip based on `dir`:
- `margin-inline-start` instead of `margin-left`
- `padding-inline-end` instead of `padding-right`
- `border-inline-start` instead of `border-left`
- `inset-inline-start` instead of `left`

RTL support is uncommon for Zeta's primary Singapore market but may be needed for Middle East clients. For a full RTL implementation guide, read `references/rtl-support.md`.

## 7. Integration with Other Skills

### zeta-web-standards
- Typography minimums still apply. CJK adjustments (Section 4) ADD to zeta minimums, they do not override them.
- `text-wrap: balance` still applies to CJK headings.
- The self-review pass should check both language versions at 375px width.
- No em-dashes in either language. CJK uses its own dash character (——) which is acceptable.

### seo-aeo
- hreflang tags (Section 3) extend the seo-aeo head section.
- Multilingual schema (Section 5) extends the seo-aeo structured data.
- FAQ content should exist in both languages with separate FAQPage schema per language page (Option B) or default language schema (Option A).
- AEO answer blocks should be translated naturally, not machine-translated. If only machine translation is available, flag to client.

### web-performance
- CJK system fonts (Section 4) avoid the massive download of CJK web fonts. This is a performance decision.
- If Google Fonts CJK is used, it MUST include `&display=swap` per web-performance rules.
- Single-page toggle carries both languages in one HTML file. This roughly doubles the text content but adds negligible weight (text is tiny compared to images/fonts). No performance concern.

### analytics-tracking
- Track language switches as an event: `language_switch` with `event_label` of the target language.
- GA4 can segment by language if the `lang` attribute on `<html>` is updated on switch.
- For separate pages, each language version inherits the same GTM container and events. No changes needed.

### design-system-selector
- Design patterns work identically across languages. No pattern changes needed.
- CJK text may render slightly wider or narrower than Latin text for the same content. Test hero headlines in both languages at 375px.

### preloader
- Preloader headline can be bilingual (show both languages stacked) or default language only.
- If bilingual preloader, ensure both lines fit within the 8-word / 2-line rule. CJK text is more compact; a Chinese headline equivalent to 8 English words is typically 8-12 characters.

### sticky-footer-bar
- WhatsApp pre-filled message should be in the currently active language.
- For single-page toggle, update the WhatsApp `href` on language switch:

```javascript
// In switchLanguage function
const waLinks = document.querySelectorAll('a[href*="wa.me"]');
const waMessages = {
  'en': 'Hi, I\'d like to enquire about your services.',
  'zh': '你好，我想咨询你们的服务。'
};
waLinks.forEach(link => {
  const base = link.href.split('?')[0];
  link.href = base + '?text=' + encodeURIComponent(waMessages[lang]);
});
```

## 8. Translation Quality Rules

- Never use raw machine translation (Google Translate) for client-facing content without human review
- If the builder is generating placeholder translated content, mark the element with `data-translation="needs-review"` and list it in the report
- For Singapore Chinese, use Simplified Chinese (简体中文) unless the client specifically requests Traditional
- For Singapore Malay, use standard Malay (Bahasa Melayu), not Indonesian (Bahasa Indonesia)
- Brand names, proper nouns, and pricing should generally stay in English even in the translated version
- Phone numbers, addresses, and URLs stay identical across languages

## 9. Multi-Language Pre-Delivery Checklist

**Architecture:**
- [ ] Language architecture decided (single-page toggle or separate pages)
- [ ] All visible text tagged with `data-lang` (Option A) or translated per page (Option B)
- [ ] `<html lang="">` attribute set correctly and updates on switch
- [ ] Language switcher present in navigation
- [ ] Language switcher shows the OTHER language's name in native script

**Content:**
- [ ] All sections have translated equivalents
- [ ] Form placeholders translated
- [ ] Image alt text has language variants
- [ ] CTA button text translated
- [ ] WhatsApp pre-filled message translated and updates on switch
- [ ] Preloader headline translated (if bilingual preloader)
- [ ] Placeholder translations clearly marked for client review

**Typography:**
- [ ] CJK font stack specified (system fonts or Google Fonts with `display=swap`)
- [ ] CJK line height adjusted (1.8 minimum)
- [ ] CJK body max-width adjusted (640px)
- [ ] Both language versions tested at 375px width
- [ ] No orphaned text in either language's headlines

**SEO:**
- [ ] hreflang tags present on all pages (Option B)
- [ ] Title tag has language variants (data attributes for Option A, separate per page for B)
- [ ] Meta description has language variants
- [ ] Schema includes `inLanguage` property
- [ ] OG tags reflect default or per-page language
- [ ] Canonical URLs correct for each language version

**Functionality:**
- [ ] Language toggle works without page reload (Option A)
- [ ] Language preference persists on return visit (localStorage)
- [ ] Language switch tracked as analytics event
- [ ] All interactive elements (FAQ accordion, forms) work in both languages
- [ ] Sticky bar content updates on language switch

If any item fails, fix it before delivery.
