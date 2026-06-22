---
name: zeta-web-standards
description: Zelix-only skill used by the /noxadevteam:zelix workflow for Zelix client builds; do not auto-apply to general noxadevteam /noxa-build or non-Zelix projects. Enforces Zeta/Zelix web build standards for all website, landing page, and frontend projects. Use this skill whenever building HTML pages, React components, landing pages, client websites, or any frontend output. Applies mandatory typography sizing, spacing, mobile text-wrapping rules, and fixed bottom bar (sticky CTA) standards. Use this skill in combination with the frontend-design skill. When implementing any fixed bottom bar, also read the sticky-footer-bar skill. This skill overrides default font sizing and spacing behaviour.
---
 
# Zeta Web Build Standards
 
These rules are NON-NEGOTIABLE and must be applied to every frontend output: HTML pages, React components, landing pages, and client websites. When this skill conflicts with defaults, this skill wins.
 
Read this file completely before writing any frontend code.
 
## 1. Typography Sizing
 
AI-generated websites consistently undersize text. Apply these MINIMUM sizes. Going larger is fine, going smaller is not.
 
### Desktop (min-width: 768px)
 
| Element | Minimum Size | Recommended Range |
|---|---|---|
| Hero headline (h1) | 48px / 3rem | 56px-72px |
| Section headline (h2) | 36px / 2.25rem | 36px-48px |
| Sub-headline (h3) | 24px / 1.5rem | 24px-32px |
| Body text | 18px / 1.125rem | 18px-20px |
| Eyebrow / label text | 14px / 0.875rem | 14px-16px |
| Button text | 16px / 1rem | 16px-18px |
| Caption / helper text | 14px / 0.875rem | 14px-16px |
| Nav links | 16px / 1rem | 16px-18px |
| Footer text | 14px / 0.875rem | 14px-16px |
 
### Mobile (max-width: 767px)
 
| Element | Minimum Size |
|---|---|
| Hero headline (h1) | 32px / 2rem |
| Section headline (h2) | 26px / 1.625rem |
| Sub-headline (h3) | 20px / 1.25rem |
| Body text | 16px / 1rem |
| Eyebrow / label text | 13px / 0.8125rem |
| Button text | 16px / 1rem |
| Caption / helper text | 13px / 0.8125rem |
 
**CRITICAL**: Never use font sizes below 13px for ANY visible text on mobile. If the design calls for 10px, 11px, or 12px anywhere, override it to 13px minimum.
 
### Font weight rules
- Eyebrow and label text: Use font-weight 600 or 700 (semibold/bold) plus letter-spacing: 0.05em-0.1em and text-transform: uppercase to create visual hierarchy through weight, not by shrinking size
- Never rely on making text tiny to create hierarchy. Use weight, colour, spacing, and case instead.
## 2. Paragraph and Content Spacing
 
### Line height
- Headlines (h1, h2): line-height 1.1-1.2
- Sub-headlines (h3, h4): line-height 1.2-1.3
- Body text: line-height 1.6-1.8 (NEVER below 1.5)
- Small/caption text: line-height 1.4-1.5
### Vertical spacing between elements
- Between sections: 80px-120px (desktop), 60px-80px (mobile)
- Between headline and body text: 16px-24px
- Between body paragraphs: 1em-1.5em (use margin-bottom, not double line breaks)
- Between list items: 0.5em-0.75em
- Between a section headline and its eyebrow: 8px-12px
- Between a CTA button and the text above it: 24px-32px
### Horizontal spacing (padding)
- Page container max-width: 1200px-1400px, centred
- Section horizontal padding: minimum 24px on mobile, 40px-80px on desktop
- Card internal padding: minimum 24px on all sides
- Never let body text span wider than 720px (use max-width on text containers for readability)
## 3. No Orphaned Text (Mobile Headlines)
 
This is the most commonly missed standard. Orphaned text means a single word sitting alone on the last line of a headline or sub-headline. It looks broken and unprofessional.
 
### Implementation rules
 
**For all h1, h2, h3 elements and any element with a headline/sub-headline role:**
 
1. Apply `text-wrap: balance` as the PRIMARY solution:
```css
h1, h2, h3, .headline, .sub-headline {
  text-wrap: balance;
}
```
 
2. As a fallback for older browsers, add:
```css
h1, h2, h3, .headline, .sub-headline {
  text-wrap: balance;
  word-break: normal;
  overflow-wrap: normal;
}
```
 
