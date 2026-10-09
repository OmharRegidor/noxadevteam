---
name: geo
description: Zelix-only skill used by the /noxadevteam:zelix workflow for Zelix client builds; do not auto-apply to general noxadevteam /noxa-build or non-Zelix projects. Implements Generative Engine Optimization (GEO) for all website and landing page builds. Makes pages citable by AI search engines (Google AI Overviews, ChatGPT, Perplexity, Claude, Gemini). Use this skill when building any client website or landing page. Applies quick answer blocks, answer-ready paragraphs, question-format headings, definition blocks, entity stacking, content freshness signals, AI crawler accessibility, passage-level optimization, and citation block patterns. Works alongside seo-aeo (which handles traditional SEO, schema, social meta). This skill adds the AI-specific content and technical layer. Triggers on 'GEO', 'generative engine optimization', 'AI search', 'AI visibility', 'AI citations', 'ChatGPT search', 'Perplexity', 'AI Overviews', 'answer engine', 'AEO', 'LLM optimization', 'citation optimization', or when building any client website or landing page even if GEO is not explicitly mentioned.
---
 
# Generative Engine Optimization (GEO)
 
This skill makes every client page citable by AI search engines. It sits on top of traditional SEO (handled by the seo-aeo skill) and adds the content structure, entity signals, and technical patterns that determine whether AI engines extract, cite, and recommend a page.
 
Read this entire file before writing any frontend code.

> **Updated October 2026.** Where this file disagrees with the `search-visibility` skill, that
> skill wins: it was checked against current Google, Bing and AI-vendor docs. In short: FAQ and
> HowTo rich results are gone, `llms.txt` has no effect, and only search bots decide AI-search
> visibility.

 
## Why This Matters
 
AI search engines (Google AI Overviews, ChatGPT, Perplexity, Claude, Gemini, Copilot) now mediate between user questions and business answers. They cite 2-7 sources per response. Pages optimised only for traditional SEO get ranked but not cited. Pages optimised for GEO get cited, which is an implicit AI endorsement no organic listing can match.
 
The Princeton/Georgia Tech research that coined the term found that combining statistics, authoritative citations, and clear writing boosts AI visibility by up to 35.8%. Pages with structured data saw AI extraction improve from 16% to 54% accuracy. 44.2% of all LLM citations come from the first 30% of the text. These numbers define how this skill structures content.
 
## Where This Sits in the Build Pipeline
 
```
Design System Selector > Pattern Reference > HTML Scaffold
  > zeta-web-standards (layout, typography, spacing)
  > seo-aeo (schema, meta, local SEO, OG tags)
  > THIS SKILL (GEO content + technical layer)       < you are here
  > frontend-design (creative layer)
  > animated-components (motion)
  > preloader
  > sticky-footer-bar
  > self-review pass
```
 
## Relationship to seo-aeo
 
seo-aeo handles schema selection, JSON-LD implementation, OG/social meta, heading hierarchy, image SEO, local SEO NAP consistency, and the basic AEO content rules (Section 4). This skill extends seo-aeo Section 4 significantly and adds new requirements that seo-aeo does not cover. If there is a conflict on content structure, this skill wins.
 
What seo-aeo already handles (do not duplicate):
- Schema type selection by vertical
- JSON-LD implementation and @graph combining
- OG and Twitter meta tags
- NAP consistency rules
- Heading hierarchy and image alt text
- Canonical URLs, robots, favicon
What this skill adds:
- Quick Answer block (first 200 words)
- Answer-ready paragraph rules (expanded)
- Question-format heading strategy
- Definition blocks for technical terms
- Entity and authority stacking
- Content freshness signals
- AI crawler accessibility
- Citation block patterns
- Fan-out query coverage
- Passage-level optimisation
- AI crawler access (robots.txt)
---
 
## 1. Quick Answer Block
 
Every page must have a Quick Answer block within the first 200 words of visible content (after the hero). This is the single highest-value GEO element. 44.2% of AI citations come from the first 30% of a page.
 
