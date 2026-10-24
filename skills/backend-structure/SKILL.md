---
name: backend-structure
description: This skill should be used by Omhar whenever he starts, extends or reviews a backend (Node/TypeScript route handlers, Next.js server code, Express, Hono, Fastify, NestJS, or the same ideas in Python or Go), so the code is organized, easy to change and easy to hand over - folders by feature, thin routes, validation at the edge, business logic in services, data access in repositories, imports that only point inward (enforced by a lint rule), one typed error hierarchy, configuration from validated environment variables (Twelve-Factor), small functions and files, and written decision records and a runbook. Triggers on 'backend structure', 'folder structure', 'project structure', 'clean architecture', 'layered architecture', 'hexagonal', 'service layer', 'repository pattern', 'maintainable backend', 'refactor the API', 'spaghetti code', 'config', 'environment variables', 'ADR', 'architecture decision record'.
---

# Backend Structure

A backend is easy to maintain when anyone can guess where a piece of code lives, and when a change
in one feature cannot quietly break another.

**Who:** Omhar builds to it and reviews against it; Bryl uses the layout in the plan's Backend
breakdown. Severity: business logic in a route handler, a database call from a route or UI, or an
import that breaks the direction rule is **P2**; a circular dependency or config read without
validation in production code is P1.

## 1. Folders by feature

Group by what the code is about, not by what kind of file it is:

```
src/
  modules/
    bookings/
      bookings.routes.ts       # HTTP: parse, call the service, map to a response
      bookings.schema.ts       # input and output schemas (Zod), types inferred from them
      bookings.service.ts      # business rules; no HTTP, no SQL
      bookings.repository.ts   # data access only
      bookings.errors.ts       # the feature's typed errors
      bookings.test.ts
    payments/
    users/
  shared/
    db/  http/  errors/  logger/  config/
  server.ts
```

In a Next.js app, route handlers and server actions are the "routes" layer and import from
`src/modules/<feature>`; keep business logic out of `app/`. An existing project keeps its own
layout when it is consistent; apply these rules inside it rather than moving everything.

## 2. The layers and the one rule

| Layer | Does | Never does |
|---|---|---|
| Route / handler / server action | auth check, parse and validate input, call one service function, map the result or error to HTTP | business rules, SQL, calling other routes |
| Service | the business rules, transactions, calls to repositories and outside clients | read `req`/`res`, know about HTTP status codes |
| Repository | queries and mapping rows to domain types | business decisions |
| Clients (`shared/http`, integrations) | talk to outside APIs with timeouts and retries (`backend-reliability`) | business decisions |

**The direction rule:** routes import services; services import repositories, clients and shared
code; nothing imports a route; features talk to each other only through the other feature's
service (its public functions), never its repository or tables. Enforce it with a lint rule
(`eslint-plugin-boundaries` or `dependency-cruiser`) in the quality gate; no circular imports.

## 3. Typed boundaries

- Every input (body, query, params, headers, webhook payload, queue message, env var) is parsed by
  a schema at the edge (Zod, Valibot, or the framework's validator). Inside, code trusts the types.
- Types come from the schemas (`z.infer`), so the validation and the type cannot drift.
- Database row types are not API response types: map between them in the repository or service,
  so a new column never leaks into the API by accident.
- TypeScript strict, no `any` (`typescript-best-practices`).

## 4. Errors

- One base error class with a stable `code`, a safe `message`, and an HTTP mapping kept in one
  place (`shared/errors`): `NotFoundError`, `ValidationError`, `ConflictError`, `ForbiddenError`,
  `RateLimitedError`, and feature errors that extend them.
- Services throw typed errors (or return a Result type, one choice per project); the HTTP layer
  maps them to the `api-design-standard` error format. Unknown errors become a 500 with a
  reference ID, logged with the stack, never shown to the user.
- No `catch` that swallows an error silently; no `console.log` in server code (use the logger).

## 5. Configuration (Twelve-Factor)

- All configuration comes from environment variables, read and validated once at startup
  (`shared/config` with a Zod schema); the app refuses to start when a required value is missing.
- Code reads `config.x`, never `process.env.X` scattered in files.
- The same build runs in every environment; only the environment variables differ.
- Secrets follow `secret-safety`; a `.env.example` lists every variable name with no values.

## 6. Size and naming

- Functions under about 50 lines; files under the `file-size-guard` limits; a service with more
  than about 10 public functions is split.
- Names say what the code does in the business's words (`cancelBooking`, not `handleUpdate2`).
- Dead code removed (`dead-code-detector`); no commented-out blocks.

## 7. Written down

- **README per service** (or one for a small app): how to run it, the environment variables, the
  main modules, how to run tests and migrations.
- **Decision records** (`docs/decisions/NNNN-title.md`, the team's `.noxa/memory/decisions.md`
  for pipeline runs): context, decision, alternatives, consequences, for every choice someone will
  later ask "why?" about (database, queue, auth provider, caching).
- **Runbook** (`docs/runbook.md`): how to deploy, roll back, rotate keys, restore a backup, and
  what each alert means (`cloud-and-privacy` section 3).

## 8. Review checklist (Omhar)

- [ ] Code in the right feature and layer; no business logic in routes; no SQL outside repositories.
- [ ] The direction lint rule passes; no circular imports.
- [ ] Every input parsed by a schema; types inferred from schemas.
- [ ] Errors typed and mapped in one place; nothing swallowed.
- [ ] Config read once and validated.
- [ ] README, decision record and runbook updated for what changed.

Sources (checked 24 October 2026): [The Twelve-Factor App](https://12factor.net) (open-sourced for
an update in November 2024; the original factors remain the reference); [eslint-plugin-boundaries](https://github.com/javierbrea/eslint-plugin-boundaries);
[dependency-cruiser](https://github.com/sverweij/dependency-cruiser).