3. For critical headlines where balance alone is insufficient (e.g. very short last words), use `<br class="mobile-break">` with CSS:
```css
.mobile-break {
  display: none;
}
@media (max-width: 767px) {
  .mobile-break {
    display: inline;
  }
}
```
 
4. **NEVER** let a headline be a single long string without considering how it wraps on a 375px viewport. When writing headline text or receiving headline copy, mentally check: 'Will this leave one short word dangling on a new line on mobile?'
5. For dynamically generated headlines, `text-wrap: balance` is mandatory. For static/hardcoded headlines, manually verify the wrap by checking at 375px width.
### What counts as orphaned
- A single word alone on the last line of a headline
- A two-letter word (e.g. 'to', 'in', 'at') alone on the last line
- Any word under 4 characters alone on the last line
## 4. Hero Background Images and Mobile Scroll Stability
 
Hero sections typically use background images. This creates a persistent mobile bug where the page jitters or shifts during scroll, caused by background-attachment: fixed, viewport height recalculations when the browser chrome hides/shows, or improperly sized background images.
 
### Mandatory implementation for hero sections with background images
 
```css
.hero {
  background-attachment: scroll; /* NEVER use 'fixed' on mobile */
  background-size: cover;
  background-position: center;
  min-height: 100svh; /* Use svh, NOT vh. svh accounts for mobile browser chrome */
  overflow: hidden;
  -webkit-overflow-scrolling: touch;
  will-change: transform; /* Promotes to GPU layer, prevents repaint jitter */
}
```
 
### Rules
 
1. **Never use `background-attachment: fixed`** on any element that is visible on mobile. It causes scroll jitter on iOS Safari and many Android browsers. If a parallax effect is needed on desktop, wrap it in a media query:
```css
@media (min-width: 768px) {
  .hero {
    background-attachment: fixed;
  }
}
```
 
2. **Always use `svh` instead of `vh`** for hero height. `100vh` on mobile includes the area behind the browser URL bar, which causes layout shifts when the bar hides/shows on scroll. `100svh` is the small viewport height and remains stable. Fallback for older browsers:
```css
.hero {
  min-height: 100vh; /* fallback */
  min-height: 100svh;
}
```
 
3. **Add `overflow: hidden`** to the hero container to prevent any child elements from causing horizontal scroll or layout shift.
4. **Images inside hero sections** (not as background): use `object-fit: cover` and explicit `width: 100%` and `height: 100%` to prevent reflow as the image loads.
5. **Test at 375px width** and physically scroll up and down. If any shift or jitter is visible, the hero implementation is broken and must be fixed before delivery.
## 5. Animations and Transitions
 
Every website must include tasteful animations that match the brand's tone and industry. Static pages feel dead. But over-animated pages feel cheap. The goal is subtle motion that guides attention and adds polish.
 
### Mandatory animations (apply to all builds)
 
**Scroll-triggered fade-ins:** Content sections should animate in as the user scrolls. Use `IntersectionObserver` or CSS `@keyframes` with `animation-timeline: view()` where supported.
 
```css
.section-content {
  opacity: 0;
  transform: translateY(30px);
  transition: opacity 0.6s ease-out, transform 0.6s ease-out;
}
.section-content.visible {
  opacity: 1;
  transform: translateY(0);
}
```
 
**Staggered reveals:** When a section has multiple cards, features, or items, stagger their entrance by 100-150ms each. Do not animate them all simultaneously.
 
**Button hover states:** Every button must have a visible hover transition (colour shift, subtle scale, shadow change). Transition duration: 0.2s-0.3s.
 
**Image hover (where applicable):** Portfolio, gallery, and before/after images should have a subtle scale (1.02-1.05) on hover with overflow hidden on the container.
 
### Industry-appropriate animation guidelines
 
**Automotive:** Slightly bolder transitions. Slide-ins from left/right work well for before/after showcases. Subtle shine or gloss effects on hero images reinforce the polished aesthetic.
 
**Dental and medical:** Gentle, reassuring motion only. Soft fades, no aggressive slides or bounces. Nothing that feels flashy or salesy. The animations should feel calm and clinical.
 
**Beauty and aesthetics:** Elegant, fluid motion. Slow fades (0.8s-1s), gentle parallax on lifestyle images, soft scale transitions. The motion should feel luxurious and unhurried.
 