### What it contains
3-4 sentences that answer the broadest possible query about the business/service on this page. It must include:
- What the business does (specific service, not vague)
- Where it is (location, area served)
- A key differentiator or credential (years, award, rating, volume)
- A specific number (price starting point, volume served, rating)
### Implementation
Place it immediately after the hero section, before any feature grids or service cards. It can be styled as an intro paragraph, a subtle card, or part of a stats section. The styling does not matter. What matters is that this information is in the HTML, crawlable, and within the first 200 words of the page.
 
```html
<!-- Quick Answer Block -->
<section class="summary-block">
  <div class="container">
    <p>Revol Carz Garage is a European car repair specialist at AMK Autopoint, Singapore. Specialising in BMW, Mercedes-Benz, Audi, and Volkswagen servicing and engine overhauls since 2003, we have completed over 15,000 repairs with a 4.8-star rating from 5,000+ Google reviews. Regular servicing starts from S$180.</p>
  </div>
</section>
```
 
### Rules
- Must be a real HTML paragraph, not hidden in a data attribute or injected via JS
- Must contain the primary keyword naturally (e.g. "car repair singapore")
- Must contain at least one specific number
- Must contain the business location
- No marketing fluff. Every word must be factual and extractable.
- Do NOT style it with tiny text or low opacity to hide it. AI engines will eventually penalise hidden content. Make it visible and useful to human visitors too.
---
 
## 2. Answer-Ready Paragraphs
 
This extends seo-aeo Section 4 Rule 1. Every H2 section must open with a paragraph that directly answers the implied question of that heading.
 
### The pattern
```
[H2 heading — ideally phrased as a question]
[2-3 sentence answer paragraph with specific facts]
[Supporting content, cards, details below]
```
 
### What makes a paragraph answer-ready
1. It directly answers a question a user might ask an AI engine
2. It contains at least one specific number, name, or credential
3. It is self-contained: an AI engine could extract it without needing any other paragraph for context
4. It is 2-4 sentences long (40-80 words). Not 1 sentence. Not a full essay.
### Good vs bad
 
GOOD (answer-ready):
```html
<h2>How Much Does Car Servicing Cost in Singapore?</h2>
<p>Regular car servicing at Revol Carz Garage starts from S$180 for Japanese cars and S$250 for European vehicles. Every service includes an OEM-grade diagnostic scan using Mercedes Xentry and BMW ISTA systems, oil and filter change, fluid top-up, and a full vehicle health check. Most routine services are completed within 2 to 4 hours.</p>
```
 
BAD (marketing fluff):
```html
<h2>Our Services</h2>
<p>At Revol, we believe every car deserves the best care. Our experienced team uses the latest technology to deliver outstanding results for our valued customers.</p>
```
 
### Dual-purpose headings
The H2 can serve both conversion and GEO purposes. Use the pain-led or desire-led headline for the visible text, but ensure the opening paragraph answers the question a user would actually type into an AI engine.
 
```html
<h2>Stop Paying for Guesswork Repairs</h2>
<!-- Conversion headline above, but the paragraph answers "how much does car repair cost" -->
<p>Car repair at Revol Carz Garage starts from S$180 for routine servicing. Every job begins with an OEM-grade diagnostic scan that identifies the exact fault before any work starts. You receive a transparent quote with itemised costs. No work proceeds without your approval.</p>
```
 
---
 
## 3. Question-Format Headings
 
AI engines match user queries to headings. Headings phrased as questions have significantly higher match rates in retrieval-augmented generation (RAG) systems.
 
### Rules
- At least 50% of H2 headings on the page should be phrased as questions or clearly imply a question
- FAQ button/accordion headings must always be full questions
- H3 subheadings within a section can be questions too (covers "fan-out" queries)
### Question heading patterns by section type
 
