---
name: backend-reliability
description: This skill should be used by Omhar whenever a backend calls another service, runs background jobs, sends or receives events, or goes to production, so it keeps working when something around it fails and the team can see why - a timeout on every outside call, retries with backoff and jitter only for safe requests, circuit breakers, the transactional outbox with idempotent consumers and a dead-letter queue, job queue rules, graceful shutdown, liveness and readiness health checks, structured JSON logs with a request ID, OpenTelemetry traces and metrics (RED per endpoint), and SLOs with alerts. Gab wires the alerts. Triggers on 'reliability', 'timeout', 'retry', 'backoff', 'circuit breaker', 'outbox', 'event', 'message queue', 'background jobs', 'dead letter queue', 'DLQ', 'duplicate events', 'graceful shutdown', 'health check', 'logging', 'structured logs', 'request id', 'tracing', 'OpenTelemetry', 'metrics', 'monitoring', 'SLO', 'observability'.
---

# Backend Reliability

Everything a backend depends on will be slow or down at some point: the database, the payment
provider, the email API, the network. A reliable backend fails small, recovers by itself, never
does the same thing twice, and tells the team what happened.

**Who:** Omhar builds it; Gab wires alerts and dashboards; Franco tests failure paths
(`api-and-release-testing`). Severity: an outside call with no timeout, a retry on a non-idempotent
write, or a lost or doubled event for money or bookings is **P1** (P0 when money moves twice).

## 1. Timeouts on every outside call

- Every HTTP call, database query and queue operation has a timeout (`AbortSignal.timeout(ms)` on
  `fetch`, the client's timeout options, `statement_timeout` for Postgres).
- Typical budgets: 2 to 5 s for an API on the request path, longer only inside background jobs.
  The sum of timeouts on a request path stays under the endpoint's own budget
  (`backend-latency`).
- A request that times out is answered with a clear error (`503` or `504` in problem details), not
  left hanging.

## 2. Retries, only when safe

- Retry only network errors, timeouts, `429` and `5xx`; never `4xx`.
- Only retry operations that are safe to repeat: reads, and writes that carry an idempotency key the
  other side honours (Stripe and most payment APIs accept one).
- At most 3 attempts with exponential backoff and random jitter (about 200 ms, 400 ms, 800 ms on the
  request path; longer in jobs); honour `Retry-After`.
- Never retry at several layers at once (client + server + job), which multiplies traffic.
- Keep retries to about 10% of traffic (a retry budget), so they cannot hold a weak service down.
- **A timeout means unknown, not failed.** For money and bookings, ask the provider for the result, or
  retry with the same idempotency key, before undoing anything.

## 3. Circuit breakers and fallbacks

- For an outside dependency on a hot path, a circuit breaker (`opossum` in Node, or the platform's)
  stops calling it after repeated failures for a cool-down period and fails fast instead.
- Decide the fallback in the plan: a cached value, a degraded feature ("Live availability is
  temporarily unavailable"), or a queued retry. Never a silent wrong answer.

- **Separate limits:** cap the calls in flight per provider, so one slow provider cannot use up every
  connection.
- **Overload:** drop extras first (recommendations, prefetch, analytics) and keep login and checkout working.

## 4. Events: outbox, idempotent consumers, dead letters

When a change must also notify something else (send an email, call a webhook, update another
service):

- **Transactional outbox:** in the same database transaction as the business change, insert an
  `outbox` row (event type, payload, created_at). A worker reads unsent rows, publishes or performs
  them, and marks them sent. This guarantees every committed change produces its event, even if the
  process crashes right after commit. Never call the outside service inside the transaction.
- **Idempotent consumers:** every event and job has an ID; the consumer records processed IDs (a
  unique constraint on a `processed_events` table) **in the same transaction** as its own changes,
  and skips IDs it has seen. Delivery is "at least once", so duplicates will happen.
- **Dead-letter queue:** after the last retry, the event goes to a dead-letter table or queue with
  the error, so someone can inspect and replay it; an alert fires when it is not empty.
- Test the crash points: kill the worker after claiming, after the change, after commit, before
  acknowledging; nothing is lost or doubled.

## 5. Jobs and shutdown

- **Background jobs** (`backend-latency` section 4): each job is idempotent, has a timeout, a retry
  policy and a dead-letter path; long jobs report progress and can resume.
- **Scheduled jobs** (cron): one runner at a time (a lock), and safe to run late or twice.
- **Graceful shutdown** for long-running servers and workers: on `SIGTERM`, stop taking new work,
  finish or hand back in-flight work within the platform's grace period, close database and queue
  connections.

## 6. Health checks

- `GET /health/live` (liveness): the process is up. No dependencies checked.
- `GET /health/ready` (readiness): can serve traffic: database reachable, required config present.
  Load balancers and deploys use it; it returns `503` while starting or shutting down.
- No secrets or internal details in health responses.

## 7. Logs, traces, metrics

- **Structured JSON logs** (pino or the platform logger) with `level`, `time`, `requestId`,
  `userId` (an ID, never personal data), `route`, `durationMs`, and `err` for errors with the stack.
  Generate a `requestId` per request (or take the incoming `traceparent`), return it in a response
  header and in problem details, and include it in every log line and job started by that request.
- **Traces:** OpenTelemetry for Node.js (traces and metrics are stable in the JavaScript SDK; its
  logs signal is still in development, so keep logs in the logger and correlate by trace ID).
  Auto-instrument HTTP, the database client and fetch; export to the platform the project uses
  (Sentry, Grafana, Honeycomb, Datadog, the host's).
- **Metrics per endpoint (RED):** request **R**ate, **E**rrors, **D**uration (p50, p95, p99); plus
  queue depth, age of the oldest job, job failures and dead-letter count.
- Never log passwords, tokens, keys, card data or personal data beyond IDs (`appsec-baseline`
  section 8).

## 8. SLOs and alerts

- For the main journey, set targets with the client: for example 99.9% of requests succeed and
  95% finish under the latency budget, over 30 days.
- Alert on fast burn of that budget (errors or latency well above target for 5 to 15 minutes), on a
  non-empty dead-letter queue, and on failed scheduled jobs; not on every single error.
- Every alert has a runbook entry (`backend-structure` section 7) saying what to check first.

## 9. Review checklist (Omhar)

- [ ] Timeouts on every outside call; retries only where safe, bounded, with jitter.
- [ ] Circuit breaker and a stated fallback on hot-path dependencies.
- [ ] Side effects after a change go through the outbox; consumers idempotent; dead letters alert.
- [ ] Jobs idempotent with retries and timeouts; cron single-run; graceful shutdown.
- [ ] Liveness and readiness endpoints.
- [ ] JSON logs with requestId; traces and RED metrics; SLOs and alerts with runbook entries.

Sources (checked 24 October 2026): [OpenTelemetry JavaScript status](https://opentelemetry.io/docs/languages/js/)
(traces and metrics stable, logs in development); [OpenTelemetry HTTP semantic conventions](https://opentelemetry.io/docs/specs/semconv/http/);
[idempotent consumers for at-least-once messaging](https://oneuptime.com/blog/post/2026-07-21-idempotent-at-least-once-consumer/markdown);
[Google SRE book: Service Level Objectives](https://sre.google/sre-book/service-level-objectives/).
