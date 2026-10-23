---
name: rendering-strategy
description: This skill should be used by Bryl when planning and by Jazelei when building any page or route in Next.js or another server-rendering framework, so each page is rendered the cheapest way that keeps its data correct - static, cached, or streamed at request time - with Next.js 16 Cache Components ('use cache', cacheLife, cacheTag, Partial Prerendering, Suspense around request-time data), server components by default and small client islands, no hydration mismatches, data fetched on the server without waterfalls, prefetching, and image, font and bundle loading done right. Triggers on 'SSR', 'SSG', 'ISR', 'static vs dynamic', 'server components', 'use client', 'use cache', 'Cache Components', 'Partial Prerendering', 'PPR', 'streaming', 'Suspense', 'hydration error', 'hydration mismatch', 'waterfall', 'prefetch', 'page loads slow', 'bundle too big'.
---

# Rendering Strategy

How a page is produced decides most of its speed. The fastest page is HTML that already exists
when the user asks for it; the slowest is a blank page waiting for JavaScript to fetch data.

**Who:** Bryl chooses per route in the plan; Jazelei builds it; Franco checks LCP and hydration
(`performance-testing`). Severity: a hydration error, or a public page that renders blank without
JavaScript, is **P1**; a cacheable page rendered on every request, or a fetch waterfall, is P2.

## 1. Choose per route (in the plan)

| Route kind | Strategy |
|---|---|
| Marketing, blog, docs, product pages | static or cached (prerendered), revalidated on a timer or when content changes |
| Pages with some per-user parts (a header with the user's name, a cart) | static shell + the user parts streamed in `<Suspense>` |
| Dashboards and account pages | server-rendered per request, data fetched on the server, slow parts streamed |
| Highly interactive tools (editors, maps, builders) | a server shell, the tool as a client island, loaded with `React.lazy` |

Public pages must render their main content as HTML on the server (`search-visibility`).

## 2. Next.js 16: Cache Components

New App Router apps have Cache Components and Partial Prefetching on by default; existing apps set
`cacheComponents: true` and `partialPrefetching: true` in `next.config.ts`.

- **Cache with `'use cache'`** at the top of a data function or component, and always pair it with
  `cacheLife('minutes' | 'hours' | 'days' | ...)`. Every argument becomes part of the cache key, so
  different inputs get different entries.
- **Tag and revalidate:** `cacheTag('posts')` on cached data, and revalidate that tag after a change
  (see the Next.js revalidating guide), so a change shows at once without dropping the cache.
- **Request-time data** (cookies, headers, `searchParams`, fresh database reads): do not cache it;
  wrap the component that reads it in `<Suspense fallback>` so the rest of the page is prerendered
  as a static shell and this part streams in (Partial Prerendering). Await params and cookies as
  deep in the tree as possible, so more of the page stays static.
- Per-user data that should still be prefetched: `'use cache: private'`; durable shared caching
  across serverless instances: `'use cache: remote'` (only when the hit rate is high).
- `Math.random()`, `Date.now()` and `crypto.randomUUID()` in a page: either `await connection()`
  inside `<Suspense>` for per-request values, or cache the value on purpose.
- Fix every "blocking route" insight the dev overlay shows; it means part of a page cannot be
  prerendered.
- Projects on an older Next.js or another framework: use its equivalents (`generateStaticParams`,
  ISR, `revalidate`, React Router or Remix loaders, Astro islands) with the same goals.

## 3. Server components first, client islands small

- Components are server components by default. Add `'use client'` only for state, effects, event
  handlers or browser APIs, and put it on the smallest leaf (a button, not the page).
- Pass server-fetched data down as props; do not refetch it on the client.
- Do not import server-only code (database, secrets) into a client component (`import
  'server-only'` in those modules makes it a build error).

## 4. Data without waterfalls

- Start independent requests together (`Promise.all`), not one after another.
- Fetch on the server, close to where the data is used; stream slow parts with `<Suspense>`.
- Deduplicate repeated reads in one render with `React.cache` (or the framework's request cache).
- No client component that fetches in `useEffect` what the server could have sent
  (`frontend-data-safety` section 1).

## 5. Hydration

Hydration is when the browser attaches React to server HTML. If the HTML differs from what the
browser renders, React throws a hydration error and re-renders.

- Nothing in the first render may differ between server and browser: no `Date.now()`,
  `Math.random()`, `window`, `localStorage` or locale-dependent formatting during render. Read
  browser-only values in an effect, or render them in a client component after mount.
- Dates and numbers: format with an explicit locale and time zone on both sides.
- Browser extensions can add attributes; `suppressHydrationWarning` only on the `<html>` or `<body>`
  for theme attributes, never to hide real mismatches.
- Fewer and smaller client components mean less JavaScript to hydrate and a faster INP.

## 6. Loading resources

- **Images:** the framework's image component (`next/image`) with width and height (or `fill` in a
  sized box), modern formats, `priority` (or `fetchpriority="high"`) on the LCP image only, lazy
  below the fold.
- **Fonts:** self-hosted through `next/font` (or `@font-face` with `font-display: swap` and a
  preload of the main weight); only the weights used.
- **JavaScript:** a budget per route (`performance-testing`); check with the bundle analyzer
  (`@next/bundle-analyzer`); import only what is used from large libraries; lazy-load heavy,
  below-the-fold or interaction-only components.
- **Prefetching:** the framework prefetches links in view; for a few high-intent links, prefetch
  more (`<Link prefetch>`); do not prefetch everything on pages with hundreds of links.

## 7. Report

```
Rendering: <route>: static | cached (<cacheLife>, tag <tag>) | shell + streamed | per request
Client components: <n> (leaf-level ✓) · hydration errors: 0 · waterfalls: 0 · JS on <route>: <KB>
```

Sources (checked 24 October 2026): [Next.js caching with Cache Components](https://nextjs.org/docs/app/getting-started/caching)
(last updated 6 October 2026); [Next.js 16](https://nextjs.org/blog/next-16);
[React: Server Components](https://react.dev/reference/rsc/server-components).
