---
name: system-design-patterns
description: Pick a web/backend/data architecture for a project. Returns selected pattern + reference projects + diagram + why it matters + scaling roadmap + maintenance playbook + anti-patterns + cost shape. Use when designing a new system, cloning a known product, modeling after an existing site (URL or screenshot), or making architectural decisions during /noxa-build Phase 1.
---

# System Design Patterns

## When to invoke

First read the project's growth stage (`growth-plan`) and its blueprint (`app-blueprints`). Starter and Growing projects (up to
10,000 users) use a single app and one managed database; use this catalog for Busy and Large
stages, or when the brief has a real reason for something bigger.

- Solo /bryl for architecture Q&A (e.g. "/bryl clone Twitter for 100k users")
- /noxa-build Phase 1 when the feature requires architectural decisions (not every feature needs this — only architecturally novel work)
- Anywhere Bryl is asked "what's the right architecture for X?"

---

## Step 0 — Identify the input mode

Four input modes. Identify which one applies BEFORE invoking the catalog:

### Mode A — Named product
Prompt example: `"clone Twitter for 100k users"`
Action: jump directly to the Reference project map (Step 3). Use the entry's primary pattern as the starting point; refine with the decision rubric (Step 1) for the user's specific scale/team/etc.

### Mode B — URL
Prompt example: `"design like https://posthog.com"` or any URL.
Action:
1. WebFetch the URL.
2. Extract signals from the page:
   - **What does the product do?** (landing copy, feature list)
   - **What are the load-bearing UX patterns?** (dashboard, real-time chart, infinite scroll, checkout, auth, video)
   - **Architecture signals from observable UX:**
     - Live data updates → websockets / SSE → event-driven candidate
     - Charts of time-series data → time-series DB
     - Multi-vendor marketplace → multi-tenant SaaS
     - Heavy media (video, audio, images) → CDN-heavy + transcoding pipeline
     - Collaborative editing → CRDT / OT
     - Geographic features (map, dispatch) → geo-sharding
3. Classify the product into a catalog category, then map to closest pattern OR closest reference project.
4. Continue to Step 1 (decision rubric).

**Caveat:** treat URL-derived classification as a hypothesis, not a verdict. State assumptions in the output.

