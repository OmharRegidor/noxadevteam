---
name: frontend-data-safety
description: This skill should be used by Jazelei (and Android for React Native) whenever a screen fetches, sends, polls or streams data, so the UI never shows stale data, never sends a request twice by accident, and never loops - one server-data cache (TanStack Query, SWR or the framework's) instead of fetch-in-effect, cancelling or ignoring out-of-date responses (AbortController, latest-wins), no double submits (pending state, React 19 Actions, idempotency keys), debounced search, bounded retries with backoff, safe polling and realtime reconnects, optimistic updates that roll back, no effect loops, and an offline-safe queue. Franco tests it. Triggers on 'race condition', 'stale data', 'wrong results flash', 'double submit', 'duplicate request', 'request sent twice', 'infinite loop', 'useEffect loop', 'too many requests', 'debounce', 'throttle', 'retry', 'polling', 'websocket reconnect', 'optimistic update', 'TanStack Query', 'React Query', 'SWR', 'AbortController', 'useActionState', 'useOptimistic'.
---

# Frontend Data Safety

A screen is only as correct as its last response. Users type fast, click twice, lose signal and
switch tabs; responses arrive late and out of order. These rules keep the UI showing the right
data and keep the server from being hit again and again.

**Who:** Jazelei builds to it (Android for React Native, Omhar for the server side of retries and
idempotency). Franco tests section 9. Severity: a duplicate payment, booking or message, or data
from the wrong record shown, is **P0**; stale or flashing results, an effect loop, or a request
storm is **P1**.

## 1. One cache for server data

- Server data lives in a server-data library, not in `useState` + `useEffect`: TanStack Query or
  SWR in client components, or server components and the framework's cache (Next.js `use cache`,
  see `rendering-strategy`).
- The library **dedupes**: many components asking for the same key share one request and one
  cached result. Give every query a key that includes every input (`['bookings', userId, page,
  filters]`), so different inputs never share a result.
- Set how fresh data must be (`staleTime`) per kind of data, so tab switches and remounts do not
  refetch what is still fresh. Turn off `refetchOnWindowFocus` only where refetching is costly or
  pointless.
- After a change, **invalidate** the affected keys (or update the cache with the response); never
  refetch the whole app.
- No `fetch` in `useEffect` for data the screen shows. → P1 in new code.

## 2. Out-of-date responses (race conditions)

