---
name: backend-latency
description: This skill should be used by Omhar whenever an endpoint, page or job feels slow, and when planning any backend that real users will wait on, so responses are fast and stay fast - a latency budget per endpoint (p95), compute in the same region as the database, caching in layers (browser and CDN headers with stale-while-revalidate, the framework cache, an application cache such as Redis) with correct invalidation and stampede protection, independent calls in parallel, slow work moved to background jobs, small and compressed responses, connection reuse, and serverless cold-start care. Measured with performance-testing and traces from backend-reliability. Triggers on 'latency', 'slow API', 'slow endpoint', 'response time', 'p95', 'TTFB', 'caching', 'Redis', 'CDN', 'cache invalidation', 'cache stampede', 'cold start', 'region', 'background job', 'speed up the backend'.
---

# Backend Latency

Users feel every millisecond between their tap and the answer. Most backend slowness comes from a
few causes: distance, waiting for things one after another, doing slow work while the user waits,
and recomputing what could have been cached.

**Who:** Omhar builds and fixes; Franco measures (`performance-testing`); Gab places regions and
the CDN. Severity: an endpoint on the main journey over its budget at normal load is **P1**;
caching mistakes that serve one user's data to another are **P0** (Custodio).

## 1. Budget first

- Each endpoint on the main journey gets a p95 target in the plan. Defaults: reads 200 ms,
  writes 500 ms, search 300 ms; AI calls, reports and exports get their own (or become jobs).
- Measure with traces (`backend-reliability` section 6) to see where the time goes: database,
  outside API, compute, or waiting.

## 2. Distance

- Run the backend functions **in the same region as the database** (Vercel/Netlify function region,
  Supabase project region). A function in another continent adds about 100 to 300 ms to every query.
- Pick the region near the users when there is one database; serve static and cached content from
  the CDN everywhere.
- Edge runtimes help only when the request does not need the database, or reads a cache or a
  replica near the user.

## 3. Do not wait one after another

- Independent queries and API calls run in parallel (`Promise.all`), not in sequence.
- Batch instead of looping (`database-and-migrations` section 3: no N+1).
- Reuse connections: one database client per instance; HTTP keep-alive for outside APIs (Node's
  `fetch` reuses connections by default; keep clients at module scope).

## 4. Do slow work later

Anything the user does not need to see before the response goes to a **background job**: sending
email and SMS, generating PDFs and images, calling slow outside APIs, webhooks out, analytics,
resizing uploads, AI generation that takes more than a few seconds.

- Return `202 Accepted` with a job ID, or the created record with a `status`, and let the client
  poll or receive an update (`data-modeling-and-lifecycle` section 7).
- Use a queue with retries (Inngest, Trigger.dev, BullMQ, SQS, Supabase Queues, or the platform's),
  with the rules in `backend-reliability`.

## 5. Cache in layers

From cheapest to most effort:

1. **HTTP and CDN:** public data with `Cache-Control: public, s-maxage=<n>, stale-while-revalidate=<n>`
   so the CDN answers and refreshes in the background (`api-design-standard` section 5). Never cache
   per-user responses at the CDN (`private`).
2. **The framework's cache:** Next.js `use cache` with `cacheLife` and `cacheTag`
   (`rendering-strategy` section 2).
3. **Application cache (Redis, Upstash, or an in-memory LRU for one instance):** for expensive
   computed data and outside API results.
   - **Key** includes every input that changes the result, including the tenant or user when the
     data is theirs.
   - **TTL** on every key; **invalidate** on writes: delete the key after the write commits, or by
     tag. Do not overwrite it: two writes at once can leave the older value.
   - **Stampede protection:** when a popular key expires, one request recomputes while others wait
     or get the stale value (a lock with `SET NX`, or stale-while-revalidate in the cache library). Add a random
     part to each TTL so popular keys do not expire together.
   - **Not found:** cache it too, for a short time, so requests for missing items stop at the cache.
   - The cache is an optimization: the app still works (more slowly) when the cache is down.
4. **Database:** the right indexes, and materialized views or summary tables for heavy reports,
   refreshed on a schedule or by a job.

Cache only what was measured as slow or expensive; every cache is one more thing that can be stale.

## 6. Small responses

- Return only the fields the screen needs; paginate (`api-design-standard` section 4).
- Compression (gzip or brotli) on JSON and text; most hosts do this; check the
  `content-encoding` header.
- Images through the image CDN or resized on upload, never full-size files to phones.

## 7. Serverless cold starts

- Keep function bundles small (import only what the route needs; heavy libraries loaded lazily).
- Initialize clients at module scope so warm requests reuse them.
- Use the platform's options for hot paths when cold starts matter (Vercel Fluid compute or
  minimum instances where offered, Lambda provisioned concurrency), weighed against cost.

## 8. Review checklist (Omhar)

- [ ] p95 budget per main endpoint, measured.
- [ ] Function region = database region.
- [ ] Independent calls in parallel; no N+1; clients reused.
- [ ] Slow work in jobs; the response does not wait for email, PDFs or slow APIs.
- [ ] Caching chosen per layer, keyed correctly (tenant/user included), invalidated on writes,
      stampede-safe; nothing private cached publicly.
- [ ] Responses small and compressed; cold starts checked.

Sources (checked 24 October 2026): [web.dev: Time to First Byte](https://web.dev/articles/ttfb);
[MDN: Cache-Control and stale-while-revalidate](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control);
[Next.js caching](https://nextjs.org/docs/app/getting-started/caching).
