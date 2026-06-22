---
name: analytics-tracking
description: Zelix-only skill used by the /noxadevteam:zelix workflow for Zelix client builds; do not auto-apply to general noxadevteam /noxa-build or non-Zelix projects. Implements Google Tag Manager, GA4, Meta Pixel, and conversion tracking setup for all website and landing page builds. Use this skill when building any client website or landing page. Covers GTM container installation, GA4 base config, Meta Pixel, event tracking (form submissions, CTA clicks, WhatsApp clicks, scroll depth, phone calls), and conversion goals. Use with zeta-web-standards, seo-aeo, web-performance, and all other landing page skills. Triggers on 'analytics', 'tracking', 'GTM', 'Google Tag Manager', 'GA4', 'Google Analytics', 'Meta Pixel', 'Facebook Pixel', 'conversion tracking', 'event tracking', 'pixel', or when building any client website or landing page even if tracking is not explicitly mentioned.
---

# Analytics and Tracking

This skill implements analytics and conversion tracking for every client website and landing page build. Without tracking, the client cannot measure performance, optimise campaigns, or attribute leads to the website.

Read this entire file before writing any frontend code. Apply alongside web-performance (tracking scripts must follow performance rules).

## Where This Sits in the Build Pipeline

```
Design System Selector → Pattern Reference → HTML Scaffold
  → zeta-web-standards (layout, typography, spacing)
  → seo-aeo (structured data, meta, AEO content)
  → web-performance (images, fonts, scripts)
  → THIS SKILL (analytics + tracking)                ← you are here
  → frontend-design (creative layer)
  → animated-components (motion)
  → preloader
  → sticky-footer-bar
  → self-review pass
```

Analytics scripts are added during the build but must follow the performance rules from the web-performance skill (async/defer, no render-blocking).

## 1. Tracking Stack

Every Zeta client landing page should be prepared for this standard tracking stack:

| Tool | Purpose | Priority |
|---|---|---|
| Google Tag Manager (GTM) | Container for all tags (GA4, Pixel, custom events) | Required |
| Google Analytics 4 (GA4) | Traffic, behaviour, conversions | Required |
| Meta Pixel (Facebook) | Ad attribution, retargeting audiences | If running Meta ads |
| Google Ads Tag | Ad attribution, conversion tracking | If running Google Ads |
| TikTok Pixel | Ad attribution | If running TikTok ads |

**GTM is the foundation.** All other tags should be deployed through GTM, not hardcoded into the HTML. The only script hardcoded into the page is the GTM container snippet itself.

### Why GTM First

- Client or agency can add/remove tags without touching the website code
- Supports triggers, variables, and event tracking without code changes
- Version control and preview mode for safe testing
- Single script in the HTML, everything else managed through GTM dashboard

## 2. GTM Container Installation

### Head Snippet (Required)

Place this as HIGH as possible in `<head>`, after `<meta charset>` and viewport but before any other scripts:

```html
<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
})(window,document,'script','dataLayer','GTM-XXXXXXX');</script>
<!-- End Google Tag Manager -->
```

### Body Snippet (Required)

Place immediately after the opening `<body>` tag:

```html
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-XXXXXXX"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
```

### Placeholder Approach

Since the client's GTM ID is typically not available during the build, use a clear placeholder:

```html
<!-- Replace GTM-XXXXXXX with client's GTM container ID -->
```

Include this comment directly above both snippets. Flag in the deliverable notes that the GTM ID needs to be inserted before going live.

### Performance Note

The GTM script uses `j.async=true` by default, so it does not block rendering. This is compliant with the web-performance skill. The `dns-prefetch` hint for `googletagmanager.com` should already be in `<head>` per the web-performance skill.

## 3. DataLayer Setup

The dataLayer is a JavaScript array that GTM reads to track events. Initialise it before the GTM snippet:

```html
<script>
  window.dataLayer = window.dataLayer || [];
</script>
<!-- Google Tag Manager snippet follows -->
```

### Pushing Events to the DataLayer

All custom events use `dataLayer.push()`:

```javascript
// Generic event push
dataLayer.push({
  'event': 'event_name',
  'event_category': 'category',
  'event_label': 'label',
  'event_value': 'value'
});
```