| Section | Question heading | Non-question alternative (acceptable if paragraph answers the query) |
|---|---|---|
| Services | How much does [service] cost in [location]? | [Pain-led headline] with answer-ready paragraph |
| Process | How does [process] work? | [Outcome headline] with answer-ready paragraph |
| Why us | Why choose [brand] for [service]? | [Credential headline] with answer-ready paragraph |
| FAQ | [Exact user question] | N/A. FAQ must always be questions. |
| Location | Where is [brand] located? | N/A. Should be a question. |
| Reviews | What do customers say about [brand]? | [Social proof headline] acceptable |
 
### Fan-out queries
When a user asks a complex question like "Where should I get my BMW serviced in Singapore?", AI engines break it into sub-queries: "BMW service centre Singapore", "BMW servicing cost", "BMW workshop reviews Singapore". Each H2 or H3 on your page is a potential match for one of these sub-queries. Structure the page so that each major section answers a different sub-query.
 
---
 
## 4. Definition Blocks
 
For any industry-specific term, technical service name, or branded product mentioned on the page, include a 1-2 sentence plain-language definition. These get pulled into AI answer boxes for queries like "what is [term]".
 
### Implementation
Use an H3 heading phrased as "What is [term]?" followed by a concise definition paragraph.
 
```html
<h3>What Is Ceramic Coating?</h3>
<p>Ceramic coating is a liquid polymer applied to a car's exterior that bonds with the paint to create a semi-permanent protective layer. It provides hydrophobic properties, UV protection, and enhanced gloss that lasts 2 to 5 years with proper maintenance.</p>
```
 
### Where to place them
- Within the relevant service section (inline with the content)
- Or collected in a dedicated "Key Terms" or expanded FAQ section
- They can also be the first FAQ items
### Rules
- Keep definitions to 2-3 sentences maximum
- Include at least one specific fact (duration, measurement, comparison)
- Use plain language a non-expert would understand
- Do not keyword-stuff. Write naturally.
---
 
## 5. Entity and Authority Stacking
 
AI engines prefer content with verifiable authority signals. The Princeton research found that including statistics boosts AI visibility by 33.9%, authoritative citations by 30.3%, and expert credentials by 32%.
 
### What to include on every page
 
**Statistics**: Specific numbers that AI engines cannot generate on their own.
- Exact pricing (from S$180, not "affordable")
- Volume (15,000+ cars repaired, not "thousands")
- Ratings (4.8 from 5,000+ Google reviews, not "highly rated")
- Duration (established 2003, not "years of experience")
- Timeframes (2-4 hours for routine service, not "quick turnaround")
**Named entities**: Brand names, model names, system names that anchor the content.
- "Mercedes Xentry diagnostic system" not "advanced diagnostics"
- "BMW N20 timing chain" not "engine parts"
- "ZF 8-speed automatic transmission" not "gearbox"
**Credentials and awards**: Third-party validation.
- "12 consecutive years SGCarMart Star Merchant"
- "Trusted Quality Brand award recipient"
- These belong in both visible content AND schema (knowsAbout, award fields)
**Third-party references**: Mention authoritative sources where relevant.
- "Using OEM-equivalent parts meeting ISO 9001 standards"
- "Following manufacturer-recommended service schedules"
### Rules
- Every page must contain at least 5 specific statistics in the visible content
- Every service description must name at least one specific tool, part, or system
- Awards and credentials should appear in at least two places on the page (hero badge + dedicated section or schema)
- Do NOT fabricate statistics. Every number must be verifiable by the client.
---
 
## 6. Content Freshness Signals
 
AI engines weight recency when selecting sources. Content from 2024 without updates loses citations to 2026 content on the same topic.
 
### Implementation
 
**Copyright year**: Always use the current year.
```html
<footer>© 2026 [Business Name]. All rights reserved.</footer>
```
 
**Schema dateModified**: Add to primary business schema.
```json
"dateModified": "2026-03-21"
```
 
**Visible freshness indicator** (optional but recommended for service pages):
```html
<p class="last-updated">Prices verified March 2026</p>
```
 
### Rules
- Copyright year must always be current
- Schema should include dateModified with a recent date
- Pricing pages benefit from a visible "Prices verified [Month Year]" line
- Do not fake dates. Use the actual build/publish date.
---
 
