---
name: ad-proposal-builder
description: Zelix-only skill used by the /noxadevteam:zelix workflow for Zelix client builds; do not auto-apply to general noxadevteam /noxa-build or non-Zelix projects. Generates complete HTML advertising proposals for pitching Google Ads and Meta (Facebook/Instagram) ad management services to prospective clients. Use this skill when building ad proposals, marketing proposals, Google Ads pitch decks, Meta advertising plans, patient/lead acquisition proposals, or any client-facing document that outlines a paid advertising strategy. Triggers on any mention of 'ad proposal', 'advertising proposal', 'Google Ads proposal', 'Meta ads proposal', 'marketing proposal', 'pitch deck for ads', 'client proposal for advertising', 'lead acquisition plan', 'patient acquisition plan', 'ad plan HTML', or when the user asks to create a proposal for any client involving paid digital advertising (Google, Facebook, Instagram, TikTok). This skill produces a complete, branded HTML proposal page ready to share via URL. Use this skill even if the user just says 'build a proposal for [client name]' in the context of advertising services.
---

# Ad Proposal Builder

## What This Skill Does

Generates a single-file HTML advertising proposal that Zelix Labs sends to prospective clients or existing retainer clients. The proposal is a polished, interactive webpage (not a PDF) that the client opens in their browser. Two styles are available depending on the client context, and proposals can be configured as either a sales pitch or a strategy document.

**⚠️ MANDATORY: Every proposal build requires three sequential passes before delivery.** See "Mandatory 3-Pass Build Process" section for full details. Do not deliver a proposal after a single pass. The three passes are:
1. **Structure** — get all sections, content, and components in place
2. **Standards** — enforce typography, copy rules, branding, and component compliance
3. **Integration** — test all interactive systems together, fix cross-system bugs

Each pass has its own checklist at the end of this document. All three checklists must be completed before the proposal is shared with the user.

## Proposal Mode

Before building, determine the mode:

### Mode 1: Sales Pitch
**Use when**: New client, no existing relationship. Proposal needs to close the deal.
**Includes**: Pricing plans, payment/SGQR section, setup fees, plan comparison.

### Mode 2: Strategy Document
**Use when**: Existing retainer client. Client already pays us. Proposal shows our approach, not our pricing.
**Excludes**: Pricing, payment, SGQR, setup fees.
**Includes instead**: Current state audit (if data available), spend tier recommendations with justification, specific calendar dates on timeline.

If the user doesn't specify, ask. If they mention "retainer", "existing client", or "they already pay us", default to Mode 2.

---

## Style Selection

### Style A: Corporate Pitch
**Use when**: Formal pitch to a new enterprise or healthcare client; budget-heavy proposals; vertical-specific (dental, medical, legal); the client expects a structured corporate document.

**Look and feel**: Dark header gradient, sticky nav with section anchors, formal budget table on dark background, 90-day phased timeline, KPI cards, corporate tone.

**Reference**: Read `references/components.md` for all CSS and HTML patterns.

### Style B: Interactive Proposal
**Use when**: Pitching to SMBs, enrichment/lifestyle/creative businesses; multi-campaign proposals; when showing ad mockups (FB feed, IG Reels, Google Search) is valuable; when you want the client to interact with a budget slider.

