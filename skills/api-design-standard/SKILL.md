---
name: api-design-standard
description: This skill should be used by Omhar whenever he designs, builds or reviews an HTTP API (REST or JSON endpoints, route handlers, server actions that act as an API, mobile backends), so every endpoint behaves the same way - resource naming and methods, one error format (RFC 9457 problem details, application/problem+json), one schema as the source of the validation, the types and the OpenAPI document, cursor pagination with a maximum page size, filtering and sorting rules, caching headers and ETags, versioning, and retiring endpoints with the Deprecation (RFC 9745) and Sunset (RFC 8594) headers. Jazelei and Android consume it; Franco tests it. Triggers on 'API design', 'REST API', 'endpoint design', 'error format', 'error response', 'problem details', 'RFC 9457', 'OpenAPI', 'Swagger', 'API docs', 'pagination', 'cursor', 'API versioning', 'breaking change', 'deprecate endpoint', 'ETag'.
---

# API Design Standard

An API is a promise to every client: the web app, the mobile app (which users do not update), and
other systems. The same rules everywhere make it predictable and safe to change.

**Who:** Omhar designs and builds; Jazelei and Android consume; Franco tests
(`api-and-release-testing`). Severity: a breaking change to a field a released client uses, or
inconsistent error shapes, is **P1**; missing pagination limits or docs is P2.

## 1. Resources and methods

- Plural nouns for collections, IDs for items: `GET /bookings`, `GET /bookings/{id}`,
  `POST /bookings`, `PATCH /bookings/{id}`, `DELETE /bookings/{id}`. Actions that are not plain
  updates get a sub-resource: `POST /bookings/{id}/cancel`.
- `GET` never changes anything. `PUT` replaces, `PATCH` changes some fields, `POST` creates or runs
  an action (with an idempotency key, Custodio pillar 5).
- Status codes: 200 OK, 201 Created (+ `Location`), 202 Accepted (work continues in a job), 204 No
  Content, 400 bad input, 401 not logged in, 403 not allowed, 404 not found (also for records the
  caller may not see), 409 conflict, 412 precondition failed, 422 valid JSON but rule broken, 429
  rate limited, 500 server error, 503 unavailable.
- JSON field names in one style for the whole API (`camelCase` for TypeScript stacks); dates as
  ISO 8601 in UTC; money as integer minor units with a currency code (`{ "amount": 250000,
  "currency": "PHP" }`); IDs as strings.

## 2. One error format: RFC 9457 problem details

Every error response, from every endpoint, is `Content-Type: application/problem+json`:

```json
{
  "type": "https://api.example.com/problems/slot-taken",
  "title": "This time is no longer available",
  "status": 409,
  "detail": "Someone booked 10:00 on 3 November a moment ago.",
  "instance": "/bookings",
  "code": "SLOT_TAKEN",
  "requestId": "req_7f3c...",
  "errors": [{ "field": "startsAt", "message": "Pick another time" }]
}
```

- `type`, `title`, `status`, `detail`, `instance` are the standard members; `code`, `requestId`
  and `errors` are extensions (allowed by the RFC). `code` is stable for clients to switch on.
- Messages are safe for users; never stack traces, SQL or internal names (`appsec-baseline`
  section 7). The `requestId` matches the logs (`backend-reliability`).
- Validation errors list every bad field at once, not just the first.

## 3. One schema, three uses

The input and output schemas (Zod or the framework's) are the single source for:
1. validation at runtime (`backend-structure` section 3),
2. the TypeScript types the web and mobile apps use (shared package, or generated),
3. the **OpenAPI 3.1 document** (generated from the schemas, e.g. `zod-openapi` or the framework's
   generator), served at `/openapi.json` in non-production or published with the docs.

A change that breaks the schema fails the type check in every client in the same repo, and
Schemathesis fuzzes the API from the OpenAPI document (`api-and-release-testing`).

## 4. Lists: pagination, filters, sorting

- Every list is paginated with a default and a **maximum** page size (for example 20 and 100);
  never return an unbounded list.
- **Cursor pagination** for feeds and anything that changes while people page through it:
  `GET /bookings?limit=20&cursor=<opaque>` returning `{ "data": [...], "nextCursor": "..." |
  null }`. Offset pagination (`page=3`) only for small, stable admin tables.
- Filters as query parameters with allowlisted fields (`?status=confirmed&from=2026-11-01`);
  sorting with an allowlisted field and direction (`?sort=-createdAt`); never pass raw input into
  `ORDER BY`.
- Large exports run as a background job and return a link (`backend-reliability`).

## 5. Caching headers and concurrency

- Public, shared data: `Cache-Control: public, max-age=60, stale-while-revalidate=300` (tune per
  endpoint, `backend-latency`). Per-user data: `Cache-Control: private, no-store` unless it is safe
  to cache in that user's browser.
- `ETag` on resources that clients re-read: return `304 Not Modified` for `If-None-Match`.
- **Lost updates:** for records two people may edit, require `If-Match: <etag>` (or a `version`
  field) on `PATCH`, and return `412` when it changed in between.

## 6. Versioning and change

- **Additive changes are free:** new endpoints, new optional fields, new enum values that clients
  ignore safely.
- **Breaking changes need a new version:** removing or renaming a field, changing a type or
  meaning, making an optional field required. Use a path version (`/v2/bookings`) or a header
  version; one choice per API.
- Mobile apps stay installed for months: keep an old version working until the app versions using
  it are gone (check analytics), and force-update only for security.
- **Retiring an endpoint:** send `Deprecation: @<unix time>` (RFC 9745) from the day it is
  deprecated, and `Sunset: <HTTP date>` (RFC 8594) for the day it stops; the Sunset date is never
  earlier than the Deprecation date. Add a `Link` header to the replacement's docs.

## 7. Review checklist (Omhar)

- [ ] Names, methods and status codes follow section 1.
- [ ] Every error is `application/problem+json` with a stable `code` and `requestId`.
- [ ] Schemas generate the validation, types and OpenAPI.
- [ ] Every list has a maximum page size; filters and sorts are allowlisted.
- [ ] Caching and ETag headers set on purpose; `If-Match` where edits can collide.
- [ ] No breaking change without a new version; deprecations carry Deprecation and Sunset headers.

Sources (checked 24 October 2026): [RFC 9457 Problem Details for HTTP APIs](https://rfc-editor.org/rfc/rfc9457)
(July 2023, obsoletes RFC 7807); [RFC 9745 The Deprecation HTTP Response Header Field](https://www.rfc-editor.org/rfc/rfc9745.html)
(March 2025); [RFC 8594 The Sunset HTTP Header Field](https://www.rfc-editor.org/rfc/rfc8594.html);
[OpenAPI Specification](https://spec.openapis.org/oas/latest.html).