## 7. AI Crawler Accessibility
 
AI search crawlers (OAI-SearchBot, Claude-SearchBot, PerplexityBot, plus Googlebot and Bingbot) must be able to read the page content.
 
### Rules
 
**Content in the DOM**: All text content must be present in the initial HTML. AI crawlers do not execute JavaScript. FAQ answers must be in the HTML even if visually collapsed by an accordion. Number counters must have the actual numbers in data attributes or noscript fallbacks.
 
**No JS-only content**: If a section's content is loaded via fetch() or injected on click, AI crawlers will never see it.
 
**Schema in the HTML**: JSON-LD must be in the initial page source, not injected by JS.
 
**robots.txt guidance**: allow the search bots, which decide whether AI assistants can find and cite the page: OAI-SearchBot and ChatGPT-User (ChatGPT), Claude-SearchBot and Claude-User (Claude), PerplexityBot (Perplexity), Googlebot (Google, AI Overviews), Bingbot (Bing, Copilot). The training bots (GPTBot, ClaudeBot, Google-Extended, Applebot-Extended, CCBot) only feed model training: allow or block them as the client chooses; blocking them does not hide the site from AI search. Also check the client's CDN or firewall bot settings. Full table: the `search-visibility` skill, section 3.

**No llms.txt.** Google does not use it, and no AI system was found to read it (checked October 2026). Do not add it or recommend it.
 
---
 
## 8. Passage-Level Optimisation
 
AI engines do not evaluate whole pages. They evaluate individual passages (2-4 sentences). Each passage is independently scored for relevance to a query.
 
### Rules
- Every paragraph should be self-contained: extractable and understandable without the paragraphs before or after it
- State the subject explicitly in each paragraph. Do not rely on pronouns referencing earlier content.
  - BAD: "They also offer this service at competitive rates."
  - GOOD: "Revol Carz Garage offers brake system overhauls starting from S$350, including OEM-equivalent pads, disc resurfacing, and brake fluid flush."
- Each paragraph should contain its own authority signal (a number, a credential, a named entity)
- Keep paragraphs to 2-4 sentences (40-80 words). Long paragraphs dilute passage relevance.
---
 
## 9. Citation Block Pattern
 
For key claims on the page, use a citation block structure that AI engines can extract with attribution.
 
### Pattern
```html
<blockquote class="citation-block">
  <p>Regular car servicing at Revol Carz Garage starts from S$180 for Japanese cars and from S$250 for European vehicles. This includes engine oil and filter change, fluid top-up, and a comprehensive diagnostic scan.</p>
  <cite>Revol Carz Garage, Singapore. Prices verified March 2026.</cite>
</blockquote>
```
 
### When to use
- Pricing statements
- Service descriptions with specific details
- Award claims
- Any factual claim you want AI to cite with attribution
This pattern is optional but recommended for pricing sections and key service descriptions. It gives AI engines a clean, attributed block to extract.
 
---
 
## 10. Schema Enhancements for GEO
 
These extend the seo-aeo schema rules with GEO-specific additions.
 
### Triple schema stacking
Schema alone did not raise AI citations in a 2026 study of 1,885 pages, so treat it as an accuracy and identity signal, not a citation boost. The usual stack for a service business page is:
 
**AutoRepair (or vertical-specific) + BreadcrumbList + Service** (FAQPage optional: no rich result since May 2026)
 
The seo-aeo skill already requires these. This skill adds:
 
### Additional schema fields for GEO
 
**contactPoint** (add to primary business schema):
```json
"contactPoint": [
  {
    "@type": "ContactPoint",
    "telephone": "+6565551181",
    "contactType": "customer service",
    "availableLanguage": ["English", "Chinese"],
    "contactOption": "TollFree"
  }
]
```
 
**sameAs** (link to all verified profiles):
```json
"sameAs": [
  "https://www.facebook.com/revolcarz",
  "https://www.instagram.com/revolcarz",
  "https://g.co/kgs/[GBP-ID]"
]
```
 