**Look and feel**: Light warm background (#FAF8F5), Fraunces serif headings, photo gallery, Facebook/Instagram/Google ad mockups with real media, interactive budget slider with diminishing returns model, side-by-side pricing plans (Mode 1 only).

**Reference**: Read `references/interactive-components.md` for all CSS and HTML patterns.

### Decision Shortcut
If the user doesn't specify, ask. If you must default: use Style B for SMBs with under SGD 20k/month ad spend, Style A for larger or more formal clients.

---

## Required Inputs (Gather Before Building)

Before writing any HTML, collect these from the user. If missing, ask:

### Client Details
- **Client business name**
- **Client logo** (hosted URL or uploaded file. Use in ad mockup avatars, Google ad favicons, and prepared-for card. Do NOT use a letter placeholder when real logo is available)
- **Client vertical/industry**
- **Client location** (physical address if relevant)
- **Primary service offerings**

### Proposal Meta
- **Prepared by** (team member name)
- **Vetted by** (auto-assigned per Team Roster rules — do not ask): Select Director(s) based on proposal platform stack. See Team Roster section.
- **Date**
- **Status**: defaults to `Client Review`

### Campaign Scope
- **Platforms** (Google Ads, Meta, both, TikTok, etc.)
- **Number of campaigns/audiences** (e.g. 3: bathtubs, vanity, complete bathroom)
- **Monthly ad spend range**
- **Setup fee / plan pricing** (Mode 1 only)
- **Primary conversion action** (WhatsApp, form, call, booking link, showroom visit)
- **Trial offer details per audience** (free, paid, amount)

### Existing Account Data (Mode 2)
- **Google Ads screenshots or CSV exports** (performance, keywords, assets)
- **Meta Ads Manager exports** (campaign, ad set, results)
- **Current monthly spend** and how long the account has been running
- **Who managed before** (in-house team member name, agency, etc.)
- **Existing content production** (Does the founder shoot their own videos? UGC? Customer testimonials? Active social media presence? If yes, the Content Ecosystem section is required)

### Vertical-Specific Info
- **Target audience** per campaign (age, location, interests)
- **Key search terms** (for Google Search ad mockups)
- **Competitor context**
- **Funnel stages**

### Media Assets (Style B)
- **Photos** (for gallery section, categorised by audience segment)
- **Videos** (for IG Reels mockups. NEVER use static images in Reels mockups)
- **Landing page URLs and screenshots** per audience
- **Client logo file** (for ad mockup avatars)

---

## Zelix Labs Branding (Both Styles)

### Logos

> **⏳ PLACEHOLDER**: These logo URLs still point to `zetamedialabs.com`. Replace with `zelixlabs.com` equivalents once Zelix Labs logos are hosted.

| Version | URL | Use when |
|---------|-----|----------|
| White (no bg) | `https://www.zetamedialabs.com/images/whitelogo-nobg.png` | Dark backgrounds (Style A header/footer, Style B payment header) |
| Black (no bg) | `https://www.zetamedialabs.com/images/blacklogo-nobg.png` | Light backgrounds |
| Colour (no bg) | `https://www.zetamedialabs.com/images/colorlogo-nobg.png` | Style B hero + footer, any light bg where colour is preferred |
| Colour (white bg) | `https://www.zetamedialabs.com/images/colorlogo-withbg.png` | Contexts requiring solid background |

Do NOT apply CSS `filter: brightness(0) invert(1)` to the Zelix logo. Use the correct hosted variant instead. Only apply the filter to client logos that need inverting on dark backgrounds.

**CRITICAL: Logo contrast check.** Before finalising, verify EVERY instance of the Zelix logo is visible against its background. The colour logo is almost invisible on dark backgrounds (password gate, footer, dark sections). Rules:
- Dark background (navy, black, dark image overlay) → **always use white variant**
- Light background (white, cream, sky) → use colour or black variant
- Footer on dark background → white variant at `opacity: 0.7` minimum (not 0.5)
- Password gate with hero image → white variant (never colour)
- If in doubt, use the white variant. An invisible logo is worse than a slightly mismatched one.

### Platform Icons
- Facebook/Meta: `https://www.zelixlabs.com/images/assets/facebook-icon.webp`
- Google: `https://www.zelixlabs.com/images/assets/google-mini-icon.webp`
- WhatsApp: `https://www.zelixlabs.com/images/assets/WhatsApp_Logo_green-text.png`

### Platform Logos
- GoHighLevel (black text, light bg): `https://www.zelixlabs.com/images/platforms/go-high-level-black-text.png`
- GoHighLevel (white text, dark bg): `https://www.zelixlabs.com/images/platforms/go-high-level-white-text.png`
- respond.io (white text, dark bg): `https://www.zelixlabs.com/images/platforms/respond-io-white-text.png`

### Team Photos
- Brandon Chen: `https://www.zelixlabs.com/images/team/brandon-chen.png`
- Ryan Chua: `https://www.zelixlabs.com/images/team/ryan-chua.png`
- Stephanie Lim: `https://www.zelixlabs.com/images/team/stephanie-lim.png`

Use these as `<img>` with `object-fit: cover` inside circular avatar containers (48px). Add 🇸🇬 flag emoji after each team member name.

### Team Roster

| Name | Titles | Use when |
|------|--------|----------|
| Brandon Chen | Performance Specialist, Zelix Labs | **Prepared by** on all proposals. Always included. |
| Ryan Chua | Certified respond.io Partner · Director, Zelix Labs | **Vetted by** when proposal includes respond.io or WhatsApp automation. |
| Stephanie Lim | Certified GoHighLevel Partner · Director, Zelix Labs | **Vetted by** when proposal includes GoHighLevel or GHL CRM. |

**Assignment rules:**
- **Prepared by** is always Brandon Chen (unless the user specifies otherwise).
- **Vetted by** uses whichever Director suits the proposal's platform stack. If the proposal uses respond.io, use Ryan. If it uses GoHighLevel, use Stephanie. If both platforms appear, include both. If neither platform is specified, default to Ryan.
- The "Vetted by" field in the hero and footer shows the selected Director(s) with both titles on separate lines (partner certification on first line, Director role on second line).
- If the user specifies different team members or roles, follow their instruction.

### Payment Defaults (Mode 1 only)
- **Company**: Zelix Labs Pte. Ltd.
- **UEN**: 201200615E ⏳ (Pending: this is the legacy Zeta Media UEN. Update once Zelix Labs incorporation is finalised. NEVER get this wrong.)
- **SGQR image**: `https://www.zetamedialabs.com/images/sgqr-zeta-media.png` ⏳ (Pending: replace with Zelix Labs SGQR once available)
- **Accepted methods**: PayNow, DBS PayLah!, OCBC Pay Anyone, UOB Mighty, GrabPay, Bank of China, Citi, Standard Chartered
- **Payment reference**: Always include instruction to use a client shortcode
- **Receipt note**: "A receipt will be sent via WhatsApp once confirmed."

---

## Typography Standards

Follow Zelix web standards for ALL proposal builds. These are minimum sizes:

| Element | Desktop Min | Recommended |
|---------|------------|-------------|
| Body text | 18px | 18px |
| Section headings (h2) | 36px | 36-48px |
| Sub-headings (h3) | 24px | 24-32px |
| Eyebrow/label text | 14px | 14-16px |
| Tag/pill text | 14px | 14px |
| Table text | 15px | 15-16px |
| Card body text | 15px | 15-16px |
| Footer text | 14px | 14-15px |
| Reasoning box text | 16px | 16px |
| Button text | 16px | 16-18px |

**CRITICAL**: Never use font sizes below 13px for ANY visible text. Proposals are read by business owners, often 40-60 years old. Small text kills readability and trust.

**Line height**: Body text 1.7 minimum. Headlines 1.15-1.2.

**Text-wrap**: Apply `text-wrap: balance` to all headings.

---

## Section: Current State Audit (Mode 2)

When taking over a client's ad accounts from in-house management, include a data-backed audit section BEFORE the strategy. This section shows the client we've actually looked at their numbers, not just prepared a template.

### Structure
1. **Platform tabs** (Google Ads / Meta Ads) with stat cards
2. **Performance tables** (keywords, headlines, campaigns by cost/CTR/conversions)
3. **Red/amber/green findings** with explanations
4. **Priority action timeline** with specific dates

### Stat Cards
Four cards per platform showing key metrics. Colour-code: `.good` (green), `.warn` (amber/gold), `.bad` (red), `.neutral` (default).

### Findings Format
Each finding has a coloured indicator dot (red/amber/green), a bold heading, and a paragraph explanation. Break long explanations into 2 paragraphs with `<br><br>`. Always explain WHY something is a problem and WHAT we'd do about it.

### What to Look For (Google)
- Impression share (below 70% = red, money left on table)
- Conversion tracking (0 conversions = critical, bidding blind)
- Keyword performance by match type and CTR
- Headline CTR ranking (which messaging angles work)
- Sitelink performance (replace low CTR sitelinks)
- Search terms report (irrelevant queries = missing negatives)
- Competitor auction insights

### What to Look For (Meta)
- Number of ad sets vs total budget (too many = learning phase problem)
- Boost campaigns vs Ads Manager campaigns (Boosts always cost more)
- Campaign objectives (messaging-only = missing top of funnel)
- Cost per result variance across campaigns
- Audience targeting quality (brand interest targeting vs broad)
- Creative age (older creative can still be top performer)
- Retargeting pool existence (none = single-layer problem)

---

## Section: Campaign Deep-Dive

For each campaign, include a detailed breakdown that proves strategic depth.

### Components Per Campaign
1. **Strategic Reasoning** (reasoning-box) - Why this campaign exists, market gap, business model fit. Break into 2-3 paragraphs.
2. **Target Audience** (demo-grid) - Age, gender split with rationale, income bracket, Singapore-specific locations, life stage triggers, interest targeting.
3. **Google Search Keywords** (keyword-tags) - 12-15 specific long-tail terms.
4. **Negative Keywords** (keyword-tags with `.negative` class) - 10-14 exclusions with a reasoning-box explaining why each matters.
5. **Platform Strategy** (platform-split, 2-col grid) - Google vs Meta tactics side by side.
6. **Sample Ad Copy** (ad-copy-example cards) - One Google Search ad and one Meta primary text per campaign.

---

## Section: Content Ecosystem

When the client already produces their own content (founder videos, UGC, customer testimonials), include a Content Ecosystem section that maps how ALL creative sources work together. This prevents the client feeling like their content is being replaced.

### Three Content Layers
Display as a 3-column grid with coloured top borders:

1. **Brand Lifestyle Creative** (teal border, produced by Zelix) — aspirational imagery/video, cold traffic, awareness, brand building
2. **Founder and UGC Content** (gold border, shot by client) — authentic walkthroughs, showroom tours, behind-the-scenes, mid-funnel trust building
3. **Customer Testimonials** (green border, real customers) — video testimonials, review-based ads, retargeting, social proof

Each card shows: emoji icon, title, source label ("Produced by Zelix" / "Shot by [founder name]" / "Real customers"), description, and funnel-stage tags.

### Funnel Map
A 4-row grid showing which content type is primary vs supporting at each stage:
- **Cold traffic**: Brand creative (primary), founder intros (supporting)
- **Warm traffic**: Founder walkthroughs (primary), product deep-dives + review highlights (supporting)
- **Retargeting**: Showroom tours + full testimonials (primary), comparison ads (supporting)
- **Post-purchase**: Customer stories (primary), new arrivals from founder (supporting)

Use colour-coded cells: `.primary` (accent-light bg), `.secondary` (light bg), `.none` (dash).

### How We Work With Existing Content
4 feature cards explaining the practical service:
1. **Edit for performance** — take raw footage, add hooks, captions, branded end cards, CTAs
2. **Format for every placement** — one video becomes 9:16, 1:1, and 16:9
3. **A/B test UGC vs brand** — run both head-to-head, let data decide
4. **Content calendar alignment** — monthly brief with 3-4 UGC video prompts tied to the ad calendar

### Reasoning Box
End with a gold-bordered reasoning box explaining why the blend matters: polished-only hits a ceiling (looks like advertising), UGC-only looks unpolished (undermines premium positioning), the sweet spot is both working together across the funnel.

### When to Include
Include this section whenever the client mentions they already shoot content, run their own social media, have a founder who creates videos, or use customer testimonials. Position it BETWEEN Creative Direction and Campaign Deep-Dives.

---

## Section: Creative Direction Gallery

When creative assets are provided, display them categorised by audience segment.

### Categories (use as many as relevant)
- 👫 Couples
- 👨‍👩‍👧 Families
- 🧘 Singles and Lifestyle
- 🐕 Pets
- 💼 Professional
- 🏋️ Fitness/Active

### Rules
- Use `.gallery-grid` (3-column). Images can be `.g-item` (square) or `.g-item.wide` (2-col span).
- Videos use `.video-grid` (4-column) with `autoplay muted loop playsinline`.
- Do NOT mention generation tools. Focus on creative impact and A/B testing capability.
- End with `.creative-note` callout on why lifestyle creative outperforms product-only.

---

## Section: Spend Tier Recommendations (Mode 2)

Three tiers with hard justification from audit data.

### Tiers
- **Base** (minimum viable) - fixes structural problems
- **Growth** (recommended) - sweet spot for proper funnel operation
- **Scale** (market dominance) - aspirational but justified

### Each Tier Card Shows
Monthly spend, Google/Meta split with platform icons, projected bookings, purchases, revenue, ROAS, justification paragraph.

### Proof Section
Below tiers, 4-5 data points from the audit justifying the spend increase. Each with a large stat and explanation.

---

## Visual Funnel Flow

Use tiered visual flow, not numbered steps.

### Structure
`.funnel-visual-flow` with `.fvf-tier` rows: Ads > Landing > Engage > Convert. Each has icon, stage label pill (colour-coded), content with heading, description, platform pills.

### Landing Page Previews
Show `.lp-preview-grid` with screenshots of client landing pages between "Landing" and "Engage" tiers.

### Catalog Note
If client has a separate Shopify/catalog site needing alignment, add gold-bordered reasoning-box callout.

---

## Ad Mockup Rules

### Client Logo in ALL Mockups
Use actual client logo in FB Feed avatar (40px), IG Reels avatar (28px, white bg, 2px border), Google favicon (20px), prepared-for card.

### Instagram Reels: MUST Use Video
Never use static images. Key CSS:
- Video: `position: absolute; inset: 0; z-index: 0`
- Overlay gradient: starts at 45%, reaches `rgba(0,0,0,0.88)` at 100%
- Avatar: 28px circle, `border: 2px solid rgba(255,255,255,0.7)`, small padding
- All text: `z-index: 2`, `text-shadow: 0 1px 4px rgba(0,0,0,0.6)`
- Account at `bottom: 92px`, caption at `bottom: 58px`, CTA at `bottom: 14px`

### Facebook Feed: Use Real Images
Use product/lifestyle images from creative library. No gradient placeholders.

---

## Interactive Slider: Diminishing Returns

```javascript
const eff = Math.max(0.75, 1.0 - 0.065 * Math.log(spend / minSpend));
```

Apply efficiency factor to CPCs, booking rates, and conversion rates. ROAS must decrease at higher spend. Context notes must show dynamically calculated numbers (bookings, purchases, revenue, ROAS, cost per booking) per tier.

---

## Section: Reporting and Visibility (Both Modes)

Every proposal MUST include a Reporting and Visibility section. This section answers the client's unspoken question: 'How will I know if my money is working?' Place it after Campaign Deep-Dives and before Timeline.

**Section eyebrow**: 📊 Reporting and Visibility

### Philosophy

Zelix does not send monthly PDF reports that sit unopened in an inbox. Performance updates are pushed to the client via WhatsApp, the same channel their customers use. The client always knows how campaigns are performing without having to ask or log into a dashboard.

Open the section with 2-3 sentences conveying this philosophy. Keep the tone direct and confident, not defensive. Frame it as 'this is how we work', not 'unlike other agencies'.

### Reporting Cards

Display three cards in a `.reporting-grid` (3-column desktop, 1-column mobile). Each card has an emoji icon, bold heading, and 2-3 sentence description. Card styling matches the existing feature-card pattern used elsewhere in the proposal (rounded corners, subtle border or shadow, consistent padding).

**Card 1: 📱 Weekly WhatsApp Snapshots**
Every Monday, your account manager sends a short WhatsApp message with the numbers that matter: spend to date, leads generated, cost per lead, and booked appointments (or the relevant conversion metric for the vertical). No attachments, no logins. Just the key figures in a chat you already check daily.

**Card 2: 🚨 Milestone and Alert Notifications**
Proactive WhatsApp messages when something notable happens, good or bad. Examples: first lead from a new campaign, cost per lead exceeding target range for 3+ consecutive days, budget pacing significantly ahead or behind schedule, a creative hitting unusually high engagement. Red flags are escalated within 24 hours with a recommended action, not buried in a month-end summary.

**Card 3: 📞 Monthly Review Call**
A 20-30 minute call (WhatsApp voice/video or Google Meet) to walk through the month's performance, what's changing, and what's planned next. This is where strategy shifts, new campaign ideas, seasonal adjustments, and lead quality feedback are discussed.

### Monthly Rhythm Strip

Below the cards, show a horizontal visual strip (`.reporting-rhythm`) illustrating a typical month's cadence. Four columns (Week 1 through Week 4), each showing which touchpoints occur that week. Use icons matching the card emojis.

```
Week 1          Week 2          Week 3          Week 4
📱 Snapshot     📱 Snapshot     📱 Snapshot     📱 Snapshot
🚨 As needed   🚨 As needed   🚨 As needed    📞 Review call
                                                🚨 As needed
```

Style as a light-background strip with subtle column dividers. On mobile, stack vertically or use horizontal scroll with swipe hint.

### Escalation Protocol Callout

Below the rhythm strip, add a prominent callout box (accent-coloured left border, light background, matching the reasoning-box pattern but with a distinct 'protocol' feel):

> If your cost per lead exceeds the agreed target range for 3 consecutive days, we pause the affected campaign and notify you via WhatsApp within 24 hours with a diagnosis and recommended fix. No budget is wasted waiting for a scheduled call.

Adapt the trigger metric to the vertical: 'cost per lead' for most clients, 'cost per booking' for dental/beauty, 'cost per showroom visit' for home services. Use whatever conversion metric matches the proposal's primary conversion action.

### Reasoning Box

End the section with a gold-bordered reasoning box (matching the existing `.reasoning-box` pattern) explaining why this approach matters:

Most agencies send a 20-page report at month-end. By then, two weeks of underperformance have already burned budget. Zelix's approach is the opposite: short, frequent updates via WhatsApp so you're never surprised, and immediate escalation when something needs attention, not when the calendar says so.

Keep to 2-3 sentences. Do not repeat the card descriptions.

### Reporting Cadence

The reporting cadence is the same for all clients regardless of spend tier or plan. Do not create tiered reporting packages or imply that higher-spend clients get more visibility. Every client gets weekly snapshots, milestone alerts, and a monthly call.

### Copy Rules for This Section

- Do not mention 'dashboard', 'Looker Studio', 'Google Sheets', or any self-serve reporting tool
- Do not reference internal tools by name (Make.com, respond.io) in the client-facing copy
- Use 'account manager' not 'team' or 'we' when describing who sends the updates
- The escalation protocol must include a specific day threshold (3 days) and response window (24 hours)
- British English throughout

---

## Timeline Rules

**Mode 1**: Generic "Week 1 / Week 2 / Week 3-4" is acceptable.
**Mode 2**: ALWAYS use specific calendar dates. Ask user for milestone dates. Colour-code key dates in green. Match audit priority actions to same dates.

---

## Copy Rules (Both Styles)

- **No em-dashes or en-dashes.** Use commas, colons, periods, or hyphens for ranges.
- **British English only.** Optimise, colour, recognised.
- **No "AI" language.** Use "WhatsApp automation", "respond.io" etc.
- **No tool name references** for creative assets.
- Emojis in section headers for visual clarity.
- **Emojis in ALL navigation items** (sticky nav, sidebar nav, mobile drawer). Each nav label must include the same emoji used in its corresponding section eyebrow. This is mandatory and applies to every proposal.
- Conversational tone, not corporate-speak.
- **Break long text blocks.** Max 3-4 sentences per paragraph. Use `<p>` tags in reasoning boxes.
- Add 🇸🇬 flag emoji after team member names.

---

## Footer Design

Mirror the hero team section:
1. Team cards (`.proposal-meta` / `.meta-card`) with photos, names + 🇸🇬, roles
2. Metadata row (document ref, date, status)
3. Zelix logo (colour variant, 40px)
4. Links (zelixlabs.com, WhatsApp)
5. Confidentiality notice

---

## Vertical Adaptation Guide

| Element | Home/Bathroom | Dance/Enrichment | Dental | Beauty | F&B |
|---------|--------------|-----------------|--------|--------|-----|
| Audiences | Bathtubs, Vanity, Complete Set | Kids, Adults Group, Private | Implants, Invisalign, General | Facial, Body, Hair | Dine-in, Catering, Delivery |
| Conversion | Showroom visit / WhatsApp | WhatsApp | WhatsApp | WhatsApp / Booking | WhatsApp / Online order |
| Trial offer | Free showroom consultation | Free / SGD 50 | Free consultation | Free consultation | First-order discount |
| Budget range | SGD 12,000-100,000 | SGD 2,500-5,000 | SGD 3,000-4,400 | SGD 2,000-3,500 | SGD 1,500-3,000 |

---

## File Naming

The proposal HTML file is ALWAYS named `index.html`. No exceptions. No client-specific filenames like `hera-ad-proposal.html`. This ensures clean URLs when hosted (e.g. `zelixlabs.com/proposals/hera/` serves the file automatically without needing `/index.html` in the URL).

When media assets are included, the folder structure is:
```
proposal-folder/
├── index.html
└── media/
    ├── image-1.png
    ├── video-1.mp4
    └── client-logo.webp
```

---

## UX Interactions

### Lightbox
All gallery images, video grid items, IG Reel images, and FB ad media images must be clickable to open in a full-screen lightbox overlay. This lets the client view creative assets at full size.

- Lightbox is a single reusable `<div>` with `position: fixed; inset: 0; z-index: 9999; background: rgba(0,0,0,0.92); backdrop-filter: blur(8px)`.
- Images display at `max-width: 92vw; max-height: 88vh; object-fit: contain`.
- Videos play with native controls, autoplay, and playsInline.
- Close on: clicking backdrop, clicking X button, or pressing Escape.
- Apply `cursor: zoom-in` on all triggerable elements.
- Use JS `querySelectorAll` to attach click handlers dynamically rather than adding onclick attributes to every element manually.

### Swipe Hints (Mobile)
Horizontal scroll containers (FB ad mockups) must show a swipe hint on mobile (`display: none` on desktop, `display: block` under 768px). Text: "👆 Swipe right to see more ads". Add a subtle horizontal nudge animation.

### Slider Nudge
The budget slider is not obviously interactive. Add a nudge label above it with arrow icons and "Drag to adjust budget" text. Apply a jiggle keyframe animation (3 cycles). Hide the nudge label on first slider interaction using `{ once: true }` event listener.

### Horizontal Scroll Prevention
Mobile browsers shift horizontally when animations or elements overflow. Apply these rules:
```css
body { overflow-x: hidden; }
.container { overflow-x: hidden; }
```
**IMPORTANT**: Do NOT apply `overflow-x: hidden` to `html`. Applying it to both `html` and `body` simultaneously causes a known iOS Safari and Android Chrome bug that truncates vertical scrolling. Only apply it to `body`.

Also ensure `.fb-scroll` has `max-width: 100%; -webkit-overflow-scrolling: touch`.

### Table Scroll on Mobile
All data tables (keyword performance, headline CTR, campaign results) must be wrapped in a `.table-scroll` container with `overflow-x: auto` and `-webkit-overflow-scrolling: touch`. Tables keep `min-width: 500px` so columns stay readable and scroll horizontally instead of crushing.

### Progress Bar
Thin 3px accent-coloured bar fixed at the very top of the viewport. Fills left-to-right based on scroll position. Must have `pointer-events: none` so it never blocks clicks on elements below it (P&C bar, mobile drawer).

```css
.progress-bar {
  position: fixed; top: 0; left: 0; right: 0; height: 3px;
  z-index: 9998; pointer-events: none;
}
```

Update width on scroll with `passive: true` listener.

### Sidebar Navigation (Desktop 1200px+)
Fixed left panel (220px wide) with section links. Appears ONLY after scrolling past the hero section (not visible at the top). Key rules:

- Use `opacity` transition for fade-in, not `display: none/block` (avoids layout jank)
- Track active section via `IntersectionObserver` with `rootMargin: '-20% 0px -60% 0px'`
- Clicking a section smooth-scrolls to it
- **The sidebar MUST NOT shift or shrink body content.** The sidebar is `position: fixed` and sits in the natural margin space to the left of the centred 800px container. At 1200px+ there is already ~200px of empty margin on each side. Do NOT add `padding-left`, `margin-left`, or any width adjustment to `.container` or `body` when the sidebar is active. This has caused layout bugs in every proposal where it was attempted.
- Include "Save as PDF" button at bottom that triggers `window.print()`
- Include a `@media print` stylesheet that: hides all interactive elements (password gate, P&C bar, sidebar, mobile drawer, progress bar, lightbox, CTA buttons), resets hero to light colours with no background image, resets all animations to visible, sets proper page-break rules, and uses `print-color-adjust: exact`
- Hidden on screens under 1200px
- **Nav labels must include the emoji from the matching section eyebrow** (e.g. "🎯 Overview", "📅 Timeline")

**Structure:**
```
.sidebar-nav (fixed left, opacity transition)
  .sn-items
    .sn-item (per section, data-target="sec-id")
  .sn-actions
    button (Save as PDF)
```

Each section in the proposal needs an `id` attribute (e.g. `id="sec-audit"`, `id="sec-competitors"`) matching the `data-target` on the nav items.

### Mobile Section Drawer (under 1200px)
Replaces the sidebar on mobile. Fixed bar at top of viewport showing the current section name. Tapping the bar opens a full drawer overlay listing all sections.

**Behaviour:**
- Shows current section name + chevron icon
- Tap to expand: drawer slides open with `max-height` transition (0 to 70vh)
- Chevron rotates 180° when open
- Active section highlighted in accent colour
- Tap any section: drawer closes, page smooth-scrolls (with offset for the bar height)
- Drawer auto-closes on scroll
- Frosted glass background (`backdrop-filter: blur`)
- Hidden on screens 1200px+
- **Drawer items and the current-section label must include the emoji from the matching section eyebrow**

**Structure:**
```
.mobile-section-bar (fixed top, transform transition)
  .msb-header (tap target)
    .msb-label (current section text)
    .msb-chevron (rotating arrow)
  .msb-drawer (expandable)
    .msb-item (per section, data-target="sec-id")
```

### P&C Notice Bar
Permanent dark bar (`background: #1A1A1A`) at the top of the page. Shows after password gate is unlocked. Contains 🔒 icon, "Private and Confidential" in bold, and explanation text. No dismiss button (stays permanently). Uses `position: sticky; top: 0` so it scrolls with the page but sticks at the top.

### Hero Section (Full-Width)
The hero section must sit OUTSIDE the `.container` div to achieve full-viewport-width background imagery. Structure:

```
.proposal-wrap (controlled by password gate)
  section.hero (full width, outside container)
    .hero-bg > img (cover, brightness 0.22, gradient overlay fading to body bg)
    .hero-inner (centered content)
  .container (800px max-width, holds all other sections)
    section#sec-audit
    section#sec-competitors
    ...
  footer
```

All hero cards (prepared-for, team meta, status pills, glance strip) use frosted glass: `rgba(255,255,255,0.1)` backgrounds with `backdrop-filter: blur(12px)` and white text. The gradient overlay must fade from dark at top to the body background colour at bottom for seamless transition.

---

## Document Protection

Every proposal MUST include three layers of protection. These are non-negotiable.

### 1. Password Gate
Full-screen overlay on page load. Content is hidden (`display: none` on `.container`) until the correct code is entered. Components:

- Zelix **white** logo (centered, dark background requires white variant)
- "This document is protected" heading
- Brief confidentiality message
- Password input + "Open" button
- **Visibility toggle** (eye icon inside the input field). Tap to switch between `type="password"` and `type="text"`. Icon toggles between 👁 (hidden) and 🙈 (visible). Reduces friction for clients typing codes on mobile.
- Error state on incorrect entry (red border flash, error text for 2.5s)
- Same background image as the hero section (darkened to ~18% brightness, desaturated) for visual consistency
- All text white, input fields frosted glass (`rgba(255,255,255,0.1)` with `backdrop-filter: blur(8px)`)
- `sessionStorage` persistence so the user doesn't re-enter on every page interaction
- Enter key bound to submit

**Access code convention**: Use client name + year (e.g. `HERA2026`, `GALAXY2026`). Stored in a JS constant. Send the code to the client separately via WhatsApp. Always add a comment in the code telling the user where to change it:

```javascript
const ACCESS_CODE = 'CLIENTNAME2026'; // Change this to client-specific code
```

**Case-insensitive matching is mandatory.** The password check must normalise input with `.trim().toUpperCase()` (or equivalent) before comparing. This means `ALIGN2026`, `Align2026`, and `align2026` all unlock the gate. Clients type codes on mobile keyboards that auto-capitalise unpredictably, so strict casing creates unnecessary friction.

On correct entry: hide gate (`.unlocked` class), show P&C bar, show `.proposal-wrap`. On incorrect: flash red border, show error text, auto-clear after 2.5s.

**Visibility toggling**: Use a CSS class (`.hidden { display: none; }`) on `.proposal-wrap` rather than an inline `style="display:none;"`. Toggle with `classList.remove('hidden')`. After removing the class, force a layout recalculation with `void wrap.offsetHeight` before initialising IntersectionObservers. This prevents mobile browsers from failing to recalculate scroll height after the content is revealed.

**CSS for gate:**
```css
.pw-gate {
  position: fixed; inset: 0; z-index: 10000;
  background: var(--bg);
  display: flex; align-items: center; justify-content: center;
  flex-direction: column; gap: 24px; padding: 24px;
}
.pw-gate.unlocked { display: none; }
```

**Important**: This is client-side JS, not server-side security. It stops casual access and signals professionalism. For real cryptographic protection, host behind Cloudflare Access or similar. For proposal links shared via WhatsApp, this is the right level.

### 2. P&C Warning Bar
Permanent dark bar at top of page after unlocking. See "P&C Notice Bar" in UX Interactions for full spec. Key points: no dismiss button (stays permanently), `position: sticky; top: 0`, contains confidentiality text mentioning the client name, non-indexable status, and removal after review.

### 3. Search Engine Blocking
Always include both meta tags in `<head>`:

```html
<meta name="robots" content="noindex, nofollow, noarchive, nosnippet">
<meta name="googlebot" content="noindex, nofollow">
```

---

## Mandatory 3-Pass Build Process

**This is non-negotiable.** Every proposal build MUST complete three sequential passes before delivery. Do not skip passes. Do not combine passes. Each pass has a specific focus and its own checklist section below. The proposal is not ready for delivery until all three passes are complete and every checklist item is confirmed.

This process exists because the skill has ~15 independent systems (password gate, sidebar nav, mobile drawer, progress bar, lightbox, ad mockups, interactive slider, scroll animations, reporting, payment, typography, etc.) that must coexist in a single HTML file. Single-pass builds consistently miss interaction bugs, typography violations, and integration failures that only surface when all systems are active together.

### Pass 1: Structure

**Goal**: Get all sections, content, and components into the HTML file.

Build the complete proposal end-to-end: password gate, hero, all content sections, ad mockups, interactive slider, reporting, timeline, pricing, payment, footer. Focus on getting the right content in the right order with the right data. Do not worry about pixel-perfect styling or edge cases yet.

**When Pass 1 is complete**: Every section from the skill spec exists in the HTML. All content is populated with real client data. All interactive components (slider, mockups, gallery) are functional. The file renders without errors.

Run the **Pass 1 Checklist** below before proceeding.

### Pass 2: Standards

**Goal**: Enforce typography, copy rules, branding, and component-level compliance.

Walk through every line of CSS and HTML checking against the skill's standards:
- Typography minimums (18px body, 14px labels, 1.7 line-height, `text-wrap: balance`)
- Copy rules (no em-dashes/en-dashes, British English, no "AI" language, emojis in nav items)
- Branding (correct Zelix logo variant per background, team photos with flags, client logo in all mockup avatars)
- Ad mockup specs (IG Reels gradient depth, avatar sizes, FB real images, Google coloured logo)
- Reporting section compliance (3 cards, rhythm strip, escalation protocol, reasoning box)

**When Pass 2 is complete**: Every font size meets minimums. No dashes remain. All logos are correct for their background. Ad mockups match platform specs.

Run the **Pass 2 Checklist** below before proceeding.

### Pass 3: Integration

**Goal**: Test all interactive systems together and fix cross-system bugs.

This is where interaction bugs surface. Test the full user journey:
1. Password gate loads, accepts correct code (case-insensitive), persists via sessionStorage
2. P&C bar appears after unlock, stays permanently
3. Hero renders full-bleed with background image, content sits on top
4. Scroll past hero: sidebar appears on desktop (1200px+), mobile drawer appears on mobile
5. Sidebar does NOT shift or shrink body content (fixed position, sits in natural margin space)
6. Active section tracking updates sidebar + mobile drawer as user scrolls
7. Clicking nav items smooth-scrolls to correct section
8. Mobile drawer opens/closes on tap, auto-closes on scroll
9. Progress bar fills correctly across full page scroll
10. Lightbox opens on gallery/ad media clicks, closes on backdrop/X/Escape
11. Budget slider updates all projections, nudge label hides on first interaction
12. Swipe hints visible on mobile for horizontal scroll sections
13. Scroll animations trigger on all sections, fallback fires after 2s
14. `overflow-x: hidden` on `body` only, NEVER on `html`
15. Print styles hide all interactive elements, reset animations
16. No horizontal page shift on any mobile viewport

**When Pass 3 is complete**: The proposal works as a complete, interactive document from password entry to payment section with no layout bugs, broken interactions, or missing states.

Run the **Pass 3 Checklist** below before delivering to the user.

---

## Build Checklist

### Pass 1 Checklist: Structure

Run this after completing the initial build. Every item must be confirmed before moving to Pass 2.

#### Content
- [ ] Correct style (A/B) and mode (1/2)
- [ ] Campaign deep-dives with demographics, keywords, negatives, platform strategy, ad copy
- [ ] Timeline uses specific dates (Mode 2) or phased weeks (Mode 1)
- [ ] Content Ecosystem section present if client produces their own content (founder videos, UGC, testimonials)

#### Reporting and Visibility
- [ ] Reporting and Visibility section present (after Campaign Deep-Dives, before Timeline)
- [ ] Three reporting cards (WhatsApp snapshots, milestone alerts, monthly call)
- [ ] Monthly rhythm strip showing weekly cadence across 4 weeks
- [ ] Escalation protocol callout with specific trigger (3 days) and response window (24 hours)
- [ ] Escalation metric matches proposal's primary conversion action
- [ ] Reasoning box explaining push-based reporting philosophy
- [ ] No mention of dashboards, Looker Studio, or self-serve tools

#### Document Protection
- [ ] Password gate present and functional
- [ ] Access code set to client-specific value (not default)
- [ ] P&C warning bar markup present
- [ ] `noindex, nofollow` meta tags in head
- [ ] `googlebot noindex` meta tag in head

#### Sections and Navigation
- [ ] All major sections exist with `id` attributes (e.g. `id="sec-audit"`, `id="sec-timeline"`)
- [ ] Sidebar nav HTML present with matching `data-target` values
- [ ] Mobile drawer HTML present with matching `data-target` values
- [ ] Progress bar HTML present
- [ ] Lightbox HTML present
- [ ] Hero section is OUTSIDE `.container` for full-width background
- [ ] `.proposal-wrap` wrapper present around all post-gate content

#### Components
- [ ] Ad mockups present (FB Feed, IG Reels, Google Search as applicable)
- [ ] Interactive budget slider present with diminishing returns model
- [ ] Gallery section present (if creative assets provided)
- [ ] Pricing plans present (Mode 1) or spend tiers present (Mode 2)
- [ ] Payment/SGQR section present (Mode 1 only)
- [ ] UEN 201200615E confirmed correct (if payment included)
- [ ] Footer with team cards, metadata, logo, links, confidentiality notice

#### Technical
- [ ] **File named `index.html`** (always, no exceptions)
- [ ] OG/Twitter meta tags in head
- [ ] Google Fonts loaded (DM Sans + Fraunces for Style B, Plus Jakarta Sans + DM Serif Display for Style A)
- [ ] Self-contained HTML (or documented media folder)
- [ ] File renders without console errors

---

### Pass 2 Checklist: Standards

Run this after Pass 1 is confirmed. Walk through every CSS rule, every inline style, and every piece of copy. Every item must be confirmed before moving to Pass 3.

#### Typography
- [ ] Body text 18px minimum
- [ ] No text below 14px on desktop, 13px on mobile (excluding ad mockup platform-native elements)
- [ ] Line-height 1.7 on body
- [ ] `text-wrap: balance` on all headings (h1, h2, h3)
- [ ] Hierarchy via weight/spacing/case, not tiny font size
- [ ] Inline `font-size` values checked (these are the most commonly missed; search for `font-size: 1[0-3]px` excluding mockup classes)

#### Copy Rules
- [ ] No em-dashes or en-dashes anywhere (search for `–` and `—` characters)
- [ ] No "AI" language or tool name references in client-facing copy
- [ ] British English throughout (optimise, colour, recognised)
- [ ] Long text blocks broken into paragraphs (max 3-4 sentences per block)
- [ ] Emojis in ALL nav items (sidebar, mobile drawer) matching section eyebrows
- [ ] 🇸🇬 flag emoji after team member names

#### Branding
- [ ] Zelix logo: white variant on ALL dark backgrounds (password gate, hero, payment header, footer if dark)
- [ ] Zelix logo: colour or black variant on light backgrounds only
- [ ] Every Zelix logo instance visually checked for contrast
- [ ] Footer logo at `opacity: 0.7` minimum on dark backgrounds (not 0.5)
- [ ] Team photos as `<img>` with `object-fit: cover` inside circular 48px avatars
- [ ] Client logo in ALL ad mockup avatars (FB Feed 40px, IG Reels 28px, Google favicon 20px)
- [ ] Platform icons from hosted .webp URLs
- [ ] Footer mirrors hero team card structure

#### Ad Mockups
- [ ] IG Reels use VIDEO, never static images
- [ ] IG Reels overlay gradient reaches `rgba(0,0,0,0.88)` at 100%
- [ ] IG Reels avatar 28px circle with white bg and 2px border
- [ ] IG Reels text has `text-shadow: 0 1px 4px rgba(0,0,0,0.6)` and `z-index: 2`
- [ ] FB Feed ads use real imagery, not gradient placeholders
- [ ] FB Feed ads left-aligned, Helvetica/Arial font family
- [ ] Google Search ads have coloured "Google" logo and 2x2 sitelinks grid
- [ ] All mockups use `font-family` matching their real platform

#### Reporting Section
- [ ] Nav items (sidebar, mobile drawer) include 📊 emoji for reporting section
- [ ] Card descriptions use 'account manager' not 'team' or 'we'
- [ ] Escalation protocol includes specific day threshold (3 days) and response window (24 hours)

---

### Pass 3 Checklist: Integration

Run this after Pass 2 is confirmed. Test the full interactive experience. Every item must be confirmed before delivering.

#### Password Gate
- [ ] Gate loads on page open, body scroll is locked
- [ ] Password check is case-insensitive (`.trim().toUpperCase()`)
- [ ] Enter key triggers submit
- [ ] Password visibility toggle (eye icon) switches between password/text
- [ ] Incorrect entry: red border flash, error text, auto-clear after 2.5s
- [ ] Correct entry: gate fades out, P&C bar appears, `.proposal-wrap` revealed
- [ ] sessionStorage persistence: refreshing the page after unlock does not re-show the gate
- [ ] `.proposal-wrap` uses CSS class (`.hidden`), not inline `style="display:none"`
- [ ] Layout recalculation (`void wrap.offsetHeight`) fires after revealing content
- [ ] Gate has same background image as hero (darkened, desaturated)

#### Navigation
- [ ] Sidebar nav appears on desktop (1200px+) ONLY after scrolling past hero
- [ ] Sidebar uses opacity fade-in transition (not display toggle)
- [ ] Sidebar does NOT shift or shrink body content (sidebar is `position: fixed` in natural margin space)
- [ ] Active section highlights update in sidebar as user scrolls
- [ ] Clicking sidebar item smooth-scrolls to section
- [ ] Save as PDF button triggers `window.print()`
- [ ] Mobile drawer appears on screens under 1200px after scrolling past hero
- [ ] Mobile drawer shows current section name + chevron
- [ ] Drawer expands/collapses on tap with `max-height` transition
- [ ] Chevron rotates 180° when open
- [ ] Active section highlighted in accent colour in drawer
- [ ] Tapping drawer item: drawer closes, page scrolls to section
- [ ] Drawer auto-closes on scroll
- [ ] Sidebar hidden under 1200px, drawer hidden at 1200px+

#### Interactive Components
- [ ] Progress bar fills left-to-right on scroll, `pointer-events: none`
- [ ] Lightbox opens on gallery images, FB ad media, IG Reel media
- [ ] Lightbox closes on backdrop click, X button, and Escape key
- [ ] Videos in lightbox play with native controls
- [ ] Budget slider updates all projection cards in real-time
- [ ] Slider uses diminishing returns (`Math.max(0.75, 1.0 - 0.065 * Math.log(spend / minSpend))`)
- [ ] Context notes appear at higher spend thresholds
- [ ] Slider nudge label visible on load, hides on first interaction (`{ once: true }`)
- [ ] Swipe hint visible on mobile for FB ad horizontal scroll
- [ ] Scroll animations trigger on all `.animate-in` elements
- [ ] Animate-in fallback: `setTimeout` forces `.visible` after 2s on any missed elements

#### Layout and Overflow
- [ ] `overflow-x: hidden` on `body` only, NEVER on `html`
- [ ] `.container` has `overflow-x: hidden`
- [ ] No horizontal page shift on any mobile viewport (test at 375px)
- [ ] P&C bar is `position: sticky; top: 0` and stays permanently (no dismiss)
- [ ] Mobile drawer sits below P&C bar (correct `top` offset)
- [ ] All data tables wrapped in `.table-scroll` with horizontal scroll on mobile

#### Print
- [ ] `@media print` hides: password gate, P&C bar, sidebar, mobile drawer, progress bar, lightbox, CTA buttons, payment section
- [ ] Print resets all animations to visible
- [ ] Print resets hero (no background image dependency)
- [ ] `print-color-adjust: exact` for coloured sections

#### Mobile Responsive
- [ ] Mobile responsive at 375px width
- [ ] All grids collapse to single column at 600px
- [ ] FB ad cards scroll horizontally on mobile
- [ ] IG Reels stack to single column on mobile
- [ ] Payment card body stacks vertically on mobile
- [ ] Gallery grid collapses to 2-column on mobile
- [ ] At-a-glance strip collapses to 3-column then wraps on mobile

---

### Delivery

After all three passes are confirmed, the proposal is ready for delivery. Present the file to the user with a brief summary of what's included, and flag any items that need client input (e.g. missing photos, logo URL, video files).
