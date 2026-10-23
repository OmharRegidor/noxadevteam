---
name: performance-testing
description: This skill should be used by Franco on every build with screens or a public API, and whenever the user asks whether the app is fast enough or will hold up under traffic - Core Web Vitals budgets (LCP 2.5 s, INP 200 ms, CLS 0.1 at the 75th percentile), Lighthouse checks in CI, bundle and image size, slow-network and low-end-phone runs, backend response times and slow database queries, and load tests with k6 (smoke, average, stress, spike, soak, breakpoint) with pass/fail thresholds. Omhar and Jazelei fix what it finds; Gab runs load tests against staging. Triggers on 'performance', 'speed', 'slow', 'Core Web Vitals', 'LCP', 'INP', 'CLS', 'Lighthouse', 'page speed', 'bundle size', 'load test', 'stress test', 'k6', 'how many users can it handle', 'response time'.
---

# Performance Testing

Two questions: is it fast for one person on an ordinary phone, and does it stay up when many
people use it at once?

**Who:** Franco measures and reports. Jazelei fixes front-end findings, Omhar back-end ones, Gab
runs load tests against staging (never production without the user's yes). Severity: a Core Web
Vital in the "poor" band, or a load test that fails its thresholds at expected traffic, is **P1**;
"needs improvement" is P2.

## 1. Front-end budgets (Core Web Vitals)

Google's "good" thresholds, at the 75th percentile of page loads, on mobile and desktop:

| Metric | Good | Poor |
|---|---|---|
| LCP (largest content shows) | ≤ 2.5 s | > 4.0 s |
| INP (response to a click or tap) | ≤ 200 ms | > 500 ms |
| CLS (layout jumping) | ≤ 0.1 | > 0.25 |

How to measure in a build (lab numbers; real-user numbers come after launch):
- Lighthouse on each main page in **mobile** mode with throttling:
  `npx lighthouse <url> --preset=perf --output=json` (or Lighthouse CI with a budget file in CI).
- With the Playwright tools: load the page on a phone preset with network throttling (Slow 4G)
  and CPU slowed 4x, and read the metrics with the `web-vitals` library or the Performance API.
- INP needs interaction: click the main buttons and open menus while measuring.

**Budgets** (fail the check when over): JavaScript sent on first load under about 200 KB
compressed for a content site (state the budget in the plan for apps); hero image under 200 KB in
a modern format (AVIF or WebP) with set dimensions; no render-blocking third-party script; fonts
preloaded and `font-display: swap`.

Common fixes to suggest: server rendering or static pages for content, image sizes and lazy
loading below the fold, splitting large bundles, deferring third-party scripts, reserving space
for images and embeds (CLS), and moving long work off the main thread (INP).

## 2. Back-end response times

- Every API route on the main journey: p95 under **500 ms** at normal load, unless the plan states
  another target (search, reports and AI calls get their own).
- Find slow queries: the database's slow-query log or `EXPLAIN ANALYZE` on the queries the main
  journey runs; every filter and join column used often is indexed; no N+1 queries (one query per
  item in a list).
- Lists are paginated with a maximum page size (Custodio also checks this).

## 3. Load tests (k6)

Run when the plan expects real traffic (a launch, a campaign, a public API), or the user asks.
Against staging or a local production build, never production unless the user approved it.

| Type | What it answers | Shape |
|---|---|---|
| Smoke | does the script and the system work at all | 1 to 2 users, 1 minute |
| Average load | is it fine at normal traffic | the expected users for 10 to 30 minutes |
| Stress | what happens above normal | 1.5 to 2x expected |
| Spike | does it survive a sudden rush (a post goes viral) | jump to 5 to 10x for a few minutes |
| Soak | does it degrade over time (memory leaks, connections) | normal load for 1 to several hours |
| Breakpoint | where is the limit | raise slowly until it fails |

Every script has pass/fail thresholds, so the result is a yes or no:

```js
export const options = {
  stages: [{ duration: '2m', target: 50 }, { duration: '10m', target: 50 }, { duration: '2m', target: 0 }],
  thresholds: {
    http_req_failed: ['rate<0.01'],      // under 1% errors
    http_req_duration: ['p(95)<500'],    // 95% of requests under 500 ms
  },
};
```

Run with `k6 run script.js`. Use test accounts and test payment modes only; turn off emails and
SMS for load-test users. Report the users reached, error rate, p95, and the first thing that broke
(database connections, memory, a rate limit, a third-party API).

## 4. Mobile apps

Cold start time, scrolling at 60 fps on a mid-range Android phone, app size, memory, and battery
use for background work. Android Studio's profiler and Xcode Instruments on a real device; report what was measured on which device.

## 5. Report

```
Performance: LCP <s> · INP <ms> · CLS <n> (mobile, lab) · JS <KB> · API p95 <ms>
Load test: <type> · <users> users · errors <n%> · p95 <ms> · broke at: <what, or "held">
```

After launch, the real-user numbers (Search Console's Core Web Vitals report, or the host's
analytics) replace the lab numbers; Gab sets an alert when a page falls into "poor".

Sources (checked 24 October 2026): [Web Vitals (web.dev)](https://web.dev/articles/vitals);
[k6 load test types (Grafana)](https://grafana.com/docs/k6/latest/testing-guides/test-types/);
[Lighthouse CI](https://github.com/GoogleChrome/lighthouse-ci).