The builder's job is to add `dataLayer.push()` calls to the appropriate user interactions in the HTML. The GTM configuration (mapping these events to GA4, Meta Pixel, etc.) is handled by the client or agency in the GTM dashboard.

## 4. Standard Events to Track

Every landing page should track these events. Add the `dataLayer.push()` calls directly in the HTML.

### 4a. WhatsApp CTA Click

The sticky bar and any WhatsApp links should fire an event:

```html
<a href="https://wa.me/65XXXXXXXX?text=..."
   class="sticky-bar"
   onclick="dataLayer.push({'event': 'whatsapp_click', 'event_category': 'contact', 'event_label': 'sticky_bar'});"
   target="_blank" rel="noopener">
```

For WhatsApp links in the body:

```html
<a href="https://wa.me/65XXXXXXXX?text=..."
   onclick="dataLayer.push({'event': 'whatsapp_click', 'event_category': 'contact', 'event_label': 'body_cta'});"
   target="_blank" rel="noopener">
```

### 4b. Phone Call Click

```html
<a href="tel:+65XXXXXXXX"
   onclick="dataLayer.push({'event': 'phone_click', 'event_category': 'contact', 'event_label': 'header'});">
   +65 XXXX XXXX
</a>
```

### 4c. Form Submission

If the page has a contact or enquiry form:

```javascript
// Fire on successful form submission
function handleFormSubmit(event) {
  event.preventDefault();

  // Validate and submit form...

  dataLayer.push({
    'event': 'form_submit',
    'event_category': 'lead',
    'event_label': 'contact_form',
    'form_name': 'main_enquiry'
  });
}
```

### 4d. CTA Button Clicks

Track all primary CTA buttons (booking links, consultation links, etc.):

```html
<a href="#contact"
   class="cta-button"
   onclick="dataLayer.push({'event': 'cta_click', 'event_category': 'engagement', 'event_label': 'hero_cta'});">
   Book Your Free Consultation
</a>
```

Use descriptive `event_label` values so the client can distinguish between CTAs:
- `hero_cta` — hero section CTA
- `services_cta` — services section CTA
- `footer_cta` — footer CTA
- `nav_cta` — navigation bar CTA

### 4e. Scroll Depth

Track how far users scroll. Use IntersectionObserver (per web-performance skill) instead of scroll events:

```javascript
// Track when user reaches key sections
function trackScrollDepth() {
  const milestones = [
    { id: 'services', label: '25_percent' },
    { id: 'testimonials', label: '50_percent' },
    { id: 'faq', label: '75_percent' },
    { id: 'footer', label: '100_percent' }
  ];

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        dataLayer.push({
          'event': 'scroll_depth',
          'event_category': 'engagement',
          'event_label': entry.target.dataset.scrollLabel
        });
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });

  milestones.forEach(m => {
    const el = document.getElementById(m.id);
    if (el) {
      el.dataset.scrollLabel = m.label;
      observer.observe(el);
    }
  });
}

document.addEventListener('DOMContentLoaded', trackScrollDepth);
```

### 4f. Email Link Click

```html
<a href="mailto:hello@example.com"
   onclick="dataLayer.push({'event': 'email_click', 'event_category': 'contact', 'event_label': 'footer'});">
   hello@example.com
</a>
```

## 5. Event Naming Convention

Consistent event names make GTM configuration much easier for the client or agency.

### Standard Event Names

| Event | `event` | `event_category` | `event_label` |
|---|---|---|---|
| WhatsApp click | `whatsapp_click` | `contact` | Location: `sticky_bar`, `hero`, `body_cta`, `footer` |
| Phone click | `phone_click` | `contact` | Location: `header`, `footer`, `sticky_bar` |
| Email click | `email_click` | `contact` | Location: `footer`, `body` |
| Form submission | `form_submit` | `lead` | Form name: `contact_form`, `quote_form`, `booking_form` |
| CTA button click | `cta_click` | `engagement` | Location: `hero_cta`, `services_cta`, `nav_cta`, `footer_cta` |
| Scroll depth | `scroll_depth` | `engagement` | Milestone: `25_percent`, `50_percent`, `75_percent`, `100_percent` |
| FAQ accordion open | `faq_open` | `engagement` | Question text (truncated to 50 chars) |
| External link click | `outbound_click` | `engagement` | Destination URL |