**Home services:** Functional, confident motion. Clean slide-ups, crisp fades. No unnecessary flourishes. The motion should feel efficient and reliable, like the service itself.
 
### Animation rules
 
- All animations must respect `prefers-reduced-motion`. Wrap motion in:
```css
@media (prefers-reduced-motion: no-preference) {
  /* animations here */
}
```
- Never animate layout properties (width, height, top, left) as these cause reflow. Only animate `opacity`, `transform`, and `filter`.
- Keep total animation duration under 1s for any single element. Anything longer feels sluggish.
- Hero section content should animate on page load with a slight delay (0.2s-0.5s) so the user sees it settle in, not pop.
## 6. Industry-Aware Copywriting Standards
 
AI-generated copy defaults to generic, feature-heavy writing that sounds like a brochure. Every piece of copy on the page must be written through the lens of the target customer's emotional state at the point of enquiry, not the business's list of services.
 
### Core copy principles (all industries)
 
**Lead with the tension, not the solution.** Every headline and hero section must name the problem or desire the customer feels BEFORE presenting the offer. The customer must feel seen before they feel sold to.
 
**Use the customer's language, not the business's jargon.** A dental patient says 'I hate my smile', not 'I require aesthetic dental rehabilitation'. A car owner says 'my car looks tired', not 'vehicle surface restoration'. Mirror how the customer actually talks in WhatsApp messages, Google searches, and conversations with friends.
 
**One idea per section.** Each page section earns attention for ONE concept. Do not cram multiple value propositions into a single section. If a section tries to say two things, split it.
 
**Every CTA must answer 'what happens next'.** Not 'Contact Us' or 'Learn More'. Instead: 'Book Your Free Assessment', 'Get My Quote in 2 Minutes', 'See My Smile Preview'. The CTA tells the customer exactly what they get when they tap.
 
**Social proof is specific, not vague.** Not '500+ happy customers'. Instead: '312 cars detailed this year' or 'Dr Hung has performed 1,200+ rhinoplasties'. Use real numbers, names, and outcomes wherever possible.
 
### Copywriting framework
 
Use the PAS-B structure for every page section:
 
1. **Problem**: Name the pain or desire the customer is experiencing right now
2. **Agitation**: Make the cost of inaction feel real (time wasted, money lost, confidence eroded, opportunity missed)
3. **Solution**: Present the offer as the bridge from pain to outcome
4. **Bridge to action**: Reduce friction with a specific, low-commitment next step
Do NOT use generic story arcs or brand manifestos unless the client explicitly requests brand storytelling. Most of these clients need conversion copy, not brand awareness copy.
 
### Industry-specific copy rules
 
**Before writing any copy, read `references/industry-copy.md`** for detailed buyer psychology, tone, headline strategies, proof formats, emoji guidance, and animation tone for each industry vertical.
 
Supported verticals with dedicated rules: Automotive, Dental/Medical, Beauty/Aesthetics, Home Services.
 
For any other industry: the reference file contains a 7-question fallback framework that must be completed before writing copy. If you cannot answer the key questions from context, ask the user.
 
### Copy length rules
 
- Hero headline: 6-12 words maximum
- Hero subtext: 1-2 sentences, maximum 25 words
- Section headlines: 4-10 words
- Section body copy: 2-4 sentences per section, maximum 60 words
- Feature/benefit bullets: 6-10 words each
- CTA buttons: 3-6 words
Shorter is always better. If a sentence can lose a word without losing meaning, cut it.
 
### Emoji usage
 
Emojis add visual depth, break up text monotony, and create scannable anchor points, especially on mobile. Use them when the brand and industry allow it.
 
**When to use emojis:**
- Automotive, beauty, home services: Yes. Emojis in headlines, feature lists, and CTAs add warmth and visual context. E.g. '🛡️ 5-Year Ceramic Coating Protection' or '✨ Walk Out Glowing'
- Dental/medical: Use sparingly and only in non-clinical contexts. Acceptable in friendly CTAs or social proof sections ('⭐ 4.9 Google Rating'). Never in procedure descriptions or medical claims.
- Any brand with a professional, corporate, or luxury-premium tone: Avoid unless the client explicitly requests them.
**Emoji rules:**
- Maximum 1 emoji per headline
- Emojis go at the start of a line or bullet, not mid-sentence
- Use emojis that add genuine context (🔧 for services, ⏱️ for speed, 📍 for location), not decorative ones that add nothing
- Never use more than 3 different emojis in a single section
- If in doubt about whether the brand suits emojis, do not use them
### FAQ section standards
 
