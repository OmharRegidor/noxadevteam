---
name: scaling-foundations
description: "This skill should be used by Bryl when planning how a system handles its busiest moment, by Omhar when building any server that may run as more than one copy, and by Gab when setting up hosting, load balancers, autoscaling and deploys. Covers the system design basics under every architecture - latency against throughput, sizing for the peak with simple maths, scaling up or out, stateless servers (sessions, tokens, files), how a load balancer picks a server and checks its health, spares for anything every request depends on, planned traffic spikes such as a flash sale, and deploys without downtime (rolling, blue-green, gradual). Triggers on 'load balancer', 'stateless', 'sticky session', 'session store', 'horizontal scaling', 'vertical scaling', 'autoscaling', 'flash sale', 'traffic spike', 'peak traffic', 'throughput', 'capacity', 'napkin math', 'single point of failure', 'failover', 'zero downtime', 'rolling deploy', 'blue-green'."
---

# Scaling Foundations

`growth-plan` decides what a project may use at its size. This skill explains how those pieces work
and how to build with them. Sections 1 and 2 apply to every project with a server. Sections 3 to 6
are mostly the host's job on Vercel, Netlify or Supabase: know what the host does, and build only
what it does not.

**Severity:** state kept in one server's memory or disk that users would lose is **P1**. A known
spike with no plan is **P1**. Load balancers or spares built by hand above the growth stage are
**P2** "over-built for the stage".

## 1. Stateless servers

A server keeps nothing that must outlive the request, so any copy can answer any request and any
copy can be lost.

| State | Where it goes |
|---|---|
| Login | signed token in an `HttpOnly` cookie, or a shared session store |
| Cart, drafts, revoked logins | the database, or a shared store (Redis) from the stage that allows one |
| Uploads, generated PDFs and images | object storage, served through a CDN |
| Rate limit counters, locks, job lists | a shared store or the database, never a variable in the process |

- **Token or session store:** a token needs no lookup but is hard to cancel early. A Supabase access
  token lasts 1 hour by default; to refuse it right after sign-out, check that its `session_id` still
  exists. Use tokens for identity, and check the database for anything that must change at once
  (role removed, account blocked).
- **Local disk:** on Vercel only `/tmp` is writable, and it is gone when the instance stops.
- **Sticky sessions** (the load balancer pins a user to one server) are a stopgap for old apps: when
  that server dies, its users lose their state. Never plan a new app on them.
- **Test:** run two copies, log in on one, then send the next request to the other.

## 2. Latency, throughput and simple maths

- **Latency** is time per request. **Throughput** is requests per second. More servers raise
  throughput; they do not make one request faster on an idle system.
- **Requests in flight = throughput × latency.** 50 requests a second at 0.2 s is 10 at once. Use it
  to size connection pools and workers.
- **Busy servers slow down sharply,** because requests queue. Plan for about 70% busy at the peak,
  and prove the real limit with a load test (`performance-testing`).
- **Fan-out:** a page that waits for 10 calls, each slow 1% of the time, is slow about 10% of the
  time. Make fewer calls, or show the page without the slow part. Judge by p95 and p99, never the average.
- **Batching** trades latency for throughput: right for logs, imports and analytics, wrong for a
  user waiting on a click.
- **Size for the peak:** requests a second at the busiest moment (`growth-plan` section 1) × 2 to 3.
  Show the sum in the plan.

## 3. Scale up, then out

- **Up** (a bigger machine or plan): no code change, so try it first, above all for the database.
  Limits: there is a biggest machine, and it is still one machine.
- **Out** (more copies): needs section 1 and a load balancer. Keep at least 2 copies when downtime matters.
- App servers scale out easily; the database does not. Before adding copies, check that the database
  and its connection limit can take the extra load (`database-and-migrations` section 5).

## 4. Load balancing

- **Round robin** (each server in turn) fits equal servers and similar requests. **Weighted** fits
  servers of different sizes. **Least outstanding requests** fits requests of very different cost.
- Least-busy routing has a trap: a broken server that fails fast looks idle and attracts traffic.
  Health checks and error alerts must catch it.
- **Layer 4** forwards connections by address and port. **Layer 7** reads the HTTP request, so it can
  route by path or host and handle HTTPS. Web apps normally want layer 7.
- **Health checks** use `/health/ready` (`backend-reliability` section 6). A server leaves the pool
  after several failures in a row and returns when it passes.
- **No single point of failure:** anything every request depends on (load balancer, database, cache,
  DNS) has a spare or a written, accepted risk. Managed services usually include failover; check the
  plan the project pays for. A spare never tested is not a spare.

## 5. Spikes you know are coming

Autoscaling reacts after the load arrives, and new servers need time to start. For a launch, a sale
or a big broadcast:

1. Get the date, the expected users and the busiest minute from the client.
2. Raise capacity before the start (scheduled scaling, or a bigger database plan for the day).
3. Warm the caches, and load test the main path at the expected peak.
4. Protect the core: queue slow work, rate limit, and switch off heavy extras with a flag.
5. Keep stock and payments safe under a rush (`database-and-migrations` section 4).
6. Watch it live, then scale back down.

On serverless hosts the functions scale by themselves; the database and outside API limits are what break.

## 6. Deploys without downtime

- **Rolling:** one server at a time: stop sending it new requests, let current ones finish (drain),
  update, pass the health check, rejoin. Set the drain time to the slowest normal request; AWS
  load balancers default to 300 s.
- **Blue-green:** start the full new version beside the old one, switch all traffic, switch back if
  it fails. Vercel promotes and rolls back this way.
- **Gradual:** a small share of users first, then more. Use it for risky changes at the Busy stage.
- Old and new versions run together for a while, so every database change works with both
  (`database-and-migrations`). A rollback restores code, not data or environment variables.

## 7. Report

```
Scaling: stateless ✓ | state found: <where> · peak <req/s> × <2-3> = <req/s> · in flight <n>
Copies: <host scales | n> · single points of failure: none | <item: spare or accepted risk>
Known spikes: none | <date, plan> · deploy: rolling | blue-green | gradual · rollback: <how>
```

Sources (checked 24 December 2026):
[Google SRE book: load balancing](https://sre.google/sre-book/load-balancing-datacenter/) and
[cascading failures](https://sre.google/sre-book/addressing-cascading-failures/);
[AWS target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html);
[AWS scheduled scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-scheduled-scaling.html);
[Vercel runtimes](https://vercel.com/docs/functions/runtimes), [Instant Rollback](https://vercel.com/docs/instant-rollback)
and [Rolling Releases](https://vercel.com/docs/rolling-releases);
[Supabase sessions](https://supabase.com/docs/guides/auth/sessions).
