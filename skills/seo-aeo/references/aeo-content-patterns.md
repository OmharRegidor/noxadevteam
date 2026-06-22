# AEO Content Patterns

Patterns and templates for structuring landing page content so AI search engines (Google AI Overviews, Perplexity, ChatGPT search, Bing Copilot) can extract, summarise, and cite the page.

## Table of Contents

1. [How AI Search Engines Extract Content](#1-how-ai-search-engines-extract)
2. [The Answer Block Pattern](#2-the-answer-block-pattern)
3. [FAQ Section Patterns](#3-faq-section-patterns)
4. [Service Section Patterns](#4-service-section-patterns)
5. [Credibility Signals](#5-credibility-signals)
6. [Templates by Vertical](#6-templates-by-vertical)

---

## 1. How AI Search Engines Extract

Understanding what AI engines look for helps structure content correctly:

**Google AI Overviews** prioritises:
- Direct answers within the first 2 sentences under a heading
- FAQ sections with structured data
- Pages with strong E-E-A-T signals (Experience, Expertise, Authoritativeness, Trustworthiness)
- Specific numbers and data points over vague claims

**Perplexity** prioritises:
- Concise, factual paragraphs that answer one question per block
- Pages with clear heading hierarchy that maps to search intent
- Content with dates, prices, and quantifiable details
- Clean HTML structure (semantic tags, proper heading hierarchy)

**ChatGPT search** prioritises:
- Well-structured pages with clear topic sentences
- Content that reads naturally (not keyword-stuffed)
- Multiple related pieces of information on the same page (topical depth)
- Pages that other high-authority pages link to

**Common across all AI engines:**
- Short, direct answers beat long marketing paragraphs
- Structured data (JSON-LD) acts as a confidence signal
- Question-format headings match user queries better
- Specific > vague in every case

---

## 2. The Answer Block Pattern

An "answer block" is a 2-4 sentence paragraph that directly answers the implied question of its section heading. It should be the FIRST paragraph after every `<h2>` on the page.

### Structure

```
[h2: Question-format or topic heading]
[Answer block: 2-4 sentences. Start with the direct answer. Add one specific detail. Add one supporting fact or number.]
[Rest of section: Marketing copy, visuals, CTAs etc.]
```

### Good Answer Blocks

**Pricing question:**
```html
<h2>How Much Does Ceramic Coating Cost in Singapore?</h2>
<p>Ceramic coating in Singapore typically costs between $800 and $2,500 depending on the vehicle size and coating tier. A single-layer coating for a sedan starts from $800, while a multi-layer graphene coating for an SUV can reach $2,500. The coating lasts 3-5 years and includes a complimentary inspection at 12 months.</p>
```

**Process question:**
```html
<h2>What Happens During a Dental Implant Procedure?</h2>
<p>A dental implant procedure involves placing a titanium post into the jawbone to replace a missing tooth root. The procedure takes 1-2 hours under local anaesthesia, and most patients return to normal activities the next day. The implant integrates with the bone over 3-6 months before the permanent crown is fitted.</p>
```

**Comparison question:**
```html
<h2>What Is the Difference Between Botox and Fillers?</h2>
<p>Botox relaxes muscles to reduce wrinkles caused by facial movement, while dermal fillers add volume to areas that have lost fullness. Botox is best for forehead lines, crow's feet, and frown lines. Fillers are used for lips, cheeks, and nasolabial folds. Botox results last 3-4 months, while fillers last 6-18 months depending on the product.</p>
```

### Bad Answer Blocks (Do Not Use)

```html
<!-- BAD: Marketing fluff, no answer -->
<h2>Our Premium Ceramic Coating</h2>
<p>At Elite Detail, we pride ourselves on delivering exceptional results. Our team of passionate professionals uses only the finest products to ensure your vehicle receives the care it deserves.</p>

<!-- BAD: Too vague, no specifics -->
<h2>How Much Does It Cost?</h2>
<p>Our pricing is competitive and varies depending on your needs. Contact us for a personalised quote.</p>
```

---

## 3. FAQ Section Patterns

FAQ sections are the single highest-value AEO asset on a landing page. They need to be done right.

### HTML Structure

Use accordion-style markup with content visible in the DOM:

```html
<section id="faq" aria-label="Frequently Asked Questions">
  <h2>Frequently Asked Questions</h2>

  <details class="faq-item" open>
    <summary>
      <h3>How long does a full car detail take?</h3>
    </summary>
    <div class="faq-answer">
      <p>A comprehensive full car detail typically takes 6-8 hours for a sedan and 8-10 hours for an SUV or MPV. This includes exterior wash and decontamination, paint correction if needed, interior deep cleaning, and final protection application. We recommend dropping your car off in the morning for same-day collection.</p>
    </div>
  </details>

  <details class="faq-item">
    <summary>
      <h3>Do I need to prepare my car before a detail?</h3>
    </summary>
    <div class="faq-answer">
      <p>Remove all personal belongings and valuables before your appointment. Empty the boot and glove compartment so our team can clean every surface. There is no need to wash the car beforehand as our process starts with a thorough pre-wash and decontamination stage.</p>
    </div>
  </details>
</section>
```

**Why `<details>` and `<summary>`?**
- Content is in the DOM at page load (crawlable by all engines)
- Native HTML accordion behaviour (no JS dependency)
- Screen reader accessible by default
- Can be styled with CSS and enhanced with animated-components skill

**Critical:** Do NOT use JavaScript-only accordions where content is injected into the DOM on click. Googlebot and AI crawlers may not execute JS.

### FAQ Answer Guidelines

Each answer should:
1. **Start with the direct answer** in the first sentence
2. **Add one specific detail** (number, timeframe, price, method)
3. **Add one supporting or contextual sentence** (what to expect, what happens next)
4. Be **3-5 sentences long** (shorter answers get ignored by AI engines; longer ones get truncated)
5. Not repeat the question in the answer

### FAQ Question Selection

Choose questions that match actual search queries. Priority order:

1. **"How much" / pricing questions** — highest search volume for services
2. **"How long" / duration questions** — second highest for services
3. **"What is the difference between" / comparison questions** — high value for AEO
4. **"Is it safe / worth it" / trust questions** — build confidence
5. **"What to expect" / process questions** — reduce friction
6. **"Do I need" / qualification questions** — address hesitation

Avoid questions nobody actually searches for:
- "Why choose [Business Name]?" (nobody searches this)
- "What makes you different?" (too self-referential)
- "Can I trust you?" (awkward and defensive)

---

## 4. Service Section Patterns

Each service section should be structured for both human readers and AI extraction.

### Service Section Template

```html
<section id="[service-slug]" aria-label="[Service Name]">
  <!-- Eyebrow / label -->
  <span class="eyebrow">[SERVICE CATEGORY]</span>

  <!-- Question-format heading -->
  <h2>What Is [Service Name] and Who Is It For?</h2>

  <!-- Answer block (AEO target) -->
  <p>[Service Name] is [1-sentence definition]. It is best suited for [target audience or use case]. [One key differentiator or outcome with a specific number].</p>

  <!-- Service details (for human readers) -->
  <div class="service-details">
    <h3>What's Included</h3>
    <p>[Description of what the service includes, with specific deliverables]</p>

    <h3>Pricing</h3>
    <p>[Service Name] starts from $[PRICE] for [base offering]. [Premium tier description] is available from $[PRICE]. All packages include [key inclusion].</p>

    <h3>How Long Does [Service Name] Take?</h3>
    <p>[Duration answer]. [What the client can expect during the process].</p>
  </div>

  <!-- CTA -->
  <a href="#contact" class="cta-button">Book [Service Name]</a>
</section>
```

### Pricing Content Rules

For AEO, pricing content must be:
- Specific (exact numbers or clear ranges, not "competitive pricing")
- Formatted as text (not only in images or JavaScript counters)
- Associated with a service name and description
- Present in both the visible HTML and the Service schema

```html
<!-- GOOD: Specific, crawlable -->
<p>In-clinic teeth whitening starts from $499 per session. Take-home whitening kits are available from $299 and include custom-fitted trays and professional-grade whitening gel for 14 days of treatment.</p>

<!-- BAD: Vague, AI engines skip this -->
<p>We offer competitive prices. Contact us for a quote.</p>
```

---

## 5. Credibility Signals

AI engines prioritise authoritative content. These signals boost the page's chances of being cited:

### Practitioner Credentials
```html
<div class="practitioner">
  <h3>Dr. Sarah Chen</h3>
  <p>BDS (NUS), MFDS (Edinburgh). 14 years of clinical experience. Advanced certification in cosmetic dentistry from the American Academy of Cosmetic Dentistry. Over 2,400 Invisalign cases completed.</p>
</div>
```

### Business Credentials
```html
<div class="credentials">
  <p>Established in 2012. Over 8,500 patients treated. Rated 4.9/5 across 127 Google reviews. Accredited by the Singapore Dental Council.</p>
</div>
```

### Social Proof with Numbers
```html
<!-- GOOD: Specific -->
<p>Trusted by over 3,200 vehicle owners since 2016. 4.8/5 rating across 89 Google reviews.</p>

<!-- BAD: Vague -->
<p>Trusted by many satisfied customers.</p>
```

### Rules for Credibility Content
- Always use real numbers (do not fabricate)
- Include the source or basis for claims ("89 Google reviews", "since 2016")
- Practitioner bios should include: qualification, institution, years of experience, and one specific achievement
- Place credibility signals near the top of the page (in or after the hero) and in the about/team section
- Mirror these numbers in the JSON-LD schema (`aggregateRating`, `foundingDate`, etc.)

---

## 6. Templates by Vertical

### Dental / Medical

**Key search queries to target:**
- "How much does [treatment] cost in [city]?"
- "Is [treatment] safe?"
- "How long does [treatment] take?"
- "[Treatment] vs [alternative]"
- "Best dentist/clinic in [area]"

**Summary block:**
```html
<p>[Clinic Name] is a [specialty] dental clinic in [area], Singapore. Led by [Dr Name] ([key credential]), we specialise in [2-3 treatments]. Since [year], we have completed over [number] treatments with a [rating]/5 patient satisfaction rating.</p>
```

**Must-have FAQ questions:**
1. How much does [primary treatment] cost in Singapore?
2. Is [primary treatment] painful?
3. How long does [primary treatment] take?
4. How do I know if I need [primary treatment]?
5. What is the difference between [treatment A] and [treatment B]?

---

### Automotive / Detailing

**Key search queries to target:**
- "How much does [service] cost in Singapore?"
- "How long does [coating/film] last?"
- "[Product A] vs [Product B]"
- "Best car detailing in [area]"
- "Is [service] worth it?"

**Summary block:**
```html
<p>[Business Name] is a specialist [car detailing / PPF / ceramic coating] studio in [area], Singapore. We have protected over [number] vehicles since [year] using [brand names]. Our team of [number] certified installers delivers [key outcome].</p>
```

**Must-have FAQ questions:**
1. How much does [primary service] cost?
2. How long does [primary product] last?
3. What is the difference between [Product A] and [Product B]?
4. How long does the installation take?
5. Do I need to maintain [product] after installation?

---

### Beauty / Aesthetics / Medspa

**Key search queries to target:**
- "[Treatment] price Singapore"
- "Is [treatment] safe?"
- "[Treatment] results how long"
- "[Treatment A] vs [Treatment B]"
- "Best [treatment] clinic [area]"

**Summary block:**
```html
<p>[Clinic Name] is a [medical aesthetics / beauty] clinic in [area], Singapore. Specialising in [2-3 treatments], our team is led by [practitioner name] with [credential]. We have performed over [number] treatments since [year].</p>
```

**Must-have FAQ questions:**
1. How much does [treatment] cost in Singapore?
2. Is [treatment] safe? Are there side effects?
3. How many sessions do I need?
4. How long do results last?
5. What is the difference between [treatment A] and [treatment B]?

---

### Home Services / Renovation

**Key search queries to target:**
- "[Service] cost Singapore HDB/condo"
- "How long does [renovation type] take?"
- "What to look for in a [contractor type]"
- "[Material A] vs [Material B]"
- "Best [service] company Singapore"

**Summary block:**
```html
<p>[Business Name] is a [specialty] renovation firm based in Singapore. Since [year], we have completed over [number] residential projects across HDB, condo, and landed properties. Our in-house team of [number] handles [key capabilities] from design to handover.</p>
```

---

### F&B / Restaurant

**Key search queries to target:**
- "[Cuisine] restaurant [area]"
- "[Restaurant name] menu / prices"
- "Best [cuisine] in [area]"
- "[Restaurant name] reservation"

**Summary block:**
```html
<p>[Restaurant Name] serves [cuisine type] in [area], Singapore. [One sentence about concept or story]. Open [days] for [meal types], with [seating capacity] seats and private dining available for up to [number] guests.</p>
```

---

### Fitness / Gym

**Key search queries to target:**
- "Gym membership [area] price"
- "Best [fitness type] in Singapore"
- "[Fitness type] classes near me"
- "[Gym name] review"

**Summary block:**
```html
<p>[Gym/Studio Name] is a [type] fitness studio in [area], Singapore. We offer [2-3 class types/services] for [target audience]. Since [year], over [number] members have trained with our team of [number] certified coaches.</p>
```

---

## Content Structure Checklist

Before delivering, verify each landing page has:

- [ ] Summary block within the first 2 sections (after hero)
- [ ] Answer-ready first paragraph under every `<h2>`
- [ ] At least 5 FAQ questions phrased as actual search queries
- [ ] FAQ answers that are 3-5 sentences with specific details
- [ ] Pricing mentioned in text (not only images or JS)
- [ ] At least 3 specific numbers (years, count, rating, price)
- [ ] Practitioner or business credentials with verifiable details
- [ ] Question-format headings on FAQ and key service sections
- [ ] No vague claims without supporting specifics
- [ ] Key industry terms defined in plain language