FAQ sections are a trust-building and SEO opportunity, not an afterthought. Single-line answers make the business look like it has nothing to say. Treat each FAQ answer as a mini article.
 
**FAQ answer structure:**
- **Minimum length:** 3-5 sentences per answer. Single-line answers are not acceptable.
- **Structure longer answers** with clear paragraph breaks. If an answer covers multiple points, use short paragraphs (2-3 sentences each) with a line break between them.
- **Lead with the direct answer** in the first sentence, then expand with context, specifics, and reassurance.
- **Include specific details:** timelines, pricing ranges (if the client allows), process steps, materials used, what to expect. Specificity builds trust.
- **End with a soft CTA** where natural: 'Contact us for a personalised quote' or 'Book a free consultation to discuss your options.'
**Example of a bad FAQ answer:**
> Q: How long does ceramic coating last?
> A: It lasts 2-5 years depending on the product.
 
**Example of a good FAQ answer:**
> Q: How long does ceramic coating last?
> A: A professional-grade ceramic coating typically lasts between 3 to 5 years with proper maintenance. The exact lifespan depends on the product tier you choose, your driving conditions, and how regularly the car is washed.
>
> Our entry-level coating provides solid protection for around 2 years, while our flagship coating carries a 5-year warranty and includes annual inspections to ensure it's performing as expected.
>
> We'll walk you through the best option for your car and budget during your free assessment. Book a slot and we'll have a recommendation ready within 15 minutes.
 
**FAQ spacing rules:**
- Space between question and answer: 8px-12px
- Space between paragraphs within an answer: 12px-16px
- Space between FAQ items: 24px-32px
- FAQ answers must follow the same body text line-height rules (1.6-1.8) from Section 2
## 7. File Structure, Assets, and SEO
 
### File and folder standards
 
Every website build must follow this structure:
```
project-name/
├── index.htm              (main file, always .htm not .html)
├── favicon.ico            (required, never skip)
├── images/                (all images in this folder)
│   ├── hero.jpg
│   ├── og-share.jpg       (1200x1200px, 1:1 ratio)
│   └── ...
└── css/                   (if external stylesheets are used)
    └── styles.css
```
 
**Rules:**
- The main page file is always `index.htm`, not `index.html`.
- Images must NEVER be embedded as base64 in the HTML. Always use `<img src="images/filename.jpg">` or `background-image: url('images/filename.jpg')`. No exceptions, even for icons or small images.
- Every build must include a `favicon.ico`. If the client has not provided one, include a placeholder reference and flag it as a required asset.
- All image filenames must be lowercase, hyphenated, and descriptive for SEO: `ceramic-coating-before-after.jpg`, not `IMG_4521.jpg` or `image1.png`.
### OG and social sharing meta tags
 
Every page must include Open Graph meta tags. These are critical for WhatsApp link sharing, which is the primary channel for most clients.
 
```html
<meta property="og:title" content="[Page title - compelling, not generic]">
<meta property="og:description" content="[1-2 sentences, customer-facing, not SEO stuffing]">
<meta property="og:image" content="[full URL to og-share.jpg]">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="1200">
<meta property="og:type" content="website">
<meta property="og:url" content="[canonical URL]">
```
 
**OG image rules:**
- Dimensions: 1,200 x 1,200px (1:1 ratio, optimised for WhatsApp mobile previews)
- Must include the business name/logo and a clear visual that represents the service
- Text on the image must be readable at thumbnail size (minimum 48px equivalent)
- Include the OG image in the image plan deliverable (see below)
### Image plan and prompt deliverable
 
After completing the website build, provide an **image plan** as a separate deliverable. This plan must include:
 
1. **Image inventory**: A list of every image referenced in the HTML, with its filename, dimensions, and where it appears on the page.
2. **AI image prompts**: For each image, provide a detailed prompt suitable for use with an AI image generator (e.g. Midjourney, DALL-E). Each prompt must include:
   - Subject and composition
   - Colour palette that matches the website design
   - Mood and lighting direction
   - Aspect ratio
   - Style keywords (e.g. 'editorial photography', 'clean product shot', 'lifestyle')
   - Negative prompt suggestions where relevant (what to avoid)
