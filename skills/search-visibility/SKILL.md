---
name: search-visibility
description: This skill should be used whenever the team builds or changes a public website or public page (landing page, marketing site, blog, shop, service pages), so it can be found on Google and Bing (SEO), chosen as the direct answer (AEO), and cited by AI assistants such as ChatGPT, Perplexity, Claude, Gemini and Copilot (GEO). Bryl plans it, Jazelei and Omhar build it, Franco checks it before launch. Not for pages behind a login. Triggers on 'SEO', 'AEO', 'GEO', 'rank on Google', 'show up in ChatGPT', 'AI search', 'AI Overviews', 'sitemap', 'robots.txt', 'meta tags', 'structured data', 'schema markup', 'canonical', 'indexing', 'get cited by AI'.
---

# Search Visibility: SEO, AEO and GEO

One standard for being found three ways: in search results (SEO), as the direct answer (AEO),
and in AI assistants' answers (GEO). Every rule was checked on 9 October 2026 against Google
Search Central, the Bing Webmaster Guidelines, the AI vendors' own crawler docs, and published
studies. Sources are listed at the end.

**The main finding: the three overlap.** Google says AI Overviews and AI Mode use the normal
search index, with no special markup or file. Most AI crawlers cannot run JavaScript. So a page
that is server-rendered, crawlable, clearly structured and full of real facts wins all three.

## Who does what

| Agent | Job |
|---|---|
| **Bryl** | Grill: the searches and questions that should find the site, the city or area, the business details, and the AI-training choice. Plan: a `## Search visibility` section |
| **Jazelei** | Builds sections 1, 2 and 4 into the pages |
| **Omhar** | Builds the server side: status codes, redirects, sitemap, robots.txt, IndexNow |
| **Franco** | Runs the search check (section 6) before launch; the verify loop fixes what fails |

**Scope:** every public page. Pages behind a login, admin areas, staging and preview domains
get `noindex` and stay out of the sitemap. On Zelix builds, the `seo-aeo` and `geo` skills also
apply; where they disagree with this file, this file wins (it is newer).

## 1. The base (SEO)

1. **Server-render every page's content.** The text, links, `<title>`, meta robots and canonical
   must be in the HTML the server sends (SSR, SSG or server components). Never ship a public page
   as client-only. Google: SSR is "still a great idea" because "not all bots can run JavaScript".
   GPTBot, ClaudeBot and PerplexityBot do not run JavaScript at all.
2. **No stray `noindex`.** Never in the starting HTML of a page meant to be indexed, never
   switched by JavaScript, never left over from staging. Google obeys robots meta tags even
   inside `<body>`, so check components too. Same for `Disallow: /` in robots.txt.
3. **One canonical per page:** absolute, pointing to itself, in the server HTML. Never point
   every page to the home page.
4. **robots.txt controls crawling only.** Never block CSS, JS or framework folders (`/_next/`,
   `/static/`). Add a `Sitemap:` line. The AI bots are in section 3.
5. **Sitemap:** only canonical, indexable URLs that return 200; absolute URLs; a true `lastmod`.
   Google ignores `priority` and `changefreq`.
6. **Real status codes.** A missing page returns 404 or 410, never a 200 "not found" page. A
   permanent move is a server-side 301 or 308; a temporary one 302 or 307.
7. **Titles and descriptions:** unique on every page, describe the page, brand at the start or
   end, title in line with the H1. There is no fixed length rule; Google trims to fit.
8. **Headings:** one visible H1, then H2 to H6 in order, in semantic HTML.
9. **URLs:** lowercase, hyphenated, descriptive, few parameters. History API routing, never `#`.
10. **Links:** real `<a href>` with descriptive text. Every important page is linked from somewhere.
11. **Images:** `<img>` (not CSS backgrounds) with alt text, a descriptive file name, width and
    height, `srcset`, WebP or AVIF. Never lazy-load the largest image at the top (the LCP image).
12. **Sharing tags:** `og:title`, `og:description`, `og:image` at 1200 by 630, `twitter:card`.
    Not a ranking factor, but Google uses `og:image` and `og:title` as inputs.
13. **Core Web Vitals,** real users, 75th percentile: LCP 2.5 s or less, INP 200 ms or less, CLS
    0.1 or less. They count, but relevance counts more.
14. **HTTPS everywhere,** with HTTP sent to HTTPS by a 301. The same content, metadata and
    structured data on phone and desktop (Google crawls as a phone).
