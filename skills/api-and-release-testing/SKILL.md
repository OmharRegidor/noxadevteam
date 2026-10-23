---
name: api-and-release-testing
description: This skill should be used by Franco whenever a build adds or changes an API, and by Franco and Gab around every deploy - API tests generated from the OpenAPI schema with Schemathesis, hand-written API tests for each endpoint's success, validation, auth and permission cases, contract tests between front end and back end (shared schemas, or Pact when teams are separate), webhook tests, a smoke test right after every deploy, scheduled checks on the live site, and a rollback check. Triggers on 'API testing', 'endpoint tests', 'OpenAPI', 'Swagger', 'Schemathesis', 'contract testing', 'Pact', 'webhook test', 'smoke test', 'post-deploy check', 'synthetic monitoring', 'uptime check', 'release checklist', 'rollback'.
---

# API and Release Testing

Screens are only one client of an API; attackers, mobile apps and other systems call it directly.
And a build that passed every test can still break when it meets production.

**Who:** Franco writes and runs the API tests and the smoke test; Gab wires the smoke test into the
deploy and sets up the live checks; Omhar keeps the schema current. Severity: an endpoint that
returns wrong data, 500s on valid input or skips a permission check is **P1** (P0 for money, data
of other users, or auth); a failed smoke test after deploy means **roll back first**, then fix.

## 1. API tests (every new or changed endpoint)

For each endpoint, at least:

| Case | Expect |
|---|---|
| Valid request | the right status, a body matching the schema, the right data saved |
| Invalid input (missing field, wrong type, too long, unknown enum) | 400 or 422 with a clear message, nothing saved |
| No login | 401 |
| Logged in as a user who must not access it (another user's record, a non-admin on an admin route) | 403 or 404, nothing leaked |
| Repeated request with the same idempotency key | the same response, one effect (Custodio pillar 5) |
| Over the rate limit | 429 with `Retry-After` |
| Not found | 404 |

Write them as integration tests against a real test database (`test-strategy` section 3), with
the project's runner or Playwright's `request` fixture.

## 2. Schema-based fuzzing (Schemathesis)

When the API has an OpenAPI (Swagger) schema, let a tool generate hundreds of requests from it,
including edge values, and check every response against the schema and for server errors:

```
uvx schemathesis run http://localhost:3000/openapi.json --header 'Authorization: Bearer <test user token>'
```

(For a local schema file: `uvx schemathesis run ./openapi.yaml --url http://localhost:3000`.)
A 500, a response that breaks its own schema, or a crash is a finding. Run with a test user's
token, against a local or staging server, never production. No schema yet: suggest one in the
plan for any API that other clients will use.

## 3. Contract tests (front end and back end agree)

- **Same repository (most projects):** the request and response shapes live in one shared schema
  (Zod or TypeScript types used by both sides, or types generated from OpenAPI). A change that
  breaks the shape fails the type check, which is the contract test.
- **Separate teams or a mobile app on its own release cycle:** consumer-driven contract tests with
  Pact. The app records what it needs from the API; the API's CI checks it still provides it.
  An old app version still in the store must keep working: never remove or rename a field it uses
  without a new API version.

## 4. Webhooks and outside services

- Test that webhook handlers reject a bad signature (401), accept a valid one, and ignore a
  repeated event id.
- Use the provider's test tools (Stripe CLI `stripe trigger <event>`, test-mode keys) rather than
  hand-built payloads where possible.
- Test the failure path: the outside service is slow or returns 500, and the app shows a clear
  message and retries safely.

## 5. Release checks (every deploy)

**Before deploy:** quality gate passed, migrations reviewed (reversible or with a backup taken),
environment variables present in the target (names only, never values), feature flags set.

**Smoke test right after deploy** (Gab runs it automatically against the new URL; a failure stops
the release or rolls it back):
- [ ] Home and the main pages return 200 and render their main content.
- [ ] Login works with a test account.
- [ ] The main journey's first critical step works (search, add to cart, open a booking form)
      without creating real orders or sending real messages.
- [ ] An API health endpoint returns 200, and confirms the database connection.
- [ ] No new errors in the error tracker in the first minutes.

Write it as a short Playwright spec tagged `@smoke`, so the same file runs locally, in CI and
after deploy (`npx playwright test --grep @smoke` with the deployed `baseURL`).

**Rollback check:** the team knows the one command or button that returns to the previous
version, and has used it once on staging. Database changes that cannot be reversed are flagged
in the plan before release.

## 6. Live checks (after launch, Gab)

- **Uptime:** the home page and the health endpoint checked every 1 to 5 minutes from outside
  (the host's monitor, UptimeRobot, Better Stack, or Checkly).
- **Scheduled journey check:** the `@smoke` spec runs on a schedule (every hour or day) against
  production with a test account, when the client agrees.
- **Alerts** go to someone who will act (the client's chosen channel), with the error and the
  failing step.
- With the user's agreement, Gab can watch a release with `/loop` (`goal-and-loop`).

## 7. Report

```
API: <n> endpoints · cases per endpoint ✓ · Schemathesis <n> requests, <n> failures | no schema
Contract: shared types ✓ | Pact ✓ | n/a · Webhooks ✓/n/a
Release: smoke ✓/✗ after deploy · rollback tested ✓/✗ · live checks: uptime ✓ journey ✓/not set
```

Sources (checked 24 October 2026): [Schemathesis quick start](https://schemathesis.readthedocs.io/en/stable/quick-start/);
[Pact](https://docs.pact.io); [Playwright API testing](https://playwright.dev/docs/api-testing);
[Stripe CLI](https://docs.stripe.com/stripe-cli).