3. **OG share image prompt**: A specific prompt for the 1:1 OG image.
Do not wait for the user to ask for the image plan. Include it automatically after every website build.
 
### SEO standards
 
Every page must include:
 
**Head section:**
- Unique `<title>` tag: [Primary keyword] | [Business name] (under 60 characters)
- `<meta name="description">` with a compelling, keyword-rich description (under 160 characters)
- Canonical URL: `<link rel="canonical" href="[URL]">`
- Viewport meta tag: `<meta name="viewport" content="width=device-width, initial-scale=1">`
**Content:**
- One `<h1>` per page only. It must contain the primary keyword naturally.
- Logical heading hierarchy: h1 > h2 > h3. Never skip levels.
- All images must have descriptive `alt` attributes that include relevant keywords naturally (not keyword-stuffed). Alt text should describe what is in the image for accessibility.
- Internal links where multiple pages exist.
**Technical:**
- Semantic HTML: use `<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<footer>` appropriately.
- `lang="en"` on the `<html>` tag (or appropriate language code).
- Structured data (JSON-LD) for local business schema when applicable:
```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "name": "[Business Name]",
  "telephone": "[Phone]",
  "address": { ... }
}
</script>
```
 
## 8. No Em-Dashes
 
Never use em-dashes (—) or en-dashes (–) anywhere in visible text: headings, body copy, buttons, CTAs, meta descriptions, alt text, or placeholder text. Use a comma, colon, full stop, or restructure the sentence instead.
 
- WRONG: "Transform your smile — book a consultation today"
- RIGHT: "Transform your smile. Book a consultation today."
Regular hyphens (-) for compound words are fine (e.g. 'AI-powered', 'full-service').
 
## 8a. Fixed Bottom CTA Bars (Sticky Bars)
 
If the design includes a fixed bottom bar (WhatsApp CTA, booking bar, call button, etc.), **read the `sticky-footer-bar` skill before implementing**. This is mandatory.
 
Key rules (see skill for full implementation):
- Always use `bottom: 0` with flat `padding: 14px 24px`
- **NEVER** use `env(safe-area-inset-bottom)` in the bar's `padding` or `bottom` properties. It breaks on real iOS and Android devices.
- Use a `::after` pseudo-element with `height: 50px` and `background: inherit` to bleed colour behind the iOS home indicator and Android gesture bar
- Add `transform: translateZ(0)` for GPU compositing
- Body needs `padding-bottom` matching bar height (typically 52px)
This pattern was tested on iPhone 15 Pro (Safari + Chrome) and multiple Android devices. Other approaches (safe area padding, safe area bottom offset) were tested and rejected due to inconsistent rendering.
 
## 9. Mandatory Self-Review Pass
 
After completing the first draft of any page or component, DO NOT present it yet. Run a silent self-review using the following critique prompts. Fix every issue found, then present the improved version as your first output.
 
### Design and layout review
- Is there any section where the visual hierarchy is unclear or competing?
- Are there any areas with too much density or too little breathing room?
- Does the mobile layout feel intentional, or just a squeezed version of desktop?
- Is there a section that feels generic or template-like that could be more distinctive?
### Copy review
- Read every headline: does it lead with the customer's problem or desire, or does it lead with the business's features? Fix any that lead with features.
- Read every CTA: does it tell the customer exactly what happens next? Rewrite any that say 'Contact Us', 'Learn More', 'Get Started', or 'Submit'.
- Is there any sentence that could lose a word without losing meaning? Cut it.
- Is there any jargon the target customer would not use themselves? Replace it with their language.
- Does the social proof use specific numbers or is it vague? Make it specific.
### Technical review
- Check every font size against the minimums in Section 1. Flag and fix any violations.
- Check spacing values against Section 2. Flag and fix any violations.
- Verify `text-wrap: balance` is on all headline elements.
- Scan all visible text for em-dashes or en-dashes. Replace any found.
- If the page has a hero with a background image, verify it uses `background-attachment: scroll`, `100svh`, and `overflow: hidden`. If `background-attachment: fixed` is present without a desktop-only media query, fix it immediately.
- Verify scroll-triggered animations are present on content sections. If the page has no animations at all, add them.
### Improvement pass
After fixing all issues above, ask yourself: 'If I had one more hour to work on this, what single change would have the biggest impact on conversion?' Then make that change.
 
