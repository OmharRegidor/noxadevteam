---
name: main-thread-performance
description: This skill should be used by Jazelei whenever a screen feels slow to respond, scrolls with jank, animates, renders long lists or heavy content, or loads third-party scripts, so taps and typing always respond fast (INP 200 ms or less) - breaking long tasks with scheduler.yield and a fallback, moving heavy work to Web Workers, transitions for non-urgent updates, list virtualization and content-visibility, animations on transform and opacity only, no layout thrashing, cleaning up memory leaks, delaying and isolating third-party scripts, and measuring real users with the web-vitals library. Franco measures it with performance-testing. Triggers on 'laggy', 'janky', 'slow to respond', 'freezes', 'INP', 'long task', 'main thread', 'web worker', 'scheduler.yield', 'virtualize', 'long list', 'animation jank', 'layout thrashing', 'memory leak', 'third-party scripts', 'Google Tag Manager slow', 'real user monitoring'.
---

# Main-Thread Performance

The browser runs your JavaScript, layout and painting on one main thread. While it is busy, a tap
or keypress waits. Any task over **50 ms** is a long task; INP (the time from a tap to the next
frame) should stay at **200 ms or less**.

**Who:** Jazelei builds and fixes; Franco measures (`performance-testing`). Severity: a main
interaction over 500 ms INP, or a freeze over 1 s, is **P1**; 200 to 500 ms is P2.

## 1. Find the slow part first

- Chrome DevTools Performance panel: record the slow interaction; long tasks have a red corner.
  Look at what runs inside them (a big render, JSON parsing, a third-party script, layout).
- React DevTools Profiler for components that render too often or too long (`react-performance`).
- Measure before and after every fix; keep a fix only if the number improved.

## 2. Keep each task short

- **Do the visible part first, the rest later.** In an event handler, update what the user sees,
  then yield before the heavy work:

  ```ts
  const yieldToMain = () =>
    'scheduler' in globalThis && 'yield' in (globalThis as any).scheduler
      ? (globalThis as any).scheduler.yield()
      : new Promise((resolve) => setTimeout(resolve, 0));

  async function onSave() {
    showSavingState();      // the user sees the click land
    await yieldToMain();
    await doHeavyWork();
  }
  ```

  `scheduler.yield()` is not available in every major browser, so always keep the fallback.
- **Loops over large data:** process in chunks and yield between chunks.
- **React:** mark non-urgent updates with `useTransition` (filtering, switching tabs) and use
  `useDeferredValue` for expensive views driven by an input, so typing stays instant.

## 3. Move heavy work off the main thread

- Parsing or transforming large data, image processing, search over thousands of items, crypto,
  diffing: run in a **Web Worker** (Comlink makes the call look like a normal async function).
- Do heavy data work on the server when the page can be server-rendered (`rendering-strategy`).

## 4. Render less

- **Long lists and tables** (over about 100 rows, or any row that is expensive): virtualize with
  TanStack Virtual (or the table library's virtualization), so only visible rows exist.
- **Long pages:** `content-visibility: auto` with `contain-intrinsic-size` on sections below the
  fold lets the browser skip their layout and paint until they are near.
- **Hidden UI:** React 19.2 `<Activity mode="hidden">` keeps a hidden tab or panel's state
  without rendering it into view; lazy-load heavy components and dialogs with `React.lazy`.
- Large images and embeds (maps, videos) load lazily and have set dimensions.

## 5. Smooth animations

- Animate only `transform` and `opacity` (the compositor can run them without layout). Animating
  `width`, `height`, `top`, `left`, `margin` or `box-shadow` makes every frame do layout or paint.
- Use CSS transitions or the Web Animations API; JavaScript animation through
  `requestAnimationFrame` only when needed. `will-change` only on the element about to animate,
  removed afterwards.
- Respect `prefers-reduced-motion`.
- **No layout thrashing:** do not read layout (`offsetHeight`, `getBoundingClientRect`) right after
  writing styles in the same loop; read everything first, then write.

## 6. No memory leaks

- Every `addEventListener`, `setInterval`, `setTimeout`, observer, subscription and websocket has a
  cleanup in the effect's return (or an `AbortController` `signal` on the listener).
- No growing module-level caches or arrays without a limit.
- Check: open and close the screen 10 times, take a heap snapshot (DevTools Memory panel); its
  components should not pile up.

## 7. Third-party scripts

- Every third-party script (analytics, chat widget, ads, A/B testing, tag managers) is listed in
  the plan with its purpose and size.
- Load them `async` or `defer`, after the page is interactive (Next.js `<Script
  strategy="lazyOnload">` or `afterInteractive`), or on first user interaction for chat widgets.
- Heavy embeds (YouTube, maps, chat) show a lightweight placeholder until clicked ("facade").
- Remove what nobody uses; one tag manager, not several.

## 8. Measure real users

- Report Core Web Vitals from real visits with Google's `web-vitals` library (`onINP`, `onLCP`,
  `onCLS`) to the project's analytics or monitoring, including the INP attribution build to see
  which element and script caused a slow interaction.
- Error tracking (Sentry or the host's) catches errors users hit; Gab sets the alerts.

## 9. Report

```
Main thread: INP <ms> on <interaction> (before <ms>) · long tasks over 50 ms: <n>
Lists virtualized: <n> · workers: <n> · third-party scripts: <n> (<KB>), deferred ✓
Animations transform/opacity only ✓ · leaks checked ✓ · RUM web-vitals ✓/not set
```

Sources (checked 24 October 2026): [Web Vitals (web.dev)](https://web.dev/articles/vitals);
[MDN: Scheduler.yield()](https://developer.mozilla.org/en-US/docs/Web/API/Scheduler/yield)
(limited availability, not Baseline); [Yield to the main thread](https://www.corewebvitals.io/pagespeed/yield-to-main-thread);
[web-vitals library](https://github.com/GoogleChrome/web-vitals).