The response for an older request can arrive after a newer one and overwrite it ("searched
'shoes', then 'shirts', results for 'shoes' appear").

- **With a server-data library:** a different input is a different key, so an old response fills
  the old key, not the screen. For long or costly requests, pass the library's `signal` to `fetch`
  so a request nobody needs any more is actually cancelled (TanStack Query does **not** cancel by
  default; it cancels when the query function uses the `AbortSignal`).
- **Hand-written fetches** (rare; justify in the report): one `AbortController` per request, abort
  the previous one in the effect cleanup, and ignore `AbortError`:

  ```ts
  useEffect(() => {
    const controller = new AbortController();
    fetch(`/api/search?q=${encodeURIComponent(q)}`, { signal: controller.signal })
      .then((r) => r.json())
      .then(setResults)
      .catch((e) => { if (e.name !== 'AbortError') setError(e); });
    return () => controller.abort();
  }, [q]);
  ```

- Anywhere a newer action can overtake an older one (switching records, tabs, pages, filters),
  apply only the latest response.

## 3. No double submits

- **While a submit runs:** the button shows progress and is disabled, Enter does not resubmit,
  and the handler ignores a second call (a pending flag or the form action's pending state).
- **React 19 forms:** use Actions (`<form action={...}>` with `useActionState`, or
  `useTransition`) so pending state and errors come from React, not hand-made flags.
- **Every create, pay, book or send** also carries an idempotency key made once per user action
  and reused on its retries (Jazelei's "Repeat-safe actions" rule; the server enforces it under
  Custodio pillar 5). The disabled button is the courtesy; the key is the guarantee.
- After success, reset the form or navigate away, so the browser's back button cannot resubmit.

## 4. Typing, scrolling and clicking fast

- **Search and filters as you type:** debounce the request 250 to 400 ms (the input itself updates
  at once); combine with section 2 so only the latest result shows. Keep the query in the URL when
  results should be shareable.
- **Scroll, resize and pointer-move handlers:** throttle to one per animation frame
  (`requestAnimationFrame`) or use `IntersectionObserver` / `ResizeObserver` instead of listening
  to every event. Mark scroll and touch listeners `{ passive: true }`.
- **Rapid toggles** (like, follow, add to cart): an optimistic update (section 6), and a request
  per final state rather than per click when the API allows.

## 5. Retries, polling and realtime

- **Retries:** only for network errors, 5xx and 429; never for 4xx. At most 3 tries with
  exponential backoff plus random jitter (about 1 s, 2 s, 4 s); honour `Retry-After`. Mutations
  retry only when they carry an idempotency key.
- **Polling:** only while the screen is visible (pause on `document.hidden`), at an interval the
  data needs, with backoff when nothing changes or the server errors; stop when the job is done.
  Prefer server push (server-sent events or websockets) for updates more often than every 10 s.
- **Websockets and SSE:** reconnect with backoff and jitter, cap the attempts, show "Reconnecting",
  re-sync the data after reconnecting (refetch, since messages may have been missed), and close
  the connection on unmount.

## 6. Optimistic updates that roll back

- Show the expected result at once (React 19 `useOptimistic`, or the library's `onMutate`), keep
  the previous value, and **roll back with a clear message** when the request fails.
- Use it only where the server almost always agrees (like, rename, reorder); never for payments
  or anything with a total the user relies on.
- Reconcile with the server's response (it wins), then invalidate the related keys.

## 7. No effect loops or render storms

- An effect never sets state that is in its own dependencies without a condition that stops it.
- No objects, arrays or functions created during render as effect dependencies (they change
  every render): depend on primitive values, or let the React Compiler or `useMemo` keep them
  stable (`react-performance`).
- Need the latest prop or state inside an effect without restarting it: React 19.2
  `useEffectEvent`, called only from inside effects, never passed to other components or used to
  dodge real dependencies.
- In development, React runs effects twice on purpose (Strict Mode). An effect that breaks or
  double-sends because of that has a missing cleanup: fix the cleanup, never turn Strict Mode off.
- Context values are stable (memoized or split), so one change does not re-render every consumer.

## 8. Offline and errors

- Detect offline (`navigator.onLine` + `online`/`offline` events, or failed requests) and say so.
- Keep what the user typed when a submit fails; never clear a form on error.
- Changes made offline go in a queue with their idempotency keys and are sent once, in order, when
  the connection returns, only where the plan asks for offline support.
- Each data section has its own error boundary with a "Try again" that refetches that section only.

## 9. How Franco tests it

With the Playwright tools against the running app:
- **Out of order:** slow one response (`page.route` with a delay) and type a second query; only the
  latest results show.
- **Double submit:** double-click and press Enter twice on every create, pay, book or send; exactly
  one record or request (check the network log and the database).
- **Request count:** load each main screen and count requests (`browser_network_requests`); the
  same data is not fetched twice, and nothing repeats in a loop.
- **Offline and slow:** go offline mid-submit; the form keeps its input and recovers. On Slow 4G,
  nothing double-sends.
- **Failure:** make the API return 500 once; the retry and the error message behave as above, and
  optimistic changes roll back.

Each failure is a finding at the severity above, owner Jazelei (Omhar when the cause is the API).

Sources (checked 24 October 2026): [TanStack Query: query cancellation](https://tanstack.com/query/latest/docs/framework/react/guides/query-cancellation);
[React: useEffectEvent](https://react.dev/reference/react/useEffectEvent); React 19 Actions,
`useActionState` and `useOptimistic` ([react.dev](https://react.dev/reference/react));
[MDN: AbortController](https://developer.mozilla.org/en-US/docs/Web/API/AbortController).