Only after completing all four review stages should you present the output. Do not mention the self-review process to the user unless asked. Simply deliver the improved version as your first output.
 
## 10. Post-Delivery Refinement Pass
 
After presenting the initial build to the user, always offer a structured refinement pass. Do not wait for the user to ask. Present the offer immediately after the build output.
 
**Use this exact format:**
 
> **Your build is ready. Want me to run a refinement pass?** Pick any that apply:
> 1. 🔍 **Conversion copy** - sharpen headlines, CTAs, and objection handling for higher click-through
> 2. 📱 **Mobile polish** - review every section at 375px for spacing, readability, and scroll feel
> 3. 🎨 **Visual polish** - refine animations, spacing, colour contrast, and overall design cohesion
> 4. ⚡ **Performance and SEO** - tighten code, optimise image references, review meta tags and schema
> 5. 🧹 **Full sweep** - all of the above
 
**When the user selects a refinement pass:**
 
For each selected area, go through the build section by section and apply targeted improvements. Do not rewrite the entire page. Make surgical, specific changes and explain what was changed and why.
 
After completing the refinement pass, offer one more round: 'Anything else you'd like me to tighten up, or are we good to go?'
 
Maximum of 3 refinement rounds before delivering final. If the user keeps requesting changes beyond 3 rounds, they likely need to provide more specific feedback on what is not working, so ask them directly.
 
## 11. Pre-Delivery Checklist
 
Before presenting any frontend output, mentally verify:
 
**Typography and spacing:**
- [ ] No font size below 13px on mobile
- [ ] No font size below 14px on desktop (except where explicitly justified)
- [ ] Body text line-height is 1.6 or above
- [ ] `text-wrap: balance` is applied to all headlines and sub-headlines
- [ ] Section spacing is 60px+ on mobile, 80px+ on desktop
- [ ] Body text max-width does not exceed 720px
- [ ] Buttons have minimum 16px text with adequate padding (12px-16px vertical, 24px-32px horizontal)
- [ ] Eyebrow text uses weight/spacing/case for hierarchy, not tiny font size
**Hero and animations:**
- [ ] Hero background image uses `background-attachment: scroll` (not fixed) on mobile
- [ ] Hero uses `100svh` not `100vh`
- [ ] Hero container has `overflow: hidden`
- [ ] Scroll-triggered animations present on content sections
- [ ] Button hover states have visible transitions
- [ ] Animations respect `prefers-reduced-motion`
**Copy quality:**
- [ ] Hero headline is 12 words or fewer
- [ ] Every section leads with the customer's problem or desire, not the business's features
- [ ] CTAs describe what happens next, not generic 'Contact Us' or 'Learn More'
- [ ] Copy uses the customer's language, not industry jargon
- [ ] Social proof uses specific numbers, not vague claims
- [ ] No section tries to communicate more than one idea
- [ ] Emojis used appropriately for brand/industry (or omitted if unsuitable)
- [ ] FAQ answers are 3-5 sentences minimum with paragraph spacing
**Punctuation:**
- [ ] No em-dashes (—) or en-dashes (–) anywhere in visible text
**File structure and assets:**
- [ ] Main file is named `index.htm`
- [ ] All images in `/images/` folder, none embedded as base64
- [ ] `favicon.ico` included or flagged as needed
- [ ] OG meta tags present with 1,200x1,200 share image referenced
- [ ] Image filenames are lowercase, hyphenated, and descriptive
**SEO:**
- [ ] Unique `<title>` and `<meta description>` present
- [ ] One `<h1>` only, with logical heading hierarchy
- [ ] All images have descriptive `alt` attributes
- [ ] Semantic HTML tags used (`<header>`, `<main>`, `<section>`, `<footer>`)
- [ ] `lang` attribute on `<html>` tag
**Sticky bottom bars (if present):**
- [ ] If the page has a fixed bottom CTA bar, use the `sticky-footer-bar` skill
- [ ] Bar uses `bottom: 0` with flat padding (NO `env(safe-area-inset-bottom)` in padding or bottom)
- [ ] `::after` pseudo-element bleeds 50px of background below the bar for iOS/Android safe area
- [ ] Body has `padding-bottom` matching bar height to prevent content occlusion
- [ ] Scroll-triggered visibility uses `passive: true` on scroll listener
**Deliverables:**
- [ ] Image plan with AI prompts provided after the build
If any item fails, fix it before outputting the code.