15. **Each HTML, JS and CSS file under 2 MB.** Googlebot reads only the first 2 MB. Watch large
    inline JSON payloads.
16. **More than one language:** `hreflang` on every version, linking both ways, plus `x-default`,
    with absolute URLs.

## 2. Structured data (JSON-LD)

It must match what is visible on the page. Check it with Google's Rich Results Test.

- **Organization** on the home or about page: name, url, logo (112 px or larger), sameAs,
  contactPoint. Or the most specific **LocalBusiness** subtype: name, address, telephone, geo,
  openingHoursSpecification.
- **WebSite** (for the site name) and **BreadcrumbList**.
- **Article:** headline, image, datePublished, dateModified, author with name and url.
- **Product:** name, plus offers, review or aggregateRating.
- **Reviews:** no star markup on a business's own reviews of itself; no fake or undisclosed
  paid reviews.
- **Facts go in the visible text too.** AI fetchers have missed facts that were only in JSON-LD.
- **Do not add these for a rich result; Google no longer shows them:** FAQPage (ended 7 May
  2026), HowTo (2023), sitelinks search box (2024), and several types removed in 2025 and 2026.
  The markup does no harm, but it earns nothing. Adding schema did not raise AI citations in a
  1,885-page study.

## 3. AI crawlers (GEO)

Two kinds of bot. Search bots decide whether AI assistants can find and cite the site. Training
bots only feed model training; blocking them does not hide the site from AI search.

| Bot | Used for | Default |
|---|---|---|
| OAI-SearchBot, ChatGPT-User | ChatGPT search | **Allow** |
| Claude-SearchBot, Claude-User | Claude search | **Allow** |
| PerplexityBot, Perplexity-User | Perplexity | **Allow** |
| Googlebot | Google, AI Overviews, AI Mode | **Allow** |
| Bingbot | Bing, Copilot, part of ChatGPT search | **Allow** |
| Applebot | Apple search | **Allow** |
| GPTBot, ClaudeBot, Google-Extended, Applebot-Extended, CCBot | Model training (Google-Extended also feeds Gemini app answers) | **The client decides** in the grill. Recommended: allow, since blocking does not help search |

```
# robots.txt: search bots allowed; training bots per the client's choice
User-agent: *
Allow: /

# To block training only, add per bot:
# User-agent: GPTBot
# Disallow: /

Sitemap: https://example.com/sitemap.xml
```

- **Check the CDN and firewall too,** not only robots.txt. Since 15 September 2026, new
  Cloudflare zones block some AI bots by default.
- **No snippet blocks on pages meant to be answers:** no `nosnippet`, low `max-snippet`,
  `noarchive` or `nocache`. Google uses `nosnippet` to keep a page out of AI Overviews and AI
  Mode; Bing's `noarchive` keeps it out of Copilot. Use `data-nosnippet` only on text that must
  never be quoted.

## 4. Content that gets chosen and cited (AEO and GEO)

Jazelei builds the structure. The words come from the client and the brief; never invent facts,
numbers, quotes or reviews (the Truth Gate in `ui-ux-psychology`).

1. **Answer first.** Each section opens with a 1 to 2 sentence answer that makes sense on its
   own and names its subject (never "as noted above"). For a definition, 40 to 60 words or a
   short list right under the heading.
2. **One topic per page,** with the key facts near the top.
3. **Specific headings,** often the user's own question.
4. **Real lists and tables:** `<ol>` for steps, `<ul>` for sets, `<table>` for comparisons.
   Answers live in HTML text, never only in images, PDFs or canvas.
5. **Visible on load.** Key answers are not hidden in tabs or accordions.
6. **Facts that can be checked:** numbers with their source, quotes, references. In the GEO
   study (KDD 2024), quotes raised visibility 42.6%, statistics 32.8%, citing sources 27.7%;
   keyword stuffing lowered it 8.7%.
7. **Original content:** the client's own data, first-hand experience, named authors with a
   short bio.
8. **A real "Updated" date,** plus datePublished and dateModified. Change the facts, not only the
   date. In one study, pages AI cited were about 26% newer than pages in normal results.
9. **One business identity:** the same name, address and phone in the footer, the structured
   data, Google Business Profile and Bing Places.
10. **Cover the follow-up questions,** on the page or on linked pages. AI searches run related
    queries in parallel.
