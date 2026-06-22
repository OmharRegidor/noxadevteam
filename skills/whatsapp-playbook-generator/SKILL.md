---
name: whatsapp-playbook-generator
description: Zelix-only skill used by the /noxadevteam:zelix workflow for Zelix client builds; do not auto-apply to general noxadevteam /noxa-build or non-Zelix projects. Generates complete, bilingual WhatsApp broadcast campaign playbooks for any business vertical. Use this skill when building WhatsApp marketing plans, broadcast calendars, WhatsApp campaign strategies, or messaging playbooks for any client. Triggers on any mention of WhatsApp broadcast, WhatsApp marketing, WhatsApp campaign, broadcast calendar, messaging playbook, WhatsApp plan, broadcast strategy, or when the user asks to create a WhatsApp marketing plan for any business (wellness, dental, F&B, beauty, automotive, fitness, real estate, education, medical, e-commerce, home services, legal, pet care, co-working). Also triggers when asked to build a respond.io broadcast plan, WhatsApp ROI calculator, or client WhatsApp playbook. This skill produces a complete password-gated HTML playbook with bilingual messages, ROI calculator, creative briefs, and management insights ready to share with clients.
---

# WhatsApp Broadcast Playbook Generator

This skill generates complete, client-ready WhatsApp broadcast campaign playbooks as password-gated HTML documents. Each playbook includes a 12-month campaign calendar, bilingual message templates, creative briefs, an interactive ROI calculator, management insight sections, and Zelix Labs CTAs.

Read this file completely before generating any playbook.

For vertical-specific campaign libraries and message templates, read the appropriate file from `references/` after completing the client intake.

---

## 1. Two-Phase Workflow

Every playbook follows a two-phase process. Never skip Phase 1.

### Phase 1: Plan (present to user for approval before building)

Generate a structured plan document covering:

1. **Client profile summary** (business name, vertical, market, audience size, avg transaction value, languages, AI agent status)
2. **Proposed 12-month campaign calendar** (campaign name, type, proposed broadcast date, send time, creatives-due date)
3. **Campaign mix breakdown** (how many seasonal, cultural, lifecycle, promotional, educational, event-based, partnership campaigns)
4. **Message tone direction** (with 1 sample message in each language)
5. **Calculator assumptions** (WhatsApp API rate for market, open rate, reply rate, booking conversion rate, avg transaction value)
6. **Recommended audience segments**

Present this plan to the user. Wait for approval or revisions before proceeding to Phase 2.

### Phase 2: Build (only after plan is approved)

Generate the complete HTML playbook following the output structure in Section 6.

---

## 2. Client Intake

Before generating the plan, gather or infer these variables. Ask the user if any are missing. Do not guess critical numbers (audience size, transaction value).

| Variable | Required | Notes |
|---|---|---|
| Business name | Yes | Used in hero, footer, password gate |
| Business vertical | Yes | Determines campaign library. See Section 3. |
| Market / location | Yes | Determines cultural calendar, language mix, API rates. See Section 4. |
| Local contact database size | Yes | Must be a specific number. Do not round. |
| Average transaction value | Yes | In local currency. Ask if not provided. |
| Languages needed | Yes | Usually 2 for HK/SG. Determine primary and secondary. |
| AI booking agent? | Yes | Determines CTA style: reply-to-book vs booking link |
| Brand tone | Infer | Premium, casual, clinical, playful, warm. Infer from vertical if not stated. |
| Logo URL | Optional | img src for password gate, hero, footer |
| Password for gate | Optional | Default to businessname + current year (lowercase) |
| Background color | Optional | Match brand. Default #fdf7ea (warm cream) |
| Accent color | Optional | Match brand. Default #8B6E4E |
| Who handles execution | Infer | Zelix Labs or self-managed. Default Zelix Labs. |

---

## 3. Vertical Campaign Libraries

Every playbook contains two layers of campaigns:

### Universal campaigns (every vertical gets these)

These 8 campaigns appear in every playbook regardless of vertical:

1. **New Year Reset** (January). Fresh start positioning. Promote signature service at a new year price.
2. **Lapsed Client Reactivation** (April and October). Two rounds per year. Warm tone, welcome-back offer for 91 to 180 day lapsed. Free session for 180+ dormant.
3. **Birthday Month VIP** (Monthly, automated). Complimentary add-on or upgrade. Personalised with [Name].
4. **New Client Nurture** (7 days post first visit, automated). Second visit incentive. Educate on compounding benefits.
5. **Visit/Purchase Milestone** (Triggered at 5th, 10th, 20th). Celebrate loyalty. Free upgrade.
6. **Flash Fill / Last-Minute Availability** (As needed, max 1x/month). Fill cancellation gaps. Time-limited, reply-fast energy.
7. **Referral Programme Push** (March and September). Dual incentive: referrer and referee both benefit.
8. **Year-End VIP Appreciation** (December). Gratitude message to top clients. No selling. Pure retention.

### Vertical-specific campaigns (12 to 16 additional campaigns)

Read the appropriate reference file from `references/` for the full campaign library per vertical:

| Vertical | Reference File | Key Cultural Hooks |
|---|---|---|
| Wellness / Spa / Massage | `references/wellness.md` | Valentine's couples, summer body prep, autumn immunity, post-marathon |
| Dental | `references/dental.md` | Back-to-school, insurance deadline, whitening for weddings |
| F&B / Restaurant | `references/fnb.md` | CNY reunion, Valentine's set, summer menu, Mid-Autumn |
| Beauty / Aesthetics | `references/beauty.md` | Wedding season, summer skin, festive glam, skin renewal |
| Automotive | `references/automotive.md` | CNY road trip prep, typhoon season check, year-end service |
| Fitness / Gym | `references/fitness.md` | New Year goals, summer shred, marathon prep, corporate wellness |
| Real Estate | `references/real-estate.md` | Market updates, new launches, stamp duty changes, rental season |
| Education / Tutoring | `references/education.md` | Exam prep, summer programmes, back-to-school, early bird enrolment |
| Medical / Clinic | `references/medical.md` | Flu season, health screening, allergy season, year-end check-up |
| E-commerce / Retail | `references/ecommerce.md` | 11.11, Black Friday, CNY gifting, summer sale, Christmas |
| Home Services | `references/home-services.md` | Pre-CNY deep clean, typhoon prep, autumn maintenance, move-in season |
| Pet Care | `references/pet-care.md` | Summer heat safety, tick season, holiday boarding, annual check-up |

If the user's vertical is not listed, build a custom campaign library by combining the universal campaigns with 12 to 16 vertical-appropriate seasonal, cultural, and promotional campaigns. Use the closest matching vertical as a starting template.

---

## 4. Market Configuration

### Hong Kong

| Setting | Value |
|---|---|
| WhatsApp API rate (marketing) | HK$0.57 per message |
| WhatsApp API rate (utility) | HK$0.12 per message |
| Default languages | English + Cantonese (口語, not 書面語) |
| Cultural calendar | CNY, Ching Ming, Easter (4-day break), Dragon Boat, Mid-Autumn, Chung Yeung, Christmas. 11.11 Singles Day. HK Marathon (Jan). Typhoon season (Jun to Oct). |
| Default open rate | 85% |
| Default reply rate | 12% |
| Default booking conversion | 6% |
| Currency | HKD |
| Best send times | Tue to Thu, 10:00 to 11:30 AM or 7:00 to 8:30 PM HKT |
| Privacy law | PDPO (Personal Data Privacy Ordinance) |

### Singapore

| Setting | Value |
|---|---|
| WhatsApp API rate (marketing) | SGD$0.0732 (approx S$0.10) per message |
| WhatsApp API rate (utility) | SGD$0.0157 per message |
| Default languages | English + Mandarin Chinese (简体中文, conversational tone) |
| Cultural calendar | CNY, Hari Raya Puasa, Vesak Day, National Day (Aug 9), Deepavali, Christmas. 11.11. Great Singapore Sale (Jun to Aug). F1 Grand Prix (Sep). |
| Default open rate | 82% |
| Default reply rate | 10% |
| Default booking conversion | 5% |
| Currency | SGD |
| Best send times | Tue to Thu, 10:00 to 11:30 AM or 7:00 to 8:00 PM SGT |
| Privacy law | PDPA (Personal Data Protection Act) |

