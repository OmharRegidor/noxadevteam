---
name: integrations-and-webhooks
description: This skill should be used by Omhar whenever a backend connects to an outside service - payments and subscriptions (Stripe, PayMongo, Xendit, PayPal), email and SMS or WhatsApp, file storage, calendars, CRMs, AI APIs - or receives or sends webhooks, so each integration is isolated, safe, retried correctly and kept in sync - one client module per provider with timeouts, retries and typed responses, test modes in development, inbound webhooks verified by signature and processed once, outbound webhooks signed to the Standard Webhooks spec with retries over days, payment flows driven by webhooks not redirects, reconciliation jobs, and a plan for provider outages. Triggers on 'integration', 'third-party API', 'Stripe', 'PayMongo', 'Xendit', 'subscriptions', 'billing', 'refund', 'payment webhook', 'webhook', 'send webhooks', 'email sending', 'Resend', 'SendGrid', 'Postmark', 'SMS', 'Twilio', 'WhatsApp API', 'S3', 'file storage', 'signed URL', 'calendar integration', 'CRM integration'.
---

# Integrations and Webhooks

Every outside service is code you do not control, on a network you do not control. Wrap each one,
assume it will be slow, fail and send things twice, and keep your own records as the truth.

**Who:** Omhar builds; Custodio checks signatures, keys and data sent out; Franco tests with the
providers' test tools (`api-and-release-testing` section 4). Severity: an unverified inbound webhook
or a payment confirmed from a redirect instead of the provider's event is **P0**; an integration
with no timeout, retries or test mode is P1.

## 1. One client per provider

- Each provider gets one module (`shared/integrations/stripe.ts`, `.../resend.ts`) that owns its
  SDK or HTTP client, keys from config (`backend-structure` section 5), timeouts and retries
  (`backend-reliability`), and returns the app's own types. The rest of the code never imports the
  SDK directly, so swapping providers touches one file.
- Use the official SDK when one exists; pin its version; read its API version and upgrade on
  purpose.
- **Retrying with an idempotency key:** send the exact same payload, rebuilt from the stored row with no
  "now" in it. Resend answers a changed payload with `409 invalid_idempotent_request` for 24 hours.
- Send only the data the provider needs (`ai-app-security` and `cloud-and-privacy` for personal
  data).
- Development and tests use the provider's **test mode** and test keys; never real charges, emails or
  messages outside production (`test-strategy` section 3).

## 2. Inbound webhooks (they call you)

1. **Verify the signature first**, on the raw request body, with the provider's method (Stripe
   `constructEvent`, the provider's HMAC, or Standard Webhooks). Reject with 400 or 401 on failure.
   Check the timestamp is recent to block replays.
2. **Dedupe** on the event ID (a unique constraint on `processed_events`, `backend-reliability`
   section 4): a repeated event is answered 200 and ignored.
3. **Answer fast** (2xx within a few seconds): store the event and process it in a job; long work
   in the handler makes the provider retry and send it again.
4. **Do not trust the payload blindly** for critical state: for payments, re-fetch the object from
   the provider's API (or rely only on signed fields) before acting.
5. Handle events arriving **out of order** (a "payment succeeded" before "checkout created"): base
   decisions on the object's current status, not on the order of events.
6. The endpoint is excluded from CSRF and session auth (it has its own signature check) and is
   rate-limited.

## 3. Outbound webhooks (you call them)

Follow the **Standard Webhooks** spec so clients can use existing libraries:
- Headers `webhook-id`, `webhook-timestamp` (Unix seconds) and `webhook-signature`, where the
  signature is `v1,<base64 HMAC-SHA256>` over `<webhook-id>.<webhook-timestamp>.<body>` with a
  per-subscriber secret (or `v1a` ed25519 for public-key signing).
- Send from a job through the outbox; retry on failure with exponential backoff spanning days (the
  spec's example: immediately, then 5 s, 5 min, 30 min, 2 h, 5 h, 10 h, 14 h, 20 h, 24 h); disable
  an endpoint after repeated failure and tell its owner.
- Protect against SSRF: subscriber URLs must be `https` and must not resolve to private or metadata
  addresses (`appsec-baseline` section 6).
- Let subscribers see deliveries and replay one.

## 4. Payments and subscriptions

- **Hosted checkout** (a redirect to Stripe Checkout or the provider's page) keeps card data away
  from the app (`cloud-and-privacy` section 5).
- **The webhook is the truth, not the redirect:** mark an order paid only when the provider's
  signed event says so (`checkout.session.completed`, `payment_intent.succeeded` or the
  equivalent); the success page only shows "confirming" until then.
- Every create and charge call sends an **idempotency key** (`backend-reliability` section 2).
- Amounts are computed on the server from the app's own prices, never taken from the client.
- **Subscriptions:** store the provider's customer and subscription IDs and the current status;
  handle the full lifecycle (trial, active, past_due, canceled, unpaid) and payment failures
  (retries and dunning emails from the provider); give access from the status, checked on the
  server.
- **Refunds and disputes** are handled from their events, and update the order and access.
- **Reconciliation:** a daily job compares the provider's records (charges, refunds, payouts) with
  the app's and reports differences.

## 5. Email, SMS and WhatsApp

- Send from a job (`backend-latency` section 4), with the provider's message ID stored.
- Templates in code with the brand's tone; plain-text versions; the unsubscribe link and
  preferences for marketing messages (required by law in many countries).
- Handle bounces, complaints and delivery failures from the provider's webhooks: stop sending to
  hard-bounced addresses.
- Domain records (SPF, DKIM, DMARC) set (`cloud-and-privacy` section 6).
- SMS and WhatsApp: templates approved where the provider requires it, opt-in recorded, quiet hours
  respected.

## 6. Files and storage

- Uploads go straight from the browser to storage with a **pre-signed upload URL** (S3, R2,
  Supabase Storage) that limits type, size and path, not through the app server.
- Large files go up in parts, so a dropped connection resumes. Save a `pending` row first; a nightly job
  removes old pending rows, unfinished uploads and files no row points to.
- Files are private by default and served through short-lived signed URLs; public only for public
  assets (`cloud-and-privacy` section 1).
- After upload, a job checks the file (type, size, optional malware scan), creates resized versions,
  and records it (`appsec-baseline` section 6).

## 7. When a provider is down

- The plan names what happens for each critical provider: queue and retry later (email, webhooks
  out), show a clear message and keep the user's input (payments), or fall back to another
  provider (SMS, AI) where the client pays for one.
- Watch the provider's status page in the runbook; alert when its error rate jumps.

## 8. Review checklist (Omhar)

- [ ] One client module per provider with timeouts, retries, typed results; test mode outside production.
- [ ] Inbound webhooks verified on the raw body, deduped, answered fast, processed in a job.
- [ ] Outbound webhooks signed to Standard Webhooks, retried over days, SSRF-safe.
- [ ] Payments confirmed from webhooks; idempotency keys; server-side amounts; subscription
      lifecycle; reconciliation job.
- [ ] Messages sent from jobs with bounces handled; files through signed URLs.
- [ ] An outage plan per critical provider.

Sources (checked 24 October 2026): [Standard Webhooks specification](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md);
[Stripe: webhooks](https://docs.stripe.com/webhooks) and [idempotent requests](https://docs.stripe.com/api/idempotent_requests);
[Stripe: subscriptions lifecycle](https://docs.stripe.com/billing/subscriptions/overview).