### Naming Rules

- All lowercase, snake_case
- `event` is the trigger name (what happened)
- `event_category` groups related events (contact, lead, engagement)
- `event_label` provides context (where on the page, which form, which section)
- No spaces, no special characters, no camelCase
- Keep labels under 50 characters

## 6. GA4 Direct Installation (Fallback)

If the client does not have GTM and wants GA4 only, install directly. This is the fallback approach, not the recommended one.

```html
<!-- Google Analytics 4 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-XXXXXXXXXX');
</script>
```

**Placement:** In `<head>`, after resource hints and before fonts. The `async` attribute ensures it does not block rendering.

**Placeholder:** Use `G-XXXXXXXXXX` and flag to client.

### Sending Custom Events with gtag

If using GA4 directly (no GTM), send events with `gtag()` instead of `dataLayer.push()`:

```javascript
// WhatsApp click
gtag('event', 'whatsapp_click', {
  'event_category': 'contact',
  'event_label': 'sticky_bar'
});
```

The event names and structure remain the same. Only the function call changes.

## 7. Meta Pixel Installation

If the client runs Meta (Facebook/Instagram) ads, include the Meta Pixel. **Always deploy through GTM when possible.** If GTM is not available, install directly:

```html
<!-- Meta Pixel Code -->
<script>
!function(f,b,e,v,n,t,s)
{if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};
if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];
s.parentNode.insertBefore(t,s)}(window, document,'script',
'https://connect.facebook.net/en_US/fbevents.js');
fbq('init', 'PIXEL_ID_HERE');
fbq('track', 'PageView');
</script>
<noscript><img height="1" width="1" style="display:none"
src="https://www.facebook.com/tr?id=PIXEL_ID_HERE&ev=PageView&noscript=1"/></noscript>
<!-- End Meta Pixel Code -->
```

### Meta Pixel Standard Events

For landing pages, these standard events are most relevant:

```javascript
// Lead (form submission)
fbq('track', 'Lead', {
  content_name: 'Contact Form',
  content_category: 'enquiry'
});

// Contact (WhatsApp/phone click)
fbq('track', 'Contact', {
  content_name: 'WhatsApp',
  content_category: 'sticky_bar'
});

// Schedule (booking/appointment)
fbq('track', 'Schedule', {
  content_name: 'Consultation Booking'
});

// ViewContent (key section viewed)
fbq('track', 'ViewContent', {
  content_name: 'Services Section'
});
```

**Dual tracking:** If both GTM and Meta Pixel events are needed, fire both in the same onclick handler:

```html
<a href="https://wa.me/65XXXXXXXX"
   onclick="dataLayer.push({'event':'whatsapp_click','event_category':'contact','event_label':'sticky_bar'}); typeof fbq !== 'undefined' && fbq('track','Contact',{content_name:'WhatsApp'});"
   target="_blank" rel="noopener">
```

For detailed Meta Pixel event reference and custom conversion setup, read `references/meta-pixel-events.md`.

## 8. Consent and Privacy

### Cookie Consent

For Singapore-based businesses targeting Singapore audiences, PDPA (Personal Data Protection Act) applies but does not require cookie consent banners the same way GDPR does. However, best practice is:

- Include a simple, non-intrusive cookie notice in the footer or as a small banner
- Link to a privacy policy page
- Do not block analytics from loading (PDPA does not require opt-in consent for analytics cookies)

For clients targeting EU audiences (GDPR), analytics must not fire until consent is granted. This is handled through GTM's Consent Mode, not hardcoded. Flag to client if EU targeting is needed.

### GTM Consent Mode (Flag to Client)

```javascript
// Default consent state (before user interaction)
gtag('consent', 'default', {
  'analytics_storage': 'denied',
  'ad_storage': 'denied'
});

// After user grants consent
gtag('consent', 'update', {
  'analytics_storage': 'granted',
  'ad_storage': 'granted'
});
```

