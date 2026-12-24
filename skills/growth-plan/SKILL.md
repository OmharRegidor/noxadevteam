---
name: growth-plan
description: "This skill should be used by Bryl when planning any project or feature with a server or saved data, by Omhar and Gab when choosing hosting, database, caching, queues and monitoring, and by any agent reviewing an existing project, so every project is built for the size it really is and has a written path for when it grows. Sets one growth stage from the expected users and busiest moment (Starter up to 1,000 users, Growing up to 10,000, Busy up to 100,000, Large above that), lists what that stage uses and what it must not use yet, keeps a few cheap open doors so growing later is a settings change and not a rewrite, names the measured signs that it is time to move up, and explains every choice in plain words with a monthly cost range. Stops over-engineering: anything above the stage is a finding. Triggers on 'scale', 'scalability', 'how many users', '10k users', 'over-engineering', 'over-engineered', 'what infra', 'will it handle', 'future-proof', 'maintainability', 'growth plan', 'traffic spike'."
---

# Growth Plan

Build for the size the project is now, write down what changes at the next size, and explain both
in plain words. A small app with big-app machinery is slower to build, costs more each month and
breaks in more places. A small app with no growth path gets rewritten in a panic.

**Who:** Bryl sets the stage in the plan and puts the growth box on the plan page. Omhar (server,
database) and Gab (hosting, deploys, monitoring) build only what the stage lists. Custodio's
security rules apply at every stage; the stage never lowers them. On `/noxadevteam` reviews, Omhar
names the project's current stage, anything over-built, and anything missing for the stage.

**Severity:** a Stage 1 item missing (no backups, no error alerts) is **P1**. Something built above
the stage without a written reason is **P2** "over-built for the stage": remove it or write why.
A sign to move up that is already showing, with no plan, is P1.

## 1. Pick the stage

