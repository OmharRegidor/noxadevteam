# Meta Pixel Events Reference

Complete reference for Meta Pixel standard events, custom events, and conversion setup for landing pages.

## Table of Contents

1. [Standard Events for Landing Pages](#1-standard-events)
2. [Event-to-Action Mapping by Vertical](#2-vertical-mapping)
3. [Custom Conversions](#3-custom-conversions)
4. [Dual Tracking Pattern (GTM + Pixel)](#4-dual-tracking)
5. [Testing and Debugging](#5-testing-and-debugging)

---

## 1. Standard Events

Meta Pixel has predefined standard events that Meta's ad platform recognises for optimization and reporting. Use standard events whenever possible instead of custom events.

### Events Relevant to Landing Pages

| Standard Event | When to Fire | Parameters |
|---|---|---|
| `PageView` | Every page load (automatic) | None needed |
| `Lead` | Form submission | `content_name`, `content_category` |
| `Contact` | WhatsApp click, phone click, email click | `content_name` |
| `Schedule` | Booking/appointment link click | `content_name` |
| `ViewContent` | Key section scrolled into view | `content_name`, `content_category` |
| `CompleteRegistration` | Account or newsletter signup | `content_name`, `status` |
| `FindLocation` | Map interaction, address click | None |
| `Search` | Site search (rare on landing pages) | `search_string` |

### Implementation Patterns

**Lead (highest value for most clients):**
```javascript
// On form submission
fbq('track', 'Lead', {
  content_name: 'Contact Enquiry Form',
  content_category: 'enquiry',
  value: 0.00,
  currency: 'SGD'
});
```

**Contact (WhatsApp, phone, email):**
```javascript
// WhatsApp click
fbq('track', 'Contact', {
  content_name: 'WhatsApp Chat',
  content_category: 'whatsapp'
});

// Phone click
fbq('track', 'Contact', {
  content_name: 'Phone Call',
  content_category: 'phone'
});

// Email click
fbq('track', 'Contact', {
  content_name: 'Email',
  content_category: 'email'
});
```

**Schedule (booking links):**
```javascript
fbq('track', 'Schedule', {
  content_name: 'Free Consultation Booking',
  content_category: 'booking'
});
```

**ViewContent (section visibility):**
```javascript
// Fire when services section is scrolled into view
fbq('track', 'ViewContent', {
  content_name: 'Services Section',
  content_category: 'services'
});
```

---

## 2. Vertical Mapping

### Dental / Medical
| User Action | DataLayer Event | Meta Pixel Event |
|---|---|---|
| Clicks WhatsApp | `whatsapp_click` | `Contact` |
| Clicks phone number | `phone_click` | `Contact` |
| Submits appointment form | `form_submit` | `Schedule` |
| Submits enquiry form | `form_submit` | `Lead` |
| Views services section | `scroll_depth` | `ViewContent` |

### Automotive / Detailing
| User Action | DataLayer Event | Meta Pixel Event |
|---|---|---|
| Clicks WhatsApp | `whatsapp_click` | `Contact` |
| Clicks phone number | `phone_click` | `Contact` |
| Submits quote request | `form_submit` | `Lead` |
| Views pricing section | `scroll_depth` | `ViewContent` |

### Beauty / Aesthetics
| User Action | DataLayer Event | Meta Pixel Event |
|---|---|---|
| Clicks WhatsApp | `whatsapp_click` | `Contact` |
| Clicks booking link | `cta_click` | `Schedule` |
| Submits consultation form | `form_submit` | `Lead` |
| Views treatments section | `scroll_depth` | `ViewContent` |

### F&B / Restaurant
| User Action | DataLayer Event | Meta Pixel Event |
|---|---|---|
| Clicks WhatsApp (reservation) | `whatsapp_click` | `Schedule` |
| Clicks phone number | `phone_click` | `Contact` |
| Views menu section | `scroll_depth` | `ViewContent` |
| Clicks map/directions | `outbound_click` | `FindLocation` |

### Home Services / Renovation
| User Action | DataLayer Event | Meta Pixel Event |
|---|---|---|
| Clicks WhatsApp | `whatsapp_click` | `Contact` |
| Submits quote form | `form_submit` | `Lead` |
| Clicks phone number | `phone_click` | `Contact` |
| Views portfolio section | `scroll_depth` | `ViewContent` |

---

## 3. Custom Conversions

For actions not covered by standard events, use custom events:

```javascript
// Custom event
fbq('trackCustom', 'BrochureDownload', {
  content_name: 'Service Brochure PDF'
});
```

Custom events are useful for:
- Brochure or PDF downloads
- Video plays
- Calculator or quiz completions
- Gallery interactions

Standard events should always be preferred over custom events because Meta's ad platform can optimise ad delivery based on standard events.

---

## 4. Dual Tracking Pattern

When both GTM (for GA4) and Meta Pixel events need to fire on the same action:

### Inline onclick (Simple)

```html
<a href="https://wa.me/65XXXXXXXX"
   onclick="dataLayer.push({'event':'whatsapp_click','event_category':'contact','event_label':'sticky_bar'}); typeof fbq !== 'undefined' && fbq('track','Contact',{content_name:'WhatsApp'});"
   target="_blank" rel="noopener">
```

The `typeof fbq !== 'undefined'` check prevents errors if the Pixel has not loaded (ad blocker, consent denied, etc.).

### Helper Function (Cleaner for Multiple Events)

For pages with many tracked elements, use a helper function:

```javascript
function trackEvent(gtmEvent, fbEvent, params) {
  // GTM / GA4
  if (window.dataLayer) {
    dataLayer.push(Object.assign({ event: gtmEvent }, params));
  }

  // Meta Pixel
  if (typeof fbq !== 'undefined' && fbEvent) {
    fbq('track', fbEvent, params);
  }
}
```

Usage:

```html
<a href="https://wa.me/65XXXXXXXX"
   onclick="trackEvent('whatsapp_click', 'Contact', {content_name:'WhatsApp', event_category:'contact', event_label:'sticky_bar'})"
   target="_blank" rel="noopener">
```

### Via GTM (Recommended)

The cleanest approach is to fire Meta Pixel events through GTM using a Custom HTML tag. This keeps the page code limited to `dataLayer.push()` only, and all pixel firing is managed in GTM.

This is the recommended approach, but requires the client/agency to configure GTM. The builder's job is to ensure the `dataLayer.push()` calls are in the HTML, and flag in the deliverable notes that Meta Pixel tags should be set up in GTM.

---

## 5. Testing and Debugging

### Meta Pixel Helper (Chrome Extension)

The Meta Pixel Helper Chrome extension shows:
- Whether the pixel is installed correctly
- Which events are firing
- Event parameters
- Any errors

Flag to client/agency that they should install this extension for testing.

### Facebook Events Manager

After the Pixel ID is inserted:
- Go to Events Manager in Facebook Business Suite
- Use the Test Events tool to verify events in real time
- Send test traffic and confirm events appear

### GTM Preview Mode

For events fired through GTM:
- Open GTM container → Preview mode
- Navigate to the landing page
- Verify each event fires at the correct interaction
- Check that event parameters are passed correctly

### Common Issues

**Pixel not firing:**
- Check if an ad blocker is active (common during testing)
- Verify the Pixel ID is correct
- Check browser console for JavaScript errors
- Ensure the script is not blocked by CSP headers

**Duplicate events:**
- If both hardcoded Pixel and GTM-based Pixel are active, events fire twice
- Use only ONE method: either hardcoded OR GTM, not both
- If migrating from hardcoded to GTM, remove the hardcoded Pixel script

**Events not appearing in Ads Manager:**
- Events can take up to 20 minutes to appear in Events Manager
- Use the Test Events tool for real-time verification
- Verify the Pixel is associated with the correct ad account