This is configured in GTM, not in the page HTML. Flag to client that Consent Mode should be configured if they target EU/UK audiences.

## 9. Integration with Other Skills

### web-performance
- GTM snippet already uses `async`. Compliant.
- `dns-prefetch` for `googletagmanager.com` and `google-analytics.com` should be in `<head>` per the web-performance resource hints.
- Meta Pixel script uses `t.async=!0`. Compliant.
- Scroll depth tracking uses `IntersectionObserver`. Compliant (no scroll event listeners).
- All tracking scripts load after critical resources (fonts, hero image). No LCP impact.

### seo-aeo
- No SEO impact from analytics scripts (search engines ignore JavaScript tracking).
- Structured data and analytics are independent. No conflicts.

### sticky-footer-bar
- WhatsApp click event must be added to the sticky bar `<a>` tag via `onclick`.
- The `event_label` should be `sticky_bar` to distinguish from other WhatsApp links.

### preloader
- Analytics should load during the preloader phase (they are async and non-blocking).
- The `gtm.js` event fires on page load, which includes the preloader period. This is correct.
- Scroll depth tracking initialises on `DOMContentLoaded`, which fires after preloader. No conflict.

### animated-components
- FAQ accordion opens should fire `faq_open` events. Add the dataLayer push to the accordion toggle.

## 10. Deliverable Notes Template

Include this in the handoff notes for every build:

```
ANALYTICS SETUP
===============

GTM CONTAINER:
- Placeholder: GTM-XXXXXXX (replace before going live)
- Head snippet: line [X] of index.htm
- Body snippet: line [X] of index.htm

EVENTS CONFIGURED IN HTML:
- whatsapp_click (sticky bar, hero CTA, body CTAs)
- phone_click (header, footer)
- cta_click (hero, services, footer)
- scroll_depth (25%, 50%, 75%, 100%)
- form_submit (contact form) [if applicable]
- email_click (footer)

GTM TAGS TO CONFIGURE (client/agency):
- [ ] Create GTM container and insert ID
- [ ] Add GA4 Configuration tag (Measurement ID: G-XXXXXXXXXX)
- [ ] Create event triggers matching dataLayer event names above
- [ ] Add Meta Pixel tag (if running Meta ads, Pixel ID: XXXXXXXXXX)
- [ ] Add Google Ads Conversion tag (if running Google Ads)
- [ ] Configure Consent Mode (if targeting EU audiences)
- [ ] Test all events in GTM Preview mode
- [ ] Publish container

GA4 CONVERSIONS TO MARK:
- whatsapp_click → Mark as conversion in GA4
- phone_click → Mark as conversion in GA4
- form_submit → Mark as conversion in GA4
```

## 11. Analytics Pre-Delivery Checklist

**GTM installation:**
- [ ] GTM head snippet present in `<head>` (after charset/viewport, before fonts)
- [ ] GTM noscript snippet present immediately after `<body>`
- [ ] `window.dataLayer` initialised before GTM snippet
- [ ] GTM ID placeholder clearly commented
- [ ] `dns-prefetch` for `googletagmanager.com` in resource hints

**Event tracking:**
- [ ] WhatsApp clicks tracked with `whatsapp_click` event (all instances)
- [ ] Phone clicks tracked with `phone_click` event (all instances)
- [ ] CTA buttons tracked with `cta_click` event (all primary CTAs)
- [ ] Scroll depth tracking implemented with IntersectionObserver
- [ ] Form submission tracked with `form_submit` event (if form exists)
- [ ] Email clicks tracked with `email_click` event (if email links exist)
- [ ] All event names use snake_case, all lowercase
- [ ] Event labels are descriptive and distinguish location on page

**Performance compliance:**
- [ ] No synchronous tracking scripts
- [ ] All tracking scripts use `async` or are loaded through GTM
- [ ] Scroll tracking uses IntersectionObserver (not scroll events)
- [ ] No tracking code in the critical rendering path

**Documentation:**
- [ ] Deliverable notes include GTM placeholder location
- [ ] Deliverable notes list all configured events
- [ ] Deliverable notes include GTM setup checklist for client/agency

If any item fails, fix it before delivery.