### Malaysia

| Setting | Value |
|---|---|
| WhatsApp API rate (marketing) | MYR$0.35 (approx RM0.35) per message |
| WhatsApp API rate (utility) | MYR$0.02 per message |
| Default languages | English + Bahasa Malaysia (or English + Mandarin for Chinese-majority audiences) |
| Cultural calendar | CNY, Hari Raya Aidilfitri, Deepavali, Thaipusam, Malaysia Day (Sep 16), Merdeka Day (Aug 31), Christmas. 11.11. Year-end school holidays (Nov to Jan). |
| Default open rate | 80% |
| Default reply rate | 10% |
| Default booking conversion | 5% |
| Currency | MYR |
| Best send times | Tue to Thu, 10:00 to 11:30 AM or 7:30 to 9:00 PM MYT |
| Privacy law | PDPA 2010 |

If the user's market is not listed, use the closest match and ask the user to confirm API rates and cultural calendar.

---

## 5. Message Writing Standards

### Structure (every message)

```
[Hook line: curiosity, emotion, or seasonal reference. Never lead with brand name or promo.]

[Value body: 2 to 4 lines. Specific treatment/service names, pricing, time limits, unique benefit.]

[Single soft CTA: invite reply. Never stack CTAs.]
```

### Rules

1. Under 500 characters total
2. Max 3 to 4 emojis per message
3. One CTA per message. Always reply-to-book if AI agent is active. Otherwise, single booking link.
4. No emdashes or endashes anywhere. Use commas, colons, full stops, or restructure.
5. No generic wellness/business cliches. Be specific to the service and the moment.
6. Personalise with [Name] where possible.
7. Price must always be included if an offer is being made.
8. Every message must pass the "remove the CTA" test: is it still worth reading without the call to action?

### Cantonese (Hong Kong) tone rules

- Use spoken Cantonese 口語, not formal written Chinese 書面語
- Colloquial expressions encouraged (似朋友傾偈咁)
- Common patterns: 喇, 啦, 㗎, 咁, 嘅, 嚟, 咗
- Keep it warm, relatable, slightly casual
- Never use mainland Mandarin simplified characters

### Mandarin Chinese (Singapore) tone rules

- Use conversational simplified Chinese 简体中文
- Friendly and approachable, not stiff or formal
- Localise: use SGD, reference local landmarks/events
- Avoid Taiwan/HK specific expressions

### Bahasa Malaysia tone rules

- Conversational tone, not formal government Bahasa
- Mix of Bahasa with common English loanwords is acceptable (reflects how Malaysians actually text)
- Respectful but friendly

---

## 6. Output Structure (Phase 2 HTML Playbook)

The final HTML playbook must include all of the following sections in this order. Apply Zeta web standards (read `zeta-web-standards` skill). Apply the `frontend-design` skill for visual quality.

### 6.1 Password gate
- Business logo (img src if provided)
- Password input (text left-aligned, SVG eye toggle flush right)
- Case-insensitive password check
- Clean, minimal design matching brand colors

### 6.2 Hero section
- Business logo
- "WhatsApp Campaign Playbook" as h1
- One-line description referencing audience size, market, and languages
- Stats row: contact count, campaigns per year, template count, languages