### Mode C — Screenshot
Prompt example: `"[image] I want a website like this"`
Action: Use vision to extract observable UX patterns from the image. Lower confidence than Mode B (can't see signup flow, network calls, DOM). If a critical pattern signal is ambiguous, ask ONE follow-up question (e.g. "Is the data updating in real-time, or only on page load?").

### Mode D — Description
Prompt example: `"a recipe-sharing site with real-time chat"`
Action: No external source. Apply the decision rubric (Step 1) directly on the described features.

---

## Step 1 — Decision rubric

Read the prompt for these 4 dimensions. INFER when explicit. ASK ONE focused question only if a critical dimension is missing AND would change the answer.

| Dimension | Inferable signals | Typical values |
|---|---|---|
| **Target scale** | "MVP", "1M users", "internal tool" | 10k / 100k / 1M / 10M |
| **Team size** | "solo project", "small team", "20 engineers" | 1-3 / 4-10 / 10+ |
| **Consistency** | "billing", "social feed", "chat" | eventual / strong / mixed |
| **Budget tier** | "lean", "side project", "VC-funded" | lean / standard / unconstrained |

If you have to ask, use AskUserQuestion with the most discriminating dimension first (almost always: target scale).

State the inferred dimensions explicitly in the output so the user can catch wrong assumptions.

---

## Step 2 — Pattern catalog

20 patterns, in the order from the research digest. Per-pattern entry uses this template:

### Monolith
**Definition:** A single deployable unit where all application logic — web, business, data access — runs in one process. The canonical starting architecture for new systems.
**Status (May 2026):** STILL_MAINSTREAM — Amazon Prime Video's 2023 reversion from microservices reignited the conversation; monolith-first is now an accepted default, not a shame. The key question is "when to split," not "why aren't you already split."
**When to pick:**
- Team under ~10 engineers
- Domain boundaries not yet understood
- MVP or early product needing fast iteration
- Internal tools, admin panels, low-complexity workflows
**When NOT to pick:**
- Multiple teams need independent deploy cadences for different domains
- Any single component has radically different scaling requirements (e.g., a video transcoder bolted onto a CRUD app)
- Regulatory isolation required between modules
**Scaling path:**
- **10k users:** Single app server, managed Postgres, CDN for static assets. Do NOT add microservices.
- **100k users:** Add read replicas; introduce a Redis cache layer; move background jobs to a queue worker. Still one deployable.
- **1M users:** Consider extracting one or two high-load modules (media upload, search) as separate services. Add horizontal app server scaling.
- **10M users:** Full modular decomposition likely warranted; begin planning microservices extraction by domain boundary.
**Maintenance gotchas:** Long build/test cycles as codebase grows; merge conflicts in shared code; one bug can take down everything; deployment coupling across teams.
**Anti-patterns specific to this:** "Big ball of mud" — skipping internal module boundaries so every part depends on every other; database-as-integration-bus (other services query your DB directly).
**Reference projects using it:** Shopify (canonical modular monolith at scale), Reddit (long-running Rails monolith), early Instagram, early GitHub

---

### Modular Monolith
**Definition:** A single deployable artifact where internal modules have explicit contracts, no shared data access, and enforced boundaries — but no network hops between them. Single process; multiple logical services.
**Status (May 2026):** ACTIVE (rising) — In 2025 the modular monolith crossed from "alternative" to "serious competitor." 89% of orgs have adopted microservices but many are selectively reversing specific services back into structured monoliths. Strongly favored for teams under ~20 engineers or domains still in flux.
**When to pick:**
- Team of 4–20 engineers who want domain separation without distributed system complexity
- Domain is understood but not fully stable — modules may still shift
- You want microservices benefits (isolation, clear ownership) without the ops overhead
**When NOT to pick:**
- Teams > 20 engineers with genuinely independent deploy requirements
- Modules have radically different runtimes or language requirements
- One module's traffic dwarfs all others (extraction becomes urgent, not optional)
**Scaling path:**
- **10k users:** Identical to monolith. Enforce module boundaries from day one.
- **100k users:** Add read replicas, cache, async job queue. Module boundaries now make extraction easier if needed.
- **1M users:** Extract the 1–2 highest-load or highest-change-frequency modules as separate services. The rest stays modular monolith.
- **10M users:** Proceed with selective extraction; each module is a candidate microservice, transition is gradual and guided by load data.
**Maintenance gotchas:** Module boundary enforcement requires discipline (code review, linting rules, architecture tests); easy to "cheat" and import across boundaries; shared DB schema creep.
**Anti-patterns specific to this:** Allowing cross-module direct DB access; skipping the explicit contract layer ("it's all one codebase anyway"); treating it as a stepping stone and never maintaining boundaries.
**Reference projects using it:** Shopify (primary reference), Reddit (in transition), Airbnb (early SOA phase)

---

### Microservices
**Definition:** Application decomposed into independently deployable services, each owning its own data store, communicating via APIs or messages. Each service scales independently.
**Status (May 2026):** STILL_MAINSTREAM (with caution) — Remains the default for large-scale systems with multiple independent teams. However, the discourse in 2025 shifted strongly toward "microservices when justified" — premature decomposition is now labeled an anti-pattern in mainstream engineering writing. Teams with fewer than 5–10 engineers routinely cited as the wrong context.
**When to pick:**
- Multiple teams (10+ engineers) needing independent deploy cadences
- Genuinely independent scaling requirements per domain
- Regulatory or security isolation required between modules
- Proven domain boundaries after monolith phase
**When NOT to pick:**
- Fewer than 10 engineers — distributed overhead costs more than it saves
- Domain boundaries still unclear — extraction locks in wrong boundaries
- No investment in observability, CI/CD, and service mesh — ops cost will be prohibitive
**Scaling path:**
- **10k users:** You don't need microservices yet. Do not start here.
- **100k users:** Justified only if specific modules have proven scaling bottlenecks or team has split. Extract conservatively (2–5 services).
- **1M users:** Microservices appropriate for high-traffic domains. Invest in API gateway, service mesh, distributed tracing.
- **10M users:** Full microservices with cell-based isolation per tenant/region. 50+ services require service mesh and automated canary deployments.
**Maintenance gotchas:** Distributed debugging is hard; network failures between services; data consistency across services; deployment complexity multiplies with service count; API versioning discipline required.
**Anti-patterns specific to this:** Chatty services (10 synchronous hops per request); distributed monolith (services share DB or are tightly coupled); no circuit breakers on inter-service calls; microservices without a CI/CD pipeline per service.
**Reference projects using it:** Discord (Elixir services + Go services), GitHub (Gitaly + Actions), Uber (5,000+ services), Airbnb (hundreds of services)

---

### Serverless / FaaS
**Definition:** Functions or applications deployed without managing servers; compute scales to zero and provisioned per invocation. Includes FaaS (Lambda, Cloud Functions) and managed platform stacks (Vercel, Supabase, Cloudflare ecosystem).
**Status (May 2026):** ACTIVE (maturing) — Serverless evolved past simple FaaS into full application architectures. Stateful serverless (Durable Objects, Temporal workflows) is a 2024–2025 shift enabling workflows previously only viable in container fleets. Cold start latency is still the canonical pain point but less severe on major platforms.
**When to pick:**
- Spiky, unpredictable traffic (pay per invocation, not idle capacity)
- Event-triggered workloads (file upload processing, webhooks, scheduled jobs)
- Small teams wanting to minimize ops burden
- Edge-latency-sensitive paths (Cloudflare Workers, Vercel Edge)
**When NOT to pick:**
- Sustained, high-throughput, latency-sensitive workloads (cold starts hurt; containers are cheaper at sustained RPS)
- Long-running processes (> 15 min per invocation without Durable Objects)
- Without an observability budget — serverless debugging is harder, not easier
**Scaling path:**
- **10k users:** Serverless is a great starting point — zero idle cost, minimal ops.
- **100k users:** Watch cold start frequency; consider provisioned concurrency for hot paths. Observability becomes mandatory.
- **1M users:** Evaluate hybrid: serverless for async/spiky paths, containers for sustained throughput. Egress costs surface here.
- **10M users:** Likely hybrid at this scale; serverless for edge/async; containers or bare metal for core throughput paths.
**Maintenance gotchas:** Cold start latency spikes during traffic bursts; distributed cost attribution (functions × invocations × duration); vendor lock-in on stateful extensions; debugging fan-out failures.
**Anti-patterns specific to this:** Adopting FaaS without observability budget (structured logging + distributed tracing mandatory); synchronous chains of Lambda → Lambda (latency compounds, costs multiply); treating serverless as inherently cheaper without modeling invocation volume.
**Reference projects using it:** Vercel platform (serverless-first delivery), Cloudflare Workers ecosystem; not a primary pattern in the 15 reference projects (most predate modern serverless maturity)

---

### Event-Driven
**Definition:** Services communicate by producing and consuming events via a message broker (Kafka, SQS, Pub/Sub, Redis Streams). Producer is decoupled from consumer; events are the source of truth for inter-service communication.
**Status (May 2026):** STILL_MAINSTREAM — Dominant pattern for decoupling services at scale. Kafka and log-based brokers are industry standard for high-throughput event pipelines. Webhook-based event delivery (Stripe's model) remains the standard for SaaS integrations.
**When to pick:**
- Services need to be decoupled and scale independently
- Multiple consumers need to react to the same event (fan-out)
- Audit trail or event replay is required
- Async workflows where immediate response is not needed
**When NOT to pick:**
- Simple request/response patterns where synchronous is sufficient
- Very small teams without Kafka/broker ops experience
- Strong consistency required across services (event-driven implies eventual consistency)
**Scaling path:**
- **10k users:** Start with a simple queue (SQS, Redis Streams, or Postgres-backed queue like pg-boss). No Kafka yet.
- **100k users:** Kafka justified if > 5 event types or > 1k events/sec. Add consumer groups for parallel processing.
- **1M users:** Kafka cluster with replication; topic partitioning strategy matters (choose partition key carefully). Add CDC (Debezium) for DB → Kafka sync.
- **10M users:** Multi-cluster Kafka; event mesh patterns spanning regions. Hot partition monitoring essential.
**Maintenance gotchas:** Consumer lag monitoring; schema evolution (breaking changes to event format); offset management; dead-letter queue handling; ordering guarantees per partition only.
**Anti-patterns specific to this:** Synchronous event loops (producer waits for consumer response — defeats the purpose); no dead-letter queue (failed events silently dropped); event schema versioning neglected; hot partitions from poor key selection.
**Reference projects using it:** Twitter (fan-out-on-write timeline), Instagram (notification pipeline), Discord (guild message broadcast), Stripe (webhook delivery), TikTok (engagement signal pipeline), GitHub (PR event bus)

---

### CQRS
**Definition:** Command Query Responsibility Segregation — separates write operations (commands, updating the write model) from read operations (queries, served from a read-optimized model). Read and write models evolve independently.
**Status (May 2026):** ACTIVE (specialized) — Mainstream in high-read-to-write-ratio systems and DDD-influenced codebases, but not a default recommendation. The 2025 consensus: adopt CQRS only when read and write models have genuinely diverged access patterns. Operational complexity frequently underestimated.
**When to pick:**
- Read patterns dramatically different from write patterns (e.g., normalized writes, denormalized reads)
- High read-to-write ratio (>10:1) where read models need independent scaling
- Domain-driven design codebases with complex aggregates
- Systems requiring audit trails (pairs well with event sourcing)
**When NOT to pick:**
- CRUD-heavy apps with simple read/write symmetry
- Teams without experience managing eventual consistency
- Early-stage products where models are still changing
**Scaling path:**
- **10k users:** Do not add CQRS. Premature.
- **100k users:** Justified only if read/write patterns are demonstrably incompatible. Add read-optimized projections (Elasticsearch, Redis views).
- **1M users:** CQRS + separate read replicas or dedicated read store. Projection rebuild strategy required.
- **10M users:** CQRS with event-sourced write side; multiple read model stores optimized per access pattern.
**Maintenance gotchas:** Projection rebuilds on schema changes are expensive; eventual consistency introduces subtle bugs under load; debugging split models requires understanding both sides; synchronization lag monitoring.
**Anti-patterns specific to this:** CQRS without operational maturity for eventual consistency; projections built without rebuild strategy; applying CQRS to every domain regardless of read/write pattern complexity.
**Reference projects using it:** Stripe (payment state machine — write model drives events; read model serves API responses), GitHub (code search vs write path), Uber (trip write vs analytics read)

---

### Event Sourcing
**Definition:** Application state is derived from an immutable, append-only log of events. Current state is a projection of all past events; events are the system of record, not mutable rows.
**Status (May 2026):** ACTIVE (specialized, declining in naive adoption) — Adoption peaked ~2021–2022 and has receded as teams discovered snapshot management and projection rebuild costs. Still the right choice for audit-critical domains (finance, compliance, gaming inventory) but no longer trendy as general-purpose.
**When to pick:**
- Audit trail is a core requirement (every state change must be traceable)
- Domain has complex state transitions that benefit from replayability
- Finance, compliance, gaming inventory, healthcare records
- Pairs with CQRS when read models need to be rebuilt from history
**When NOT to pick:**
- Simple CRUD with no audit requirement — massive operational overhead for no gain
- Teams without event sourcing experience — snapshot management and projection rebuilds require expertise
- Domains where state is simple and bounded (user profile, config settings)
**Scaling path:**
- **10k users:** Only adopt if audit is a hard requirement. Simple append-only event store (Postgres event table) is sufficient.
- **100k users:** Event store grows fast; implement snapshot strategy (persist aggregate state every N events). Projection rebuilds must be tested.
- **1M users:** Kafka as event store backbone; snapshots mandatory; projection rebuild must be parallelizable and testable.
- **10M users:** Event store partitioned by aggregate ID; consumer groups for parallel projection; archival strategy for old events.
**Maintenance gotchas:** Snapshot management complexity; projection rebuild time grows with event count; schema evolution for events is harder than DB migration; debugging requires event replay tooling.
**Anti-patterns specific to this:** Event sourcing without snapshot strategy (replay becomes prohibitively slow); mutable events (violates immutability contract); using event sourcing for non-audit domains "because it's cool."
**Reference projects using it:** Stripe (payment ledger — double-entry bookkeeping as event log); financial systems broadly; "(none in reference list)" for most social/SaaS projects

---

### Hexagonal / Clean Architecture
**Definition:** Separates the core domain (business logic) from infrastructure (databases, APIs, queues) via explicit ports (interfaces) and adapters (implementations). The domain has zero infrastructure dependencies — it is independently testable.
**Status (May 2026):** STILL_MAINSTREAM — The dominant internal structure recommendation for any non-trivial codebase. Widely taught and adopted in 2025. Common criticism: over-engineering for CRUD-heavy apps.
**When to pick:**
- Non-trivial business logic that needs to be independently testable
- Multiple infrastructure backends (swap Postgres for Mongo without changing domain)
- Long-lived codebase where framework churn is a risk
- Teams practicing DDD or TDD
**When NOT to pick:**
- Simple CRUD apps with minimal business logic (admin panels, data entry tools)
- Prototype / throwaway code where time-to-market trumps structure
- Very small scripts or serverless functions
**Scaling path:**
- **10k users:** Apply from day one on non-trivial domains. No scaling impact — this is about internal structure, not infra topology.
- **100k users:** Pays off: infrastructure swaps (cache layer, queue) done at adapter layer without touching domain. Tests remain fast.
- **1M users:** Domain isolation makes microservices extraction safe — each hexagonal domain becomes a candidate service.
- **10M users:** Architecture enables safe large-scale refactoring; domain logic remains stable as infra evolves.
**Maintenance gotchas:** Boilerplate proliferation; developers new to the pattern violate port/adapter separation; over-abstraction for simple domains; requires team discipline to maintain.
**Anti-patterns specific to this:** Leaking infrastructure concerns into the domain (domain imports ORM entities directly); "anemic domain model" (domain is just data bags, all logic in services); hexagonal structure without enforcing the rule (just renamed layers, same coupling).
**Reference projects using it:** Applied internally across most large codebases (Stripe, GitHub, Airbnb) but not their primary scaling pattern; "(none in reference list)" as a primary pattern

---

### Cell-Based Architecture
**Definition:** System is divided into independent "cells" — isolated deployment units each with their own compute, data, and networking. Cells provide tenant isolation and bounded failure domains. Orthogonal to microservices (you can have microservices organized into cells).
**Status (May 2026):** ACTIVE (mainstreaming from niche) — Moved from Netflix/Tumblr-scale curiosity to broader adoption in 2024–2025. Discord's message indexing (40 Elasticsearch clusters as cells) and Shopify's pod architecture are public 2024–2025 references. Now recommended as the isolation layer for tenant-level failure isolation, not just hyperscale.
**When to pick:**
- Multi-tenant SaaS requiring strong tenant isolation
- Failure blast radius reduction is a hard requirement
- Large-scale systems where one noisy tenant should not affect others
- Geographic deployment where each region is an independent cell
**When NOT to pick:**
- Single-tenant systems or systems without isolation requirements
- Teams without infrastructure maturity to manage multiple independent deployment targets
- Early-stage products — cell boundaries are hard to change once established
**Scaling path:**
- **10k users:** Too early for cells. Standard monolith or microservices.
- **100k users:** Consider cell boundaries for multi-tenant isolation if tenant count is high and blast radius is a concern.
- **1M users:** Cell-based isolation justified. Define cell size (e.g., N tenants per cell, 1 dedicated cell per enterprise tenant).
- **10M users:** Full cell architecture; automated cell provisioning; Big Freaking Guilds / enterprise tenants get dedicated cells.
**Maintenance gotchas:** Operational complexity of managing N independent cells; cross-cell queries become application-layer joins; cell rebalancing when cells become uneven; monitoring must aggregate across cells.
**Anti-patterns specific to this:** Treating cells as just another name for microservices (cells are deployment isolation units, not service decomposition); cells without automated provisioning (manual cell management doesn't scale); no cross-cell observability.
**Reference projects using it:** Discord (40 Elasticsearch cells for message search, sharded by guild_id/user_id), Shopify (pod architecture for tenant isolation during BFCM)

---

### Read-Replica Scaling
**Definition:** Offload read queries to one or more replicas of the primary database. Writes go to primary; reads are distributed across replicas. The most common first scaling move for read-heavy workloads.
**Status (May 2026):** STILL_MAINSTREAM — Adding read replicas to a primary relational database remains the most common first scaling move. Managed Postgres (RDS, Aurora, Supabase, Neon) makes this operationally trivial. Aurora Global Database and CockroachDB extend the pattern to multi-region. Still the first recommendation before sharding.
**When to pick:**
- Read-to-write ratio > 5:1
- Single primary DB is becoming a read bottleneck
- Before considering sharding or CQRS
- Managed DB (Aurora, RDS) makes it operationally cheap
**When NOT to pick:**
- Write-heavy workloads (replicas don't help writes)
- Strong consistency required for all reads (replicas are eventually consistent)
- Already at single-primary write saturation — replicas don't help writes, need sharding
**Scaling path:**
- **10k users:** One primary, no replicas needed yet. Add Redis cache for hot reads.
- **100k users:** Add 1–2 read replicas. Route analytics, reporting, and list queries to replicas.
- **1M users:** 3–5 read replicas; connection pooling (PgBouncer, RDS Proxy) mandatory. Consider Aurora for managed autoscaling replicas.
- **10M users:** Read replicas exhausted; move to sharding or a CQRS read store (Elasticsearch, Redis).
**Maintenance gotchas:** Replication lag causes stale reads — reads-your-own-writes bugs; connection count explosion without pooling; replica failover promotion must be tested; queries that run fine on primary may be slow on replicas with different query plans.
**Anti-patterns specific to this:** Reading from replicas for operations that require write-after-read consistency; no replication lag monitoring; adding replicas before adding a cache layer (cache is cheaper and faster for hot data).
**Reference projects using it:** Instagram (pgbouncer + sharded Postgres), Reddit (Postgres primary + replicas), GitHub (MySQL replicas per data center), Shopify (Vitess read replicas)

---

### Sharded Data
**Definition:** Horizontal partitioning of a database across multiple nodes by a shard key (e.g., user_id, tenant_id, guild_id). Each shard holds a subset of the data; no single node holds it all.
**Status (May 2026):** STILL_MAINSTREAM (at scale) — Standard approach for datasets exceeding single-node capacity. Discord shards by guild_id. Vitess (YouTube's sharding layer for MySQL) is in broad use. PlanetScale made sharding accessible to mid-scale teams. Not a starting point — follows read-replica exhaustion.
**When to pick:**
- Dataset exceeds single-node capacity (storage or IOPS)
- Read replicas + caching have been exhausted
- Shard key is clearly identifiable with high cardinality and even distribution
**When NOT to pick:**
- Read replicas + caching have not been tried first
- No clear shard key — forced to shard by timestamp or sequential ID (hot shard trap)
- Cross-shard queries are frequent — sharding makes these expensive application-layer joins
**Scaling path:**
- **10k users:** No sharding. Not remotely needed.
- **100k users:** No sharding. Read replicas + cache first.
- **1M users:** Possibly needed for very write-heavy or large-dataset workloads. Start with logical sharding (partition key in schema) before physical sharding.
- **10M users:** Physical sharding via Vitess, PlanetScale, or application-level router. 8–32 shards typical starting point; design for re-sharding.
**Maintenance gotchas:** Cross-shard queries are application-layer joins (slow and complex); hot shard imbalance if key distribution is uneven; schema migrations must run across all shards; re-sharding (moving data between shards) is operationally complex.
**Anti-patterns specific to this:** Shard key = timestamp → all writes go to latest shard (hot shard); sharding before exhausting read replicas; no re-sharding strategy (locked into initial shard count forever); cross-shard transactions without a saga/2PC plan.
**Reference projects using it:** Discord (guild_id shard key for ScyllaDB), Instagram (user_id shard key for Postgres), Slack (workspace as shard unit), YouTube (Vitess for MySQL), Shopify (shop/tenant as pod unit)

---

### CDN-Cached Delivery
**Definition:** Static assets and cacheable responses served from geographically distributed edge nodes (CDN), reducing origin load and improving global latency. In 2026, CDN layers include edge compute (Cloudflare Workers, Vercel Edge) alongside caching.
**Status (May 2026):** STILL_MAINSTREAM — Table stakes for any public web product. CDN layer has expanded: Cloudflare, Vercel, and Fastly now host edge compute alongside caching, blurring CDN and application server. "CDN-first" architecture (pushing business logic to the edge) is an emerging pattern for latency-critical paths.
**When to pick:**
- Any public web product with static assets (images, JS, CSS)
- Global user base where origin-to-user latency matters
- API responses that are cacheable (listing pages, product catalogs)
- Media-heavy products (video, images — CDN is non-negotiable)
**When NOT to pick:**
- Purely internal tools with a single-region user base (CDN adds cost without benefit)
- Highly personalized responses that cannot be cached (user-specific feeds without vary headers)
**Scaling path:**
- **10k users:** CloudFront or Cloudflare free/starter tier for static assets. Minimal cost ($5–15/mo).
- **100k users:** CDN for assets + API response caching for list/catalog endpoints. ~500 GB/mo ($40–80 CloudFront).
- **1M users:** CDN with origin shield to reduce origin egress. 5–10 TB/mo ($400–850 CloudFront). Surrogate key cache invalidation strategy required.
- **10M users:** Multi-CDN strategy; edge compute for auth/routing/personalization; cache-control header discipline critical. Cloudflare's zero-egress pricing becomes financially significant vs AWS.
**Maintenance gotchas:** Cache invalidation is hard — stale content, cache stampede on invalidation, cross-user data leaks from misconfigured Vary headers; egress costs are a surprise at scale (10 TB ≈ $850/mo CloudFront).
**Anti-patterns specific to this:** CDN cache invalidation neglect; caching personalized content without Vary headers (severe security risk); no surrogate key / cache tag strategy for targeted invalidation; treating CDN as only for static assets (API caching is high-value).
**Reference projects using it:** Twitter (media CDN + timeline assets), Instagram (photos via CDN), TikTok (CDN-first video delivery), Reddit (Fastly), Shopify (Cloudflare + Oxygen on Workers), YouTube (~80 PoPs globally), GitHub (asset CDN)

---

### Saga / Orchestration
**Definition:** Pattern for managing distributed transactions across services without 2PC. Each step publishes events or receives commands; compensating transactions roll back on failure. Choreography (event chains) vs orchestration (central coordinator like Temporal) is the key design choice.
**Status (May 2026):** ACTIVE — Standard pattern for distributed transactions across microservices. Temporal.io has become the dominant orchestration platform in 2024–2025, abstracting retry, state, and compensation logic. Its adoption signals growing comfort with workflow-as-code.
**When to pick:**
- Distributed transactions spanning multiple services (booking, checkout, account creation)
- Long-running workflows with compensating actions on failure
- Processes with external system calls (payment gateway, email, shipping API)
**When NOT to pick:**
- Single-service transactions (use DB transactions instead)
- Simple workflows with < 2 participating services
- Team without experience in distributed transaction semantics
**Scaling path:**
- **10k users:** Simple queue-based saga with DB state machine (status column). No Temporal yet.
- **100k users:** If saga complexity grows (> 3 steps, external calls), adopt Temporal or AWS Step Functions.
- **1M users:** Temporal cluster with high availability. Workflow-as-code replaces custom retry/state logic throughout the system.
- **10M users:** Temporal at scale; namespace-per-team isolation; workflow history archival strategy.
**Maintenance gotchas:** Compensating transactions are hard to get right (partial rollback leaves system in inconsistent state); idempotency of all saga steps is mandatory; timeout and retry strategy per step must be explicit; Temporal history storage grows unbounded without archival.
**Anti-patterns specific to this:** Saga without idempotent steps (retries cause duplicate charges, duplicate emails); choreography-based sagas that grow to 10+ event hops (debugging becomes a nightmare — switch to orchestration); no compensation strategy ("forward-only" sagas that can't roll back).
**Reference projects using it:** Airbnb (saga for booking: hold inventory → charge → confirm), Stripe (payment flow state machine), Uber (trip creation across dispatch + payment + notifications)

---

### BFF (Backend for Frontend)
**Definition:** A dedicated backend layer tailored to the needs of a specific frontend client (web, iOS, Android). Each client gets an API surface optimized for its UX requirements, rather than a generic data API.
**Status (May 2026):** STILL_MAINSTREAM — Standard in multi-platform product teams. GraphQL as BFF is common at scale (GitHub, Shopify). The 2024–2025 shift: tRPC and similar type-safe RPC tools are being used as lightweight BFF alternatives in TypeScript full-stack stacks, avoiding a separate GraphQL server.
**When to pick:**
- Multiple client platforms (web + mobile + API consumers) with different data needs
- Downstream microservices return too much or too little data per client
- Type-safe full-stack TypeScript stack (tRPC is lightweight BFF)
- Large team where frontend and backend evolve independently
**When NOT to pick:**
- Single client (one web app, no mobile) — overhead not justified
- Small team (< 5 engineers) where a single API layer is manageable
- Simple CRUD where all clients need the same data shape
**Scaling path:**
- **10k users:** Start with a single API; add BFF only when client divergence is proven.
- **100k users:** BFF pattern justified if web/mobile data needs have diverged. tRPC or GraphQL depending on stack.
- **1M users:** GraphQL federation (Apollo Federation) if BFF aggregates across many microservices. Dedicated BFF service per major platform.
- **10M users:** BFF per platform with independent scaling. GraphQL as BFF handles N+1 query problem via DataLoader.
**Maintenance gotchas:** BFF becomes a bottleneck if it does too much logic; versioning the BFF API when clients update at different rates; N+1 query problem in GraphQL BFF without DataLoader; BFF duplication across platforms (web BFF vs mobile BFF share logic poorly).
**Anti-patterns specific to this:** BFF that contains business logic (BFF should orchestrate, not decide); single BFF serving all clients (defeats the purpose); GraphQL without DataLoader (N+1 queries destroy DB); BFF as a dumping ground for "doesn't fit elsewhere" logic.
**Reference projects using it:** GitHub (GraphQL API as BFF), Shopify (Storefront API as BFF for Hydrogen), Airbnb (Apollo Federation GraphQL BFF), Linear (GraphQL for external integrations)

---

### API Gateway
**Definition:** A reverse proxy layer handling cross-cutting concerns for all incoming API traffic: authentication, rate limiting, routing, request validation, logging, and SSL termination. Single entry point for all external clients.
**Status (May 2026):** STILL_MAINSTREAM — API gateways (Kong, AWS API Gateway, Apigee, Nginx) handle cross-cutting concerns consistently. In 2025, the boundary between API gateway and service mesh blurs further. Cloudflare's AI Gateway (2024) extended the pattern to proxy and cache AI inference calls.
**When to pick:**
- Multiple backend services behind a single public API surface
- Auth, rate limiting, and logging need to be consistently applied across all services
- Public API product requiring developer key management and throttling
- AI inference calls needing caching and rate limiting (Cloudflare AI Gateway, Kong AI Gateway)
**When NOT to pick:**
- Single-service monolith (API gateway adds a network hop for no benefit)
- Internal microservices communication (use service mesh instead)
**Scaling path:**
- **10k users:** Nginx or Caddy as a lightweight reverse proxy. No managed gateway needed.
- **100k users:** Kong (self-hosted) or AWS API Gateway for managed auth + rate limiting. Add caching plugins.
- **1M users:** API Gateway cluster with autoscaling. Rate limiting policies per API key/tenant. Request/response logging to analytics pipeline.
- **10M users:** Multi-region API gateway with geo-routing. Gateway becomes a critical path — HA and circuit breakers mandatory.
**Maintenance gotchas:** Gateway becomes a single point of failure if not HA; plugin/middleware updates can break all routes simultaneously; rate limit configuration drift (different limits per team who configured them); gateway latency adds to all requests.
**Anti-patterns specific to this:** Business logic in the gateway (routing and auth only — no domain logic); gateway as a synchronous call aggregator (latency compounds); no circuit breaker on gateway → upstream paths; treating gateway as optional for public APIs.
**Reference projects using it:** Stripe (API gateway for key auth + rate limiting), Uber (API gateway across 5,000+ services), GitHub (gateway over Actions + Gitaly + search services)

---

### Service Mesh
**Definition:** Infrastructure layer providing mTLS, traffic policy, circuit breaking, and observability between services — typically as sidecar proxies (Envoy/Istio) or kernel-level eBPF (Cilium). Decouples service-to-service networking from application code.
**Status (May 2026):** ACTIVE (enterprise-focused) — Service meshes (Istio, Linkerd, Cilium) are strong in enterprises running 50+ microservices. Smaller teams increasingly question operational overhead. eBPF-based meshes (Cilium) gained traction in 2024 as lower-overhead alternatives to sidecar proxies.
**When to pick:**
- 20+ microservices where service-to-service security (mTLS) and traffic policy are required
- Kubernetes-native environments needing zero-trust networking
- Observability (distributed tracing, per-service latency) across many services
- Enterprise compliance requiring encrypted service-to-service communication
**When NOT to pick:**
- Fewer than 20 services — operational overhead outweighs benefits
- Non-Kubernetes deployments (service meshes are Kubernetes-native)
- Small teams — sidecar proxy management requires dedicated platform engineering
**Scaling path:**
- **10k users:** No service mesh. TLS at the load balancer; app-level auth between services.
- **100k users:** Still no service mesh unless regulatory compliance forces it.
- **1M users:** Consider Linkerd (lighter than Istio) if Kubernetes + 20+ services. Alternatively, Cilium (eBPF, no sidecar overhead).
- **10M users:** Full service mesh with Cilium or Istio; automated certificate rotation; traffic policy as code; per-service circuit breakers.
**Maintenance gotchas:** Sidecar proxy version management across all services; mTLS certificate rotation; mesh control plane is a new critical dependency; latency overhead from sidecar proxy (eBPF mitigates this).
**Anti-patterns specific to this:** Adopting service mesh for < 20 services "for future scale"; Istio on a team without a dedicated platform engineer; service mesh as a substitute for good API design (mesh can't fix chatty services).
**Reference projects using it:** Discord (internal service networking at scale), Uber (service mesh over 5,000+ services), GitHub (Kubernetes-native networking)

---

### Multi-Tenant SaaS
**Definition:** Multiple customers (tenants) share the same application infrastructure, with logical or physical isolation. Three isolation models: shared schema (cheapest), per-tenant schema (common), per-tenant database (most isolated, most expensive).
**Status (May 2026):** STILL_MAINSTREAM — Default architecture for B2B SaaS. Cell-based architecture is increasingly the implementation vehicle for tenant isolation at scale (Shopify pod model, Discord guild cells).
**When to pick:**
- B2B SaaS with multiple paying customers on the same product
- Operational simplicity preferred (managing one deployment vs N customer deployments)
- Tenant data and activity are relatively uniform in size
**When NOT to pick:**
- Enterprise customers requiring dedicated infrastructure by contract (move to dedicated deployment or cell per tenant)
- Regulatory requirements mandating physical data isolation per customer
- Tenant workloads are wildly uneven (one tenant is 100× others — noisy neighbor)
**Scaling path:**
- **10k users (small tenants):** Shared schema, shared DB. Row-level security or tenant_id column. Simple and cheap.
- **100k users:** Per-tenant schema or logical sharding by tenant. Read replicas shared across tenants.
- **1M users:** Cell-based per-tenant isolation for large tenants. Small tenants stay on shared infrastructure. Two-tier isolation model.
- **10M users:** Full cell architecture; enterprise tenants on dedicated cells; automated cell provisioning; tenant usage metering.
**Maintenance gotchas:** Noisy neighbor (one large tenant saturating shared resources); tenant-aware migration (schema changes must not affect other tenants); tenant data deletion (GDPR right-to-erasure across shared tables); cross-tenant data leak bugs.
**Anti-patterns specific to this:** Missing tenant_id in every query (data leaks between tenants); one large tenant sharing infrastructure with thousands of small ones without isolation; no tenant usage metering (can't identify noisy neighbors); schema migrations that lock the shared table.
**Reference projects using it:** Slack (workspace as tenant/shard), Shopify (shop as tenant/pod), Notion (workspace as tenant), Linear (workspace as tenant), Figma (organization as tenant)

---

### Pub/Sub Fan-Out
**Definition:** A publisher sends messages to a topic; multiple subscribers receive a copy. Used for notification delivery, real-time updates, and pipeline triggers. Kafka topics, Google Pub/Sub, AWS SNS/SQS, and Redis Streams are common implementations.
**Status (May 2026):** STILL_MAINSTREAM — Standard for notification delivery, real-time updates, and pipeline triggers. Discord's guild message broadcast uses fan-out through Elixir/BEAM processes, with relay processes each handling up to 15,000 users. The challenge at extreme scale is hot partitions (one topic with millions of subscribers).
**When to pick:**
- One event needs to trigger multiple independent actions (email + push + analytics + feed update)
- Real-time broadcast to many connected clients (chat, live updates)
- Decoupling event producers from downstream consumers
**When NOT to pick:**
- Single consumer per event (use a simple queue, not pub/sub)
- Strong ordering guarantees required across all subscribers (pub/sub ordering is per-partition only)
- Events are so high-volume that fan-out creates hot partitions
**Scaling path:**
- **10k users:** Redis Pub/Sub or simple SQS fan-out. No Kafka needed.
- **100k users:** Kafka topics with consumer groups per subscriber type. Monitor consumer lag.
- **1M users:** Kafka with partitioned topics; relay/aggregation layer for WebSocket broadcast (one relay per N clients). Discord's relay-per-15k-users model.
- **10M users:** Multi-cluster Kafka; hot partition detection; passive connection model for large servers/guilds (mark inactive connections as passive to reduce fan-out overhead).
**Maintenance gotchas:** Hot partitions on popular topics (Lady Gaga tweet problem — celebrity with millions of followers creates fan-out thundering herd); consumer group lag; ordering guarantees per partition only; backpressure management when consumers are slow.
**Anti-patterns specific to this:** Fan-out-on-write for very-high-follower accounts (use hybrid: fan-out-on-write for normal users, fan-out-on-read for celebrities); no consumer lag monitoring; no dead-letter handling for failed subscribers.
**Reference projects using it:** Twitter (timeline fan-out), Discord (guild message broadcast via BEAM relay), Instagram (notification pipeline via Kafka), Stripe (webhook fan-out to customer endpoints)

---

### Write-Ahead Log / Kafka-as-Source-of-Truth
**Definition:** Kafka (or Redpanda, Pulsar) used as the durable, ordered log of record for all state changes. Change Data Capture (CDC) via Debezium captures DB changes into Kafka. The log is the source of truth; all other stores are derived.
**Status (May 2026):** ACTIVE — Mainstream in data-intensive systems. Debezium for CDC from relational databases into Kafka is a standard pattern in 2024–2025. Redpanda has gained adoption as a drop-in Kafka replacement with better operational simplicity. The WAL pattern underpins event sourcing implementations and the lakehouse ingestion layer.
**When to pick:**
- Multiple downstream systems need a consistent view of DB changes (search index, cache, analytics, audit)
- Event sourcing implementation needs a durable log backbone
- Microservices need to sync data without direct DB access
- CDC from legacy DB to new system during migration
**When NOT to pick:**
- Simple applications where a DB is the only data store — WAL/Kafka adds ops overhead for no benefit
- Teams without Kafka operations experience
- Low event volume where a simple DB polling approach suffices
**Scaling path:**
- **10k users:** Postgres logical replication → simple CDC for one downstream. No Kafka cluster needed yet.
- **100k users:** Debezium + Kafka if > 3 downstream consumers of DB changes. Redpanda as simpler Kafka alternative.
- **1M users:** Kafka cluster with replication and retention policy. Compacted topics for stateful consumption. Schema registry (Confluent or Karapace) for event schema governance.
- **10M users:** Multi-broker Kafka with cross-datacenter replication (MirrorMaker 2). Tiered storage for log retention beyond disk capacity.
**Maintenance gotchas:** Debezium connector failures halt CDC — monitoring and auto-restart critical; schema changes to source tables require Debezium configuration updates; Kafka topic retention must be explicitly managed; consumer offset management across restarts.
**Anti-patterns specific to this:** Using Kafka as a request/response RPC bus (it's a log, not a request queue); no schema registry (breaking changes to event format break downstream consumers silently); unbounded log retention consuming disk; treating Kafka as a primary data store for queries.
**Reference projects using it:** Discord (Kafka in event pipeline), Stripe (internal event log for payment state changes), Uber (Kafka for real-time location and surge pricing pipeline), TikTok (Kafka for engagement signal pipeline to ML)

---

### Lakehouse / OLAP Separation
**Definition:** Separates OLTP (transactional, low-latency, row-based) from OLAP (analytical, high-throughput, column-based) workloads. The lakehouse pattern (Delta Lake, Apache Iceberg, AWS Athena on S3) unifies data lake storage with ACID table semantics, replacing traditional warehouse + lake splits.
**Status (May 2026):** ACTIVE (accelerating) — Separating OLTP and OLAP is essential at scale. In 2025, Iceberg has become the standard open table format. ClickHouse is increasingly used as a real-time OLAP layer for product analytics without full data warehouse overhead.
**When to pick:**
- Analytical queries are degrading OLTP performance (reporting queries killing production DB)
- Data team needs access to raw events for ML, BI, or product analytics
- Real-time product analytics dashboard (ClickHouse as OLAP layer)
- Data compliance / retention requirements beyond OLTP DB lifetime
**When NOT to pick:**
- Early-stage product with < 1M rows of data — premature
- No data team or analytics use case — OLAP adds infra complexity for no return
- Simple reporting needs covered by a read replica + Metabase
**Scaling path:**
- **10k users:** No OLAP. Use read replica + Metabase for simple reporting.
- **100k users:** Export events to S3 via Firehose or Kafka. Athena for ad-hoc queries. No real-time OLAP yet.
- **1M users:** ClickHouse for real-time product analytics (DAU, funnel analysis, feature usage). Iceberg table format on S3 for the data lake.
- **10M users:** Full lakehouse (Databricks Delta Lake or Iceberg + Spark); streaming ingestion via Kafka → Flink → Iceberg; ClickHouse for real-time; Snowflake/BigQuery for historical.
**Maintenance gotchas:** Schema evolution in Iceberg requires careful migration; ClickHouse query patterns differ from SQL (aggregation-first design); streaming ingestion pipeline failures cause data gaps; storage costs for raw event logs grow unboundedly without lifecycle policies.
**Anti-patterns specific to this:** Running analytical queries on the production OLTP DB (kills latency for users); building a data warehouse without an ingestion pipeline (data is always stale); ClickHouse for OLTP workloads (it's columnar — row-level updates are expensive).
**Reference projects using it:** TikTok (engagement analytics pipeline), YouTube (Bigtable for time-series engagement, Spanner for metadata), Uber (M3 time-series + internal data lake), Airbnb (Bighead ML platform feeds from data lake)

---

## Step 3 — Reference project map

15 reference projects, in the order from the research digest. Per-project entry uses this template:

### Twitter / X
**Category:** Social
**Primary pattern(s):** Event-driven + fan-out-on-write + read-replica + CDN-cached timeline
**Key components:**
- Fan-out service: on tweet creation, pre-computes timeline by writing to followers' Redis caches (except celebrities > ~1M followers — they use fan-out-on-read)
- Hot/cold cache tiers: Redis for active timelines, Memcached fallback, Manhattan (Twitter's distributed KV store) for persistence
- Flock service: social graph service storing follower/following relationships separately from tweet data
- Media delivery: all images/video via CDN with separate transcoding pipeline
- Real-time: server-sent events for live timeline updates (not WebSocket for most clients)
**Scale-up moves (known or inferred):**
- 10k users → Single Postgres + Redis cache for timeline. Simple fan-out on write.
- 100k users → Fan-out service extracts as separate async worker. Redis cluster for timeline caches.
- 1M users → Separate social graph service. Hybrid fan-out: write for normal users, read for high-follower accounts.
- 10M users → Manhattan KV for hot timeline persistence; dedicated media CDN; separate notification pipeline.
**Anti-patterns specific to this kind of product:** Fan-out-on-write for celebrity accounts (thundering herd — Lady Gaga tweet problem); single timeline cache without hot/cold tiering; media stored without CDN (origin overwhelmed at scale).
**Citations (where available):** Existing knowledge (widely documented in engineering archives)

---

### Reddit
**Category:** Social
**Primary pattern(s):** Modular monolith → microservices migration (ongoing) + CDN-cached pages + vote aggregation
**Key components:**
- Postgres as primary store; migrated to Cassandra for comment trees at scale
- Vote counting: eventual consistency via Redis counters flushed to Postgres at intervals
- Feed ranking: precomputed feeds using "hot" algorithm (Wilson score / time decay)
- CDN: Fastly for HTML and asset caching; traffic reporting decoupled from serving path
- Real-time: WebSocket for live comment updates
**Scale-up moves (known or inferred):**
- 10k users → Rails monolith + Postgres. Simple vote counter in DB.
- 100k users → Redis for vote counters. Fastly CDN for page caching. Read replicas for Postgres.
- 1M users → Cassandra for comment trees (high write volume). Feed precomputation as background job.
- 10M users → Microservices extraction for high-traffic domains. Subreddit-level sharding.
**Anti-patterns specific to this kind of product:** Synchronous vote counting in DB (hot rows under viral traffic); no feed precomputation (ranking computed on every request won't scale); single CDN origin without edge caching for read-heavy community pages.
**Citations (where available):** Existing knowledge

---

### Instagram
**Category:** Social
**Primary pattern(s):** Event-driven + sharded Postgres + CDN media delivery
**Key components:**
- Django/Python backend; PostgreSQL sharded by user_id with PgBouncer for connection pooling
- Cassandra for activity feeds and social graph at scale
- Photo/video storage in S3-compatible object storage, served via CDN
- Push notifications: action → Kafka → notification workers → APNs/FCM
- AI ranking: separate inference tier for feed ranking (not in main request path)
**Scale-up moves (known or inferred):**
- 10k users → Django + Postgres + S3 + CloudFront. 3 engineers, AWS. The canonical "small team, big scale" starting point.
- 100k users → PgBouncer connection pooling. User_id-based sharding begins.
- 1M users → Cassandra for social graph and activity feed. Kafka notification pipeline.
- 10M users → Separate ML inference tier for feed ranking. Multi-region media CDN.
**Anti-patterns specific to this kind of product:** Storing media in DB (not object storage); synchronous notification delivery in request path; single-shard Postgres beyond 100k active users.
**Citations (where available):** Existing knowledge (extensively published by Instagram engineering team; canonical "small team, big scale" reference)

---

### TikTok
**Category:** Social / Media
**Primary pattern(s):** AI-augmented recommendation + CDN-first video delivery + event-driven engagement pipeline
**Key components:**
- For You Page (FYP): recommendation model consuming real-time engagement signals (watch time, replay, share) via event stream
- Video delivery: heavy pre-caching and CDN prefetch; adaptive bitrate streaming (HLS/DASH)
- Content ingestion: video transcoding pipeline at ingest (multiple resolutions/formats)
- Engagement signals: Kafka pipeline for real-time feature generation feeding ML model serving
- Dual-stack: ByteDance internal systems (China) vs global stack (separate cloud vendors)
**Scale-up moves (known or inferred):**
- 10k users → Video upload → transcode → CDN. Basic recommendation by category/hashtag.
- 100k users → Real-time engagement signal pipeline. A/B testing recommendation models.
- 1M users → ML model serving as separate inference tier. Pre-caching for predicted popular content.
- 10M users → Billions of engagement events/day; streaming feature engineering; multi-region CDN pre-positioning.
**Anti-patterns specific to this kind of product:** Recommendation from batch-computed scores only (stale signals miss viral moments); video served from origin (CDN is non-negotiable for video at any scale); engagement pipeline in the main request path (must be async).
**Citations (where available):** Existing knowledge (ByteDance has limited public engineering content; reconstructed from industry analysis)

---

### Discord
**Category:** Social / SaaS
**Primary pattern(s):** Event-driven + sharded real-time messaging + cell-based search
**Key components:**
- Real-time messaging: Elixir/BEAM (Erlang VM) for concurrency and reliability; relay processes handle fan-out to up to 15,000 users each
- Guild state: each guild's online presence as a distributed process tree; passive connections for large servers reduce fan-out overhead
- Message storage: migrated Cassandra → ScyllaDB (C++ Cassandra-compatible, better performance)
- Search: 40 Elasticsearch clusters as cells, sharded by guild_id (messages) and user_id (DMs); Big Freaking Guilds get dedicated clusters; median query latency 500ms → <100ms after cell migration
- Milestone: 1M+ online users in a single MidJourney server (2024) via relay + passive connection architecture
**Scale-up moves (known or inferred):**
- 10k users → WebSocket server + Postgres. Simple guild fan-out.
- 100k users → Elixir/BEAM for WebSocket concurrency. Cassandra for message storage (high write volume).
- 1M users → Relay processes for fan-out at guild scale. Elasticsearch for message search.
- 10M users → ScyllaDB migration. Cell-based Elasticsearch (40 clusters). Passive connections for large guilds.
**Anti-patterns specific to this kind of product:** Fan-out to all guild members including inactive ones (passive connection model solves this); single Elasticsearch cluster for all search (hot shards on large guilds); synchronous message delivery without acknowledgment.
**Citations (where available):** [Discord engineering blog — How Discord Indexes Trillions of Messages](https://discord.com/blog/how-discord-indexes-trillions-of-messages) + [InfoQ Discord/MidJourney 2024](https://www.infoq.com/news/2024/01/discord-midjourney-performance/)

---

### Slack
**Category:** SaaS
**Primary pattern(s):** Event-driven + WebSocket-based real-time + sharded multi-tenant data
**Key components:**
- Channels backed by MySQL sharded by workspace (tenant); each workspace is a shard unit
- Real-time: WebSocket connections per client; message fan-out via Kafka → worker processes → WebSocket servers
- Search: Elasticsearch per workspace; dedicated clusters for large enterprise tenants
- Asset delivery: files stored in S3, served via Slack CDN
- Cell-like isolation: each workspace is a logical cell; enterprise-tier workspaces can get dedicated infrastructure
**Scale-up moves (known or inferred):**
- 10k users → MySQL + WebSocket server. Single Elasticsearch index.
- 100k users → Workspace-as-shard strategy established. Kafka for message fan-out pipeline.
- 1M users → Per-workspace Elasticsearch. Redis for presence and typing indicators.
- 10M users → Enterprise tenants on dedicated infrastructure cells. 32M simultaneous users peak (COVID 2020).
**Anti-patterns specific to this kind of product:** Single shared MySQL for all workspaces (noisy neighbor at scale); synchronous search in message delivery path; WebSocket fan-out without a message queue buffer (message loss under load).
**Citations (where available):** Existing knowledge (Slack engineering blog documented the workspace-as-shard approach extensively)

---

### Notion
**Category:** SaaS
**Primary pattern(s):** Collaborative CRDT sync + PostgreSQL block store + event-driven notifications
**Key components:**
- Block-based data model: every content piece (page, paragraph, list item) is a block with parent/child relationships in Postgres
- Real-time collaboration: CRDT operational transforms for concurrent edits; WebSocket for live sync
- Single-table design in Postgres: all blocks in one table with polymorphic type field; required careful partitioning and caching
- Full-text search: migrated from naive Postgres full-text to dedicated search service
- Export/import: background job queue for heavy exports (PDF, HTML)
**Scale-up moves (known or inferred):**
- 10k users → Postgres single-table block store + WebSocket for real-time. Simple and fast to iterate.
- 100k users → Partitioning the single block table. Caching for frequently accessed pages.
- 1M users → Dedicated search service. Block-level caching. ("Herding elephants" scaling moment — 2021.)
- 10M users → Full search infrastructure. Export pipeline as dedicated service. Background job scaling.
**Anti-patterns specific to this kind of product:** Full-text search in Postgres at scale (slow; migrate to dedicated search); single unpartitioned block table beyond 100M rows; synchronous export in the request path (exports are slow and must be async).
**Citations (where available):** Existing knowledge (Notion engineering blog — "Herding elephants" post and related)

---

### Linear
**Category:** SaaS
**Primary pattern(s):** Local-first sync engine + PostgreSQL backend + event-driven updates
**Key components:**
- Local-first architecture: full application state synced to client SQLite; operations applied locally then synced to server (optimistic UI, offline support)
- Sync engine: custom protocol syncing delta operations; server is authoritative but client is functional offline
- PostgreSQL with logical replication used to push updates to sync workers
- GraphQL API for external integrations
- Minimal microservices: purposefully simple architecture; ~50 engineers maintain remarkably fast product
**Scale-up moves (known or inferred):**
- 10k users → Local-first sync engine from day one (core product differentiator). Postgres backend.
- 100k users → Sync engine scales well (delta sync, not full sync). Read replicas for Postgres.
- 1M users → Sync worker scaling; logical replication pipeline tuning. GraphQL API for integrations.
- 10M users → Sync engine is the hardest scaling challenge; workspace-level sharding for sync state.
**Anti-patterns specific to this kind of product:** Server-authoritative-only architecture (loses the instant UI feel); full-state sync on every change (delta sync is mandatory for performance); over-engineering microservices for a team that can ship fast with a modular approach.
**Citations (where available):** Existing knowledge (Linear has described their sync engine architecture publicly; cited as local-first success story alongside Figma and Liveblocks)

---

### Figma
**Category:** SaaS
**Primary pattern(s):** Operational transforms (OT) collaborative editing + CRDT-adjacent sync + CDN-delivered canvas
**Key components:**
- Real-time collaboration: server-based OT; all edits routed through a central server that resolves conflicts and broadcasts (different from pure CRDT — server is the authority)
- Canvas rendering: WebGL-based renderer in browser; Web Workers keep rendering off main thread
- File storage: design files as binary protobuf blobs in S3; version history as delta chain
- Multiplayer infra: dedicated "multiplayer" service in Rust handling OT and WebSocket fan-out; critical path for <50ms edit latency
- CDN: static assets and fonts globally distributed; server-rendered thumbnails cached
**Scale-up moves (known or inferred):**
- 10k users → WebSocket + server OT. Protobuf files in S3. WebGL renderer.
- 100k users → Multiplayer service as dedicated Rust service. CDN for assets and thumbnails.
- 1M users → Multiplayer service HA cluster. File storage partitioned by organization.
- 10M users → Multi-region multiplayer servers (edit latency is geographically sensitive). At ~4M users at Adobe acquisition (2022).
**Anti-patterns specific to this kind of product:** Pure client-side conflict resolution (CRDT without server authority can produce divergent state in complex design tools); multiplayer in the main app server (latency-critical path needs dedicated service); design files in a relational DB (blobs belong in object storage).
**Citations (where available):** Existing knowledge (Figma engineering blog "How Figma's multiplayer technology works" — canonical OT reference)

---

### GitHub
**Category:** SaaS
**Primary pattern(s):** Distributed Git storage + MySQL cluster + event-driven CI/CD pipeline
**Key components:**
- Git object storage: Gitaly service (Go) abstracts Git operations; repos on distributed file systems; DGit/Spokes for geo-replication (3-way replication across data centers)
- Database: MySQL with GitHub-built sharding tooling (Vitess-adjacent); read replicas per data center
- Actions (CI/CD): event-driven job dispatch; ephemeral runners (VMs or containers); queue-based work distribution
- Pull request fan-out: PR events publish to internal event bus → webhooks, notifications, Actions triggers
- Search: Elasticsearch for code search; "Blackbird" rebuilt for semantic + syntactic search (2023)
**Scale-up moves (known or inferred):**
- 10k users → Git on shared file system + MySQL + Rails. Simple webhook delivery.
- 100k users → Gitaly service for Git operation abstraction. MySQL read replicas per region.
- 1M users → DGit/Spokes for 3-way geo-replication. Elasticsearch for code search.
- 10M users → 100M+ repositories; 420M+ push events/day; Blackbird semantic search; Actions at massive scale.
**Anti-patterns specific to this kind of product:** Git operations directly on app servers (Gitaly abstraction is necessary at scale); MySQL without read replicas per region (PR fan-out is read-heavy); synchronous webhook delivery (must be async with retry).
**Citations (where available):** Existing knowledge (GitHub Engineering blog has extensive documentation on Gitaly, Spokes, Blackbird, DGit)

---

### Stripe
**Category:** Fintech
**Primary pattern(s):** Idempotency-first API + event-driven payments pipeline + multi-region active-active
**Key components:**
- Idempotency keys: every payment operation accepts a client-supplied key; server deduplicates and returns cached response for retries — critical for retry safety
- State machine: PaymentIntent uses explicit transitions (requires_payment_method → requires_confirmation → requires_action → processing → succeeded); predictable and auditable
- Webhook delivery: async event delivery for non-synchronous outcomes (ACH, SEPA); retry-with-backoff; webhook signatures for authenticity
- Layered API: new APIs (PaymentIntents, 2019) layered over legacy Charges API for backward compatibility
- Multi-region active-active: US-East, US-West, EU-Central, Asia-Pac; isolated failure domains; double-entry bookkeeping ledger
**Scale-up moves (known or inferred):**
- 10k users → Idempotency keys from day one (correctness, not scale). State machine for payment flows.
- 100k users → Async webhook delivery with retry queue. Rate limiting per API key.
- 1M users → Multi-region for payment resilience. Ledger as append-only accounting record.
- 10M users → Hundreds of billions in annual volume; thousands of TPS; 120+ country payment methods.
**Anti-patterns specific to this kind of product:** Synchronous payment confirmation (async outcomes like ACH require event-driven delivery); no idempotency keys (retry storms cause duplicate charges); mutable payment records (ledger must be append-only for audit); no webhook signature verification (security gap for integrators).
**Citations (where available):** [Stripe Dev Blog — Payment API design](https://stripe.dev/blog/payment-api-design) + [Stripe Engineering blog](https://stripe.com/blog/engineering) + [observabilityguy.medium.com Stripe architecture](https://observabilityguy.medium.com/the-architecture-behind-stripes-global-payments-in-seconds-52c834dc3961)

---

### Shopify
**Category:** Commerce
**Primary pattern(s):** Multi-tenant Rails monolith → modular decomposition + Kafka event bus + sharded MySQL (Vitess)
**Key components:**
- Canonical "modular monolith done right at scale": core Rails app internally decomposed into components with explicit boundaries
- Database: MySQL sharded via Vitess; each shop (tenant) assigned to a pod; pod = shard unit
- BFCM scaling: cell-based pod architecture absorbs Black Friday traffic by isolating tenants; 2023 BFCM: $9.3B in merchant sales, 3.1M requests/min peak, zero downtime
- Kafka: event bus for order events, inventory updates, webhook delivery
- Edge: Cloudflare for DDoS protection and edge caching; custom Oxygen runtime for Hydrogen (React storefront) on Cloudflare Workers
**Scale-up moves (known or inferred):**
- 10k users → Rails + MySQL. Single-tenant deployments still monolithic.
- 100k users → Vitess for MySQL sharding by shop. Kafka for order event pipeline.
- 1M users → Pod (cell) architecture. Each pod handles N shops; enterprise shops get dedicated pods.
- 10M users → BFCM-grade scale; Cloudflare edge for storefront; zero-downtime at 3.1M req/min.
**Anti-patterns specific to this kind of product:** All shops on shared DB without tenant isolation (noisy neighbor during flash sales); synchronous inventory updates in checkout path (use saga: hold → charge → confirm); no event bus for order processing (direct service calls don't scale for 3rd-party integrations).
**Citations (where available):** Existing knowledge (Shopify Engineering blog extensive BFCM postmortems)

---

### Uber
**Category:** Marketplace
**Primary pattern(s):** Microservices + geo-partitioned data + real-time dispatch engine
**Key components:**
- Dispatch: supply-demand matching engine as stateful service with geo cells; each city/region is a cell with its own dispatch instance
- Trip data: H3 hexagonal grid for geo-index; PostgreSQL + PostGIS for persistence
- Real-time location: driver location updates (~4/sec per driver) flow through Kafka; location index updated in Redis with TTL
- Surge pricing: event-driven pipeline consuming supply/demand events to compute price multipliers
- Storage: Cassandra for high-write trip data; MySQL for relational records; Docstore (Uber's document store over MySQL)
- Observability: M3 (Uber's open-source time-series metrics system); Jaeger for distributed tracing
**Scale-up moves (known or inferred):**
- 10k users → Postgres + Redis for location index. Single dispatch service.
- 100k users → Geo-cell dispatch (one instance per city). Kafka for location event pipeline.
- 1M users → Cassandra for high-write trip data. PostGIS for geo-index. Surge pricing as separate service.
- 10M users → 5,000+ microservices; 5M+ trips/day; 15M+ rides/day at peak; M3 + Jaeger observability at scale.
**Anti-patterns specific to this kind of product:** Single global dispatch instance (geo-cell isolation is required for latency and resilience); driver location in DB without TTL cache (Postgres cannot handle 4 updates/sec × millions of drivers); surge pricing computed synchronously in the dispatch path.
**Citations (where available):** Existing knowledge (Uber Engineering blog is one of the most detailed in the industry)

---

### Airbnb
**Category:** Marketplace
**Primary pattern(s):** SOA / microservices + GraphQL BFF + data warehouse + ML inference layer
**Key components:**
- Service-oriented migration (2012–2017): from Rails monolith to hundreds of services in Java/Kotlin/Go
- GraphQL federation (2020+): Apollo Federation for unified API gateway over microservices; frontend uses GraphQL as BFF
- Search: AirSearch service combining availability, pricing, and ML ranking
- Payments: separate payment service with complex multi-currency and multi-entity accounting
- ML platform: Bighead (internal ML platform) for model training + Bighead Serving for online inference; integrated into pricing, ranking, fraud detection
- Reservations: saga-based distributed transaction (hold inventory → charge payment → confirm)
**Scale-up moves (known or inferred):**
- 10k users → Rails monolith. Simple search with Postgres full-text.
- 100k users → Extract search as separate service. Payment service with multi-currency.
- 1M users → GraphQL federation as BFF. ML ranking in search pipeline.
- 10M users → 7M+ listings; 150M+ users; Bighead ML platform; saga-based booking at global scale.
**Anti-patterns specific to this kind of product:** Availability check + payment charge in a single synchronous transaction (use saga: hold → charge → confirm with compensating cancel); ML ranking in the main search query path without a separate inference tier (latency spikes); GraphQL without DataLoader (N+1 queries across listings, photos, pricing).
**Citations (where available):** Existing knowledge (Airbnb Engineering blog documented SOA migration and ML platform extensively)

---

### YouTube
**Category:** Media
**Primary pattern(s):** CDN-first video delivery + event-driven transcoding + sharded MySQL (Vitess)
**Key components:**
- Video storage: videos in Google's Colossus distributed file system; served from ~80 PoPs globally via CDN
- Transcoding: upload triggers async pipeline producing 10+ output formats/resolutions per video
- Database: MySQL with Vitess for sharding at massive scale; Vitess open-sourced and adopted by Slack, GitHub, PlanetScale
- Comments/metadata: Spanner for globally consistent metadata; Bigtable for time-series engagement data
- Recommendation: collaborative filtering + deep learning; one of the highest-stakes ML systems by engagement impact
**Scale-up moves (known or inferred):**
- 10k users → S3 + FFmpeg transcoding + CloudFront CDN. Single MySQL instance.
- 100k users → Async transcoding pipeline (queue-based). Multiple CDN PoPs.
- 1M users → Vitess for MySQL sharding. Dedicated recommendation service.
- 10M users → 500+ hours uploaded/minute; 2B+ logged-in users/month; Colossus + 80 CDN PoPs; Spanner for metadata consistency.
**Anti-patterns specific to this kind of product:** Synchronous transcoding in the upload request path (must be async queue); serving video from origin without CDN (impossible at any meaningful scale); single MySQL without sharding for video metadata at 100M+ videos.
**Citations (where available):** Existing knowledge (YouTube/Google engineering papers + Vitess documentation)

---

## Step 4 — Output template

When Bryl returns his architecture recommendation, he uses EXACTLY this template:

~~~
## Architecture Recommendation: <project>

**Picked pattern:** <pattern name>
**Reference projects using it:** <list from Step 3>
**Inferred dimensions:**
- Scale: <10k / 100k / 1M / 10M>
- Team: <1-3 / 4-10 / 10+>
- Consistency: <eventual / strong / mixed>
- Budget: <lean / standard / unconstrained>
- Input source: <named product | URL | screenshot | description>

### Architecture diagram

```mermaid
[Mermaid flowchart or system diagram showing the components and data flow]
```

### Why this pattern matters here
[3-5 sentences: what specific problem it solves at the user's stated scale + needs.
Reference the decision rubric — explain which dimensions drove the pick.]

### Scaling roadmap
- **10k users:** <stack, infra, what you DON'T need yet>
- **100k users:** <changes — read replicas? cache layer? sharding?>
- **1M users:** <changes — CDN? geo-distribution? CQRS split?>
- **10M users:** <changes — cell-based? multi-region? data tier rewrite?>

### Maintenance playbook
- **Watch:** <key metrics — p99 latency, error rate, queue depth, cache hit ratio>
- **Alert on:** <specific thresholds>
- **Monthly hygiene:** <log rotation, index review, dependency audit>
- **Quarterly:** <load test, capacity review, runbook update>

### Anti-patterns to avoid for this architecture
- <pattern-specific traps, drawn from the catalog entry>

### Estimated cost shape (rough monthly $, from research digest)
- 10k:  $X-Y
- 100k: $X-Y
- 1M:   $X-Y
~~~

---

## Reminders for the agent invoking this skill

- The pattern catalog is grounded in May 2026 research. Status flags (ACTIVE / DECLINING / STILL_MAINSTREAM) reflect that point in time.
- For URL/screenshot inputs, classification is a HYPOTHESIS, not a verdict. State assumptions in the output.
- Cost shapes are rough — they reflect mainstream stack pricing, not specific cloud provider quotes. State the assumption "rough monthly $".
- If the user's project doesn't match any reference and isn't typical of any cataloged pattern, fall back to Mode D (pure description rubric) and explain that no close reference was found.