**areaServed** (be specific, not just country):
```json
"areaServed": [
  { "@type": "Country", "name": "Singapore" },
  { "@type": "AdministrativeArea", "name": "Ang Mo Kio" },
  { "@type": "AdministrativeArea", "name": "Bishan" },
  { "@type": "AdministrativeArea", "name": "Toa Payoh" }
]
```
 
**dateModified**:
```json
"dateModified": "2026-03-21"
```
 
**award** (if applicable):
```json
"award": ["SGCarMart Star Merchant 2024", "Trusted Quality Brand"]
```
 
### Single @graph block
Combine ALL schemas into a single JSON-LD block using @graph. The seo-aeo skill mentions this rule. This skill enforces it. Separate script blocks work but combined @graph is the recommended pattern for AI extraction.
 
---
 
## 11. Local GEO for Service Businesses
 
For businesses serving a geographic area (most of our clients), these additional patterns increase local AI citations.
 
### Location in content
The business location (neighbourhood, area name) must appear in:
- The Quick Answer block
- At least one H2 heading or its answer-ready paragraph
- The meta description
- The schema areaServed field
- At least one image alt text
### Neighbourhood authority content
Include 1-2 sentences that anchor the business to its physical area:
```html
<p>Located at AMK Autopoint, Singapore's largest cluster of automotive workshops, Revol Carz Garage is easily accessible from Ang Mo Kio, Bishan, and Toa Payoh. Free parking is available at the building.</p>
```
 
This helps AI engines answer hyperlocal queries like "car repair near ang mo kio" or "workshop at amk autopoint".
 
### Google Maps link
Include a clickable Google Maps link (not just an embed) in the footer or location section. This reinforces the location signal for AI crawlers that follow links.
 
---
 
## GEO Pre-Delivery Checklist
 
Run this after the seo-aeo checklist. Every item must pass.
 
**Quick Answer block:**
- [ ] Present within first 200 words of visible content (after hero)
- [ ] Contains what the business does, where it is, a differentiator, and a specific number
- [ ] Is a real HTML paragraph, not hidden or JS-injected
- [ ] Contains the primary keyword naturally
**Answer-ready paragraphs:**
- [ ] Every H2 section opens with a 2-4 sentence answer paragraph
- [ ] Each answer paragraph contains at least one specific number or named entity
- [ ] Each answer paragraph is self-contained (extractable without context)
**Question-format headings:**
- [ ] At least 50% of H2s are phrased as questions or clearly imply a searchable query
- [ ] All FAQ headings are full questions matching real user queries
**Definition blocks:**
- [ ] Every technical term or branded product mentioned has a plain-language definition somewhere on the page
**Entity and authority:**
- [ ] Page contains at least 5 specific statistics in visible content
- [ ] Service descriptions name specific tools, parts, or systems
- [ ] Awards/credentials appear in both visible content and schema
**Content freshness:**
- [ ] Copyright year is current
- [ ] Schema includes dateModified
**AI crawler accessibility:**
- [ ] All content is in the initial HTML (no JS-only content)
- [ ] FAQ answers are in the DOM even when visually collapsed
- [ ] JSON-LD schema is in the page source
- [ ] Flag to client: check robots.txt allows AI crawlers
**Passage-level quality:**
- [ ] No paragraph relies on pronouns from a previous paragraph for its meaning
- [ ] Each paragraph contains its own authority signal
- [ ] Paragraphs are 2-4 sentences (40-80 words)
**Schema enhancements:**
- [ ] contactPoint included in primary business schema
- [ ] sameAs links to verified social profiles (if known)
- [ ] areaServed includes specific neighbourhoods, not just country
- [ ] All schemas combined in single @graph JSON-LD block
**Local GEO (for service businesses):**
- [ ] Location appears in Quick Answer, at least one H2 paragraph, meta description, and schema
- [ ] At least one sentence anchors the business to its physical neighbourhood
- [ ] Google Maps link present
If any item fails, fix it before delivery.