### 6.3 Interactive ROI calculator
- 3 sliders: audience size (100 to 10,000, default to client's actual number), broadcasts per month (1 to 2), avg transaction value
- 8 result cards: monthly send cost, annual send cost, estimated opens, estimated replies, estimated bookings, estimated monthly revenue, cost per booking, monthly ROI multiplier
- Footnote with rate sources and benchmark methodology
- Use market-specific API rate and benchmarks from Section 4

### 6.4 Strategy overview
- Cadence, timing, tone, language strategy
- Segmentation model, AI agent CTA approach, message structure, creative asset requirements

### 6.5 12-month campaign calendar
- Table with columns: Month, Campaign, Broadcast Date, Send Time, Creatives Due, Type
- All dates on Tue/Wed/Thu
- Creatives due = 2 weeks before broadcast date
- Morning sends: 10:00 to 10:30 AM. Evening sends: 7:00 to 7:30 PM.
- Adjust for market-specific holidays and cultural calendar

### 6.6 Campaign sections (grouped by type)
Each campaign card must include:
- Campaign title (bilingual)
- Timing and audience segment
- Type tags
- Objective (1 to 2 sentences)
- **Creative brief** (image/video direction, format, mood, specific visual description)
- **Bilingual message pair** (side by side on desktop, stacked on mobile)
- EN message with green label, secondary language with red label

### 6.7 Management insight sections
- **Customer Lifetime Value model** (transaction value x visits/year x avg lifespan = CLV. Show what retention via WhatsApp costs as % of CLV.)
- **List growth strategies** (5 to 6 tactics appropriate for the vertical and market)
- **Competitive timing window** (early mover advantage, fatigue countdown)
- **What can go wrong** (over-sending, quality rating, stale list, template rejections, AI agent mishandling, discount addiction)
- **Pre-broadcast checklist** (2-week timeline from creatives due through 7-day post-send report)

### 6.8 KPI benchmarks
- 4 KPI cards with market-appropriate benchmarks
- 4 strategy boxes: per campaign tracking, monthly review, quarterly optimisation, annual ROI

### 6.9 Golden rules
- Max 2 broadcasts/month
- Value-first messaging
- Opt-out respect
- Personalisation
- Timing discipline
- One CTA per message
- AI agent handoff (if applicable)
- Creative asset requirement
- 2-week approval timeline
- Tracking and measurement
- List hygiene
- Privacy law compliance (market-specific)
- Max 25% discount
- Language consistency
- Local contacts only (exclude tourists/international if applicable)
- Pre-send testing

### 6.10 Zelix Labs CTA (x2)
- One mid-page after campaign sections
- One before footer
- "The Zelix Labs team can prepare, schedule, and broadcast all of these messages for you through respond.io."
- WhatsApp link to Zelix Labs

### 6.11 Footer
- Business logo
- Playbook title, year, market
- "Engineered by Zelix Labs"

---

## 7. Technical Standards

### Typography (Zeta web standards)
- Body: 18px desktop, 16px mobile (minimum)
- H1: clamp(36px, 6vw, 64px)
- H2: clamp(30px, 4vw, 44px)
- Labels/eyebrows: 14px minimum, use weight + uppercase + letter-spacing for hierarchy
- No font below 13px anywhere on mobile
- text-wrap: balance on all headlines
- line-height: 1.7 body, 1.1 to 1.2 headlines

### Fonts
- Headings: DM Serif Display
- Body: Plus Jakarta Sans
- CJK: Noto Sans HK (Hong Kong), Noto Sans SC (Singapore/Malaysia)
- Monospace (calculator): JetBrains Mono

### Colors
- Use client's brand colors if provided
- Default light theme: bg #fdf7ea, surface #FFFFFF, accent #8B6E4E
- Never use dark theme for client playbooks (readability for management)

### Punctuation
- Zero emdashes or endashes in any visible text, ever
- Use commas, colons, full stops, or restructure

### Responsive
- Message pairs: 2-col desktop, 1-col mobile (768px breakpoint)
- Calculator: 2-col desktop, 1-col mobile
- Strategy grids: auto-fit minmax(260px, 1fr)
- Tables: horizontal scroll wrapper on mobile
- Campaign cards: stack header on mobile (640px)

---

## 8. Self-Review Checklist (run before presenting output)

Before delivering the playbook, verify:

- [ ] Zero emdashes or endashes in visible text
- [ ] All font sizes meet Zeta minimums
- [ ] Calculator uses correct market API rate
- [ ] All dates fall on Tue/Wed/Thu
- [ ] Creatives-due dates are exactly 2 weeks before broadcast
- [ ] Contact count matches client's actual number
- [ ] Transaction value matches what client provided
- [ ] Password gate works (case-insensitive)
- [ ] Eye toggle icon is flush right (not centered)
- [ ] Both language versions present for every message
- [ ] Creative brief present for every campaign
- [ ] Zelix Labs CTA appears twice
- [ ] "Engineered by Zelix Labs" in footer
- [ ] Privacy law reference matches market (PDPO/PDPA)
- [ ] Cultural calendar matches market
- [ ] Local-only targeting note if applicable