11. **Never:** hidden text, text written only for AI, hidden instructions to AI models, keyword
    stuffing, doorway or city-swap pages, mass AI pages without human review, fake reviews or
    mentions. Google and Bing treat all of these as spam.

## 5. After launch (Bryl tells the user; this is not code)

- Submit the sitemap in Google Search Console and Bing Webmaster Tools. Omhar wires an IndexNow
  ping on every publish or update (reaches Bing and Copilot; Google does not use it).
- Local business: complete the Google Business Profile and Bing Places, and ask for reviews.
- Shops: product feeds to Google Merchant Center and to ChatGPT (chatgpt.com/merchants).
- Earn mentions on other sites: press, reviews, comparisons, YouTube, Reddit. Brand mentions
  correlated 0.664 with AI Overview visibility, against 0.218 for backlinks.
- Measure: Search Console (Performance, and the generative AI report), Bing Webmaster Tools
  (AI Performance), GA4's AI Assistant channel, and `utm_source=chatgpt.com`. AI "rank" tools are
  unreliable: answers change from run to run.

## 6. Franco's search check (before launch)

Run against the production build or the running app, for every public route:

1. `curl -sL <url>` (no JavaScript): the page's main text, one `<title>`, one `<h1>`, a meta
   description, an absolute self `canonical`, and no `noindex`.
2. `curl -sI <url>`: status 200, and no `X-Robots-Tag: noindex`.
3. A made-up URL returns 404, not 200.
4. `/robots.txt`: no `Disallow: /`, CSS and JS not blocked, the search bots in section 3
   allowed, a `Sitemap:` line.
5. `/sitemap.xml` parses; every URL in it returns 200 and is its own canonical.
6. Every JSON-LD block parses as JSON, its types match the plan, and its facts also appear on
   the page.
7. Titles and descriptions are unique across pages.
8. Sharing tags are present, and `og:image` loads.
9. Lighthouse, when available, for the SEO score and lab Core Web Vitals.

Each failure is a finding: Jazelei for the page, head and structure; Omhar for status codes,
redirects, sitemap and robots.txt. Fix and check again, up to 3 rounds (inside the pipelines,
the verify loop does this).

## 7. Framework notes

- **Next.js (App Router):** `export const metadata` or `generateMetadata` (title, description,
  `alternates.canonical`, `openGraph`, `robots`), with `metadataBase` set so URLs are absolute.
  `app/sitemap.ts` and `app/robots.ts`. JSON-LD as a `<script type="application/ld+json">` in a
  server component. Keep content in server components.
- **Plain HTML:** everything in `<head>`; `robots.txt` and `sitemap.xml` as static files.
- **Single-page apps (Vite React and similar):** prerender or statically generate every public
  page. A client-only public page is invisible to most AI bots.

## Myths: do not do these

- `llms.txt` for visibility. Google does not use it, and no AI system was found to read it.
- FAQ or HowTo markup for rich results; "special AI schema"; Markdown copies of pages for bots
  (a cloaking risk); chopping pages into small chunks for AI.
- Fixed title and description lengths; meta keywords; sitemap `priority` and `changefreq`.
- Blocking Google-Extended to leave AI Overviews. It is the wrong control; use `nosnippet` or the
  Search Console setting.
- Dynamic rendering as the fix for a JavaScript site. Google calls it a deprecated workaround.
- "Rank first and AI will cite you." Only about 38% of AI Overview citations rank in the top 10.

## Sources

- Google Search Central: developers.google.com/search/docs (JavaScript SEO basics, robots meta
  tag, canonical, sitemaps, title links, snippets, structured data gallery and policies, AI
  features, AI optimization guide, spam policies) and developers.google.com/search/updates
- Bing Webmaster Guidelines (revised 27 February 2026) and the Bing AI Performance post
  (10 February 2026); indexnow.org
- Crawler docs: developers.openai.com/api/docs/bots; support.claude.com/en/articles/8896518;
  docs.perplexity.ai/guides/bots; Google common crawlers; support.apple.com/en-us/119829
- Studies: Aggarwal et al., "GEO: Generative Engine Optimization", KDD 2024
  (arxiv.org/abs/2311.09735); Vercel and MERJ on AI crawlers (December 2024); Ahrefs on schema
  and AI citations (May 2026), on fresh content (July 2025), on AI Overview citations (March
  2026) and on brand mentions; web.dev Core Web Vitals