Ask (the grill's Size question) for: users at launch, users in 12 months, and the busiest moment
(for example "all staff log in at 8 am", "a sale at 9 pm"). Pick the stage from the **12-month**
number. When the user does not know, pick Starter and say so.

| Stage | Users (12 months) | Busiest moment, about | Plain name for the user |
|---|---|---|---|
| **1 Starter** | up to 1,000 | under 5 requests a second | "Small" |
| **2 Growing** | 1,000 to 10,000 | 5 to 50 requests a second | "Growing" |
| **3 Busy** | 10,000 to 100,000 | 50 to 500 requests a second | "Busy" |
| **4 Large** | above 100,000 | above 500 requests a second | "Large" |

Rough maths for the user (show it, it builds trust): of all users, about 10 to 30% come on a
normal day; about 10 to 20% of a day's visits land in the busiest hour; each visit makes about 10
to 30 requests. 1,000 users is about 200 a day, about 40 in the busiest hour, under 1 request a
second. Users are not the only measure: move the stage up one when the busiest moment, the data
(for example millions of rows, large files, video) or a contract (an uptime promise to a client)
is bigger than the user count suggests. Never move it up for "maybe one day".

## 2. What each stage uses

This list fits any app. `app-blueprints` adjusts it to the kind of app (shop, SaaS, chat, video), names
the rules it may never break and what gives way first.

Tools are examples from the team's usual stack (Next.js, Supabase, Vercel); use the project's own
equivalents. **Check the live pricing and limits page before writing a cost or a limit** (`tech-trial`
section 1); never quote prices from memory.

**Every stage (the maintainability floor):** folders by feature (`backend-structure`); a README
that says how to run, test and deploy; config from environment variables, checked at start;
database changes as migrations in git (`database-and-migrations`); CI that runs lint, types and
tests; one-command deploy with a way back; backups that are on **and** restored once as a test;
error alerts to a person; Custodio's security rules.

**Stage 1 Starter (up to 1,000 users)**
- One app, one managed Postgres database, the host's built-in CDN. Hosting and database on low
  plans, but on a plan that keeps backups and does not pause when idle (free plans may pause or
  have no backups; check).
- Background work (emails, reminders) with the host's scheduled jobs or a simple database table
  of jobs. File uploads to the database provider's storage.
- Monitoring: free error tracking (for example Sentry) and one uptime check.
- **Not yet:** Redis or another cache server, queues or Kafka, read copies of the database,
  microservices, Kubernetes, several regions, load balancers you run yourself, CQRS or event
  sourcing, a self-hosted database, a home-made login system.

**Stage 2 Growing (1,000 to 10,000 users)**
- Everything in Stage 1, plus: the database on a paid plan with daily backups; a connection
  pooler for serverless (Supavisor in transaction mode, `database-and-migrations`); indexes for
  every slow query, proven with EXPLAIN.
- Caching in the framework and CDN first (`rendering-strategy`), not a cache server.
- A managed job service for retries (for example Inngest, Trigger.dev or Upstash QStash) once
  emails, webhooks or payments must not be lost (`backend-reliability`).
- Rate limits on public and login endpoints; a staging copy of the app; a dashboard for errors,
  speed (p95) and database load; a load test of the main path at 2 times the busiest moment
  (`performance-testing`).
- **Not yet:** microservices, Kubernetes, Kafka, several regions, read copies (unless measured).

**Stage 3 Busy (10,000 to 100,000 users)**
- Everything in Stage 2, plus, each only when measured: a cache server (Redis or Upstash) for hot
  reads, rate limits and sessions; a read copy of the database for heavy reports; a separate
  worker for long jobs; images and video through object storage and a CDN.
- Point-in-time database recovery; tracing (OpenTelemetry); written uptime and speed targets
  (SLOs) with alerts; safe releases (feature flags, a small first rollout); a monthly cost check.
- Still one codebase (a modular monolith). **Not yet:** microservices for their own sake,
  Kubernetes unless the team already runs it, several regions unless users are on several
  continents.

**Stage 4 Large (above 100,000 users)**
- Not a default. Bryl writes a separate scaling plan with `system-design-patterns` from real
  measurements: which one or two parts to split out, several regions, a dedicated database
  person or provider support plan. The user approves it as its own project.

## 3. Open doors (cheap now, saves a rewrite later)

Build these at every stage; each costs almost nothing today:
- The app keeps nothing in its own memory between requests (sessions and files go to the
  database or storage), so a second copy of the app can run later.
- All database access in one layer (repositories), so a cache or a read copy can be added in one
  place.
- Background work behind one small function (`enqueue(job)`), so a table of jobs can become a job
  service without touching features.
- IDs that do not reveal counts (UUID or similar); timestamps in UTC; money in whole cents.
- Settings from environment variables; no hardcoded URLs or limits.
- Each customer's data marked from day one when several businesses share the app
  (`data-modeling-and-lifecycle`), even with one customer.

Open doors are not features: never build the cache, the queue or the second region "to be ready".

## 4. Signs it is time to move up

Move up only on a sign that is **measured**, or on a known event (a launch, a big client, a sale).
Gab's monitoring watches for these; when one shows, Bryl writes the next-stage plan.

| Sign | Means |
|---|---|
| Users above 70% of the stage's top number | plan the next stage now |
| Database busy (CPU or connections) above 70% for 15 minutes or more at the busiest time, most days | add the pooler, indexes, or a bigger plan before anything else |
| p95 speed over its target for 7 days | find the slow part first (`backend-latency`); add a cache only if reads are the cause |
| Lost or late emails, webhooks or payments | add the managed job service (Stage 2) |
| The monthly bill grows faster than users | check the cause before adding anything |
| A client asks for an uptime promise or a security review | plan Stage 3 items for that promise |

The first fix is usually the cheapest one: an index, a bigger plan, caching in the framework.
New machinery comes last.

## 5. Write it down

**In `plan.md`**, section `## Growth stage (growth-plan)`:

```
Stage: 1 Starter | 2 Growing | 3 Busy | 4 Large, because <users now / in 12 months / busiest moment>
Uses: <each piece of infra, one line, with its job>
Not yet: <items from the stage's "Not yet" list this project might be tempted by>
Open doors: <the section 3 items this build adds>
Move up when: <the 2 or 3 signs that matter most for this project>
Monthly cost: <range at launch and at the top of the stage, checked on <date>>
```

**On the plan page**, the "How it grows" box, in plain words, for example:

> **Size now: Small (up to 1,000 users).** One app and one database is enough; your busiest
> moment is under 1 request a second. **What we are not building yet:** extra servers, a cache
> server, a job queue. They would add cost and things that can break, for no gain at this size.
> **When to grow:** when you pass about 700 users, or the database is busy most evenings, we
> upgrade the database plan and add a job service. **About $<x> to $<y> a month now** (checked
> on <date>). **What you do:** <for example "pick the paid database plan before launch">.

**In `.noxa/memory/codebase-map.md`**, a `Growth stage` line (stage, date, reason), so later runs
build to the same stage; and a line in `decisions.md` whenever the stage changes.

## 6. Report

```
Growth: stage <n> <name> (<users 12 mo>, busiest <req/s>) · floor ✓ · over-built: none | <items>
Open doors ✓ · signs to move up: <list> · cost/month <range> (checked <date>)
```
