# System Design Research Digest — May 2026

Source notes: this digest mixes existing knowledge (clearly labeled) with targeted WebSearch validation (with citations). WebSearches run: 6. WebFetches run: 3 (Discord engineering blog, Stripe dev blog, AWS pricing deep-dive).

---

## 1. Pattern catalog validation

### 1. Monolith
- **Status (May 2026):** STILL_MAINSTREAM
- **Note:** Traditional monoliths remain dominant for early-stage startups, internal tools, and teams under ~10 engineers. Amazon Prime Video's 2023 reversion from microservices to a monolith reignited the conversation; in 2025 this narrative solidified — monolith-first is now an accepted default for new projects, not a shame. The key question is "when to split," not "why aren't you already split."
- **Source:** existing knowledge + [Monolith vs Microservices 2025 — JavaCodeGeeks](https://www.javacodegeeks.com/2025/12/microservices-vs-modular-monoliths-in-2025-when-each-approach-wins.html)

### 2. Modular monolith
- **Status:** ACTIVE (rising)
- **Note:** In 2025 the modular monolith crossed from "alternative" to "serious competitor." 89% of orgs have adopted microservices but many are selectively reversing specific services back into structured monoliths. Key property: single deployable artifact, single process, but internal modules have explicit contracts and no shared data access. Strongly favored for teams under ~20 engineers or domains still in flux.
- **Source:** [Microservices vs. Modular Monoliths in 2025 — JavaCodeGeeks](https://www.javacodegeeks.com/2025/12/microservices-vs-modular-monoliths-in-2025-when-each-approach-wins.html) + [ByteByteGo](https://blog.bytebytego.com/p/monolith-vs-microservices-vs-modular)

### 3. Microservices
- **Status:** STILL_MAINSTREAM (with caution)
- **Note:** Microservices remain the default for large-scale systems with multiple independent teams. However, the discourse in 2025 has shifted strongly toward "microservices when justified" — premature decomposition is now labeled an anti-pattern in mainstream engineering writing. Teams with fewer than 5–10 engineers routinely cited as the wrong context.
- **Source:** existing knowledge + [florian-kraemer.net "Microservices are rarely what you need" (Oct 2025)](https://florian-kraemer.net/software-architecture/2025/10/20/Microservices-are-rarely-what-you-need.html)

### 4. Serverless / FaaS
- **Status:** ACTIVE (maturing)
- **Note:** Serverless has evolved well past simple function-as-a-service into full application architectures — managed databases, storage, APIs, and compute in unified offerings (Vercel, Supabase, Cloudflare ecosystem). Stateful serverless (Durable Objects, resumable workflows) is a 2024–2025 shift enabling workflows that were previously only viable in container fleets. Cold start latency is still the canonical pain point but is less severe in major platforms.
- **Source:** [tensorblue.com Emerging Backend Architectures 2026](https://tensorblue.com/blog/emerging-backend-architectures-for-2026-microservices-serverless-and-beyond) + existing knowledge

### 5. Event-driven
- **Status:** STILL_MAINSTREAM
- **Note:** Event-driven remains the dominant pattern for decoupling services at scale. Kafka and similar log-based brokers are industry standard for high-throughput event pipelines. The 2024–2025 addition is "event mesh" patterns that span clouds and edge nodes. Webhook-based event delivery (Stripe's model) remains the standard for SaaS integrations.
- **Source:** existing knowledge + [Stripe Dev Blog — Payment API design](https://stripe.dev/blog/payment-api-design)

### 6. CQRS
- **Status:** ACTIVE (specialized)
- **Note:** CQRS is mainstream in high-read-to-write-ratio systems and DDD-influenced codebases, but not a default recommendation. The 2025 consensus: adopt CQRS only when read and write models have genuinely diverged access patterns. Operational complexity cost (separate models, eventual consistency plumbing) is frequently underestimated.
- **Source:** existing knowledge

### 7. Event sourcing
- **Status:** ACTIVE (specialized, declining in naive adoption)
- **Note:** Event sourcing adoption peaked around 2021–2022 and has somewhat receded as teams discovered snapshot management and projection rebuild costs. Still the right choice for audit-critical domains (finance, compliance, gaming inventory) but no longer trendy as a general-purpose pattern. Frequently paired with CQRS.
- **Source:** existing knowledge

### 8. Hexagonal / Clean architecture
- **Status:** STILL_MAINSTREAM
- **Note:** Hexagonal (Ports and Adapters) / Clean Architecture remains the dominant internal structure recommendation for any non-trivial codebase. Widely taught and adopted in 2025. The pattern's value is testability (core domain has no infrastructure dependencies). Common criticism: over-engineering for CRUD-heavy apps.
- **Source:** existing knowledge

### 9. Cell-based architecture
- **Status:** ACTIVE (mainstreaming from niche)
- **Note:** Cell-based architecture moved from Netflix/Tumblr-scale curiosity to broader adoption in 2024–2025. Key insight: cells are orthogonal to microservices — you can have microservices arranged in cells. Each cell is an independent deployment unit with its own compute, data, and networking, providing tenant isolation and bounded failure domains. Discord's message indexing uses a multi-cluster cell design (40 Elasticsearch clusters organized as cells). Hybrid: microservices for modularity + cells for failure isolation and tenant partitioning.
- **Source:** [TechTarget: Cell-based vs microservices](https://www.techtarget.com/searchapparchitecture/tip/Exploring-cell-based-architecture-vs-microservices) + [maddevs.io cell-based](https://maddevs.io/blog/cell-based-architecture-vs-microservices/) + [Discord engineering blog (WebFetch)](https://discord.com/blog/how-discord-indexes-trillions-of-messages)

### 10. Read-replica scaling
- **Status:** STILL_MAINSTREAM
- **Note:** Adding read replicas to a primary relational database remains the most common first scaling move for read-heavy workloads. Managed Postgres (RDS, Aurora, Supabase, Neon) makes this operationally trivial. Aurora Global Database and CockroachDB extend the pattern to multi-region. Still the first recommendation before sharding.
- **Source:** existing knowledge

### 11. Sharded data
- **Status:** STILL_MAINSTREAM (at scale)
- **Note:** Horizontal sharding by a partition key (user_id, tenant_id, guild_id) remains the standard approach for datasets that exceed single-node capacity. Discord shards by guild_id for message storage. Vitess (YouTube's sharding layer for MySQL) is in broad use. PlanetScale (based on Vitess) made sharding accessible to mid-scale teams. The pattern is not a starting point — it follows read-replica exhaustion.
- **Source:** existing knowledge + Discord WebFetch

### 12. CDN-cached delivery
- **Status:** STILL_MAINSTREAM
- **Note:** Serving static assets and cacheable API responses via CDN is table stakes. In 2026 the CDN layer has expanded: Cloudflare, Vercel, and Fastly now host edge compute alongside caching, blurring CDN and application server. "CDN-first" architecture (pushing business logic to the edge) is an emerging pattern for latency-critical paths.
- **Source:** existing knowledge + [digitalapplied.com Edge Computing 2026](https://www.digitalapplied.com/blog/edge-computing-2026-web-performance-architecture)

### 13. Saga / orchestration
- **Status:** ACTIVE
- **Note:** Sagas remain the standard pattern for distributed transactions across microservices. Choreography-based sagas (event chains) vs orchestration-based (central coordinator like Temporal) is the key design decision. Temporal.io has become the dominant orchestration platform in 2024–2025, abstracting retry, state, and compensation logic. Its adoption signals growing comfort with workflow-as-code.
- **Source:** existing knowledge

### 14. BFF (Backend for Frontend)
- **Status:** STILL_MAINSTREAM
- **Note:** BFF pattern is standard in multi-platform product teams (web, iOS, Android each get a tailored API surface). GraphQL as BFF is common at scale (GitHub, Shopify). The 2024–2025 shift: tRPC and similar type-safe RPC tools are being used as lightweight BFF alternatives in TypeScript full-stack stacks, avoiding the operational overhead of a separate GraphQL server.
- **Source:** existing knowledge

### 15. API gateway
- **Status:** STILL_MAINSTREAM
- **Note:** API gateways (Kong, AWS API Gateway, Apigee, Nginx) handle cross-cutting concerns: auth, rate limiting, routing, request validation. In 2025, the boundary between API gateway and service mesh blurs further. Cloudflare's AI Gateway (2024) extended the pattern to proxy and cache AI inference calls — a new application of the classic pattern.
- **Source:** existing knowledge

### 16. Service mesh
- **Status:** ACTIVE (enterprise-focused)
- **Note:** Service meshes (Istio, Linkerd, Cilium) provide mTLS, traffic policy, and observability between services in Kubernetes clusters. Adoption is strong in enterprises running 50+ microservices. Smaller teams increasingly question the operational overhead. eBPF-based meshes (Cilium) gained traction in 2024 as lower-overhead alternatives to sidecar proxies.
- **Source:** existing knowledge

### 17. Multi-tenant SaaS
- **Status:** STILL_MAINSTREAM
- **Note:** Multi-tenant SaaS architecture (shared infrastructure, tenant isolation at application layer) is the default for B2B SaaS. Three isolation models: shared database/shared schema (cheapest), shared database/separate schema (common), separate database per tenant (most isolated, most expensive). Cell-based architecture is increasingly the implementation vehicle for tenant isolation at scale.
- **Source:** existing knowledge

### 18. Pub/Sub fan-out
- **Status:** STILL_MAINSTREAM
- **Note:** Pub/sub fan-out (Kafka topics, Google Pub/Sub, AWS SNS/SQS, Redis Streams) is standard for notification delivery, real-time updates, and pipeline triggers. Discord's guild message broadcast uses fan-out through Elixir/BEAM processes, with relay processes each handling up to 15,000 users. The pattern's challenge at extreme scale is hot partitions (one topic with millions of subscribers).
- **Source:** existing knowledge + Discord search results

### 19. Write-ahead log / Kafka-as-source-of-truth
- **Status:** ACTIVE
- **Note:** Using Kafka (or Redpanda, Pulsar) as the durable source of truth for change data capture (CDC) is mainstream in data-intensive systems. Debezium for CDC from relational databases into Kafka is a standard pattern in 2024–2025. The WAL pattern underpins event sourcing implementations and the lakehouse ingestion layer. Redpanda has gained adoption as a drop-in Kafka replacement with better operational simplicity.
- **Source:** existing knowledge

### 20. Lakehouse / OLAP separation
- **Status:** ACTIVE (accelerating)
- **Note:** Separating OLTP (transactional) and OLAP (analytical) workloads is essential at scale. The lakehouse pattern (Databricks Delta Lake, Apache Iceberg, AWS Athena on S3) unifies data lake storage with ACID table semantics, replacing traditional data warehouse + data lake splits. In 2025, Iceberg has become the standard open table format. ClickHouse is increasingly used as a real-time OLAP layer for product analytics without full data warehouse overhead.
- **Source:** existing knowledge

---

## 2. Reference project architectures

### 1. Twitter / X
- **Primary pattern:** Event-driven + fan-out-on-write + read-replica + CDN-cached timeline
- **Key components:**
  - Fan-out service: on tweet creation, pre-computes timeline by writing to followers' timeline caches (Redis), except for high-follower accounts (fan-out-on-read for celebrities > ~1M followers)
  - Hot/cold cache tiers: Redis for active timelines (hot), Memcached fallback, persistent storage in Manhattan (Twitter's distributed KV store)
  - Flock service: social graph service storing follower/following relationships separately
  - Media delivery: all images/video served via CDN with separate media processing pipeline (transcoding)
  - Real-time: server-sent events for live timeline updates, not WebSocket for most clients
- **Known scale milestones:** ~500M tweets/day at peak Twitter; timeline fanout was the canonical "thundering herd" problem (Lady Gaga tweet example); moved to hybrid fan-out after follower-count explosion
- **Source:** existing knowledge (widely documented in engineering archives)

### 2. Reddit
- **Primary pattern:** Modular monolith → microservices migration (ongoing) + CDN-cached pages + vote aggregation
- **Key components:**
  - Postgres as primary store; migrated to Cassandra for comment trees at scale
  - Vote counting: eventual consistency via Redis counters flushed to Postgres on intervals
  - Feed ranking: precomputed feeds using "hot" algorithm (Wilson score / time decay)
  - CDN: Fastly for HTML and asset caching; Reddit Insights (traffic reporting) decoupled from serving path
  - Real-time: WebSocket for live comment updates
- **Known scale milestones:** Famously long-running Rails monolith; began microservices migration ~2017; still completing as of 2024
- **Source:** existing knowledge

### 3. Instagram
- **Primary pattern:** Event-driven + sharded Postgres + CDN media delivery
- **Key components:**
  - Django/Python backend; PostgreSQL sharded by user_id (pgbouncer for connection pooling)
  - Cassandra for activity feeds and social graph at scale
  - Photo/video storage: stored in object storage (originally s3-compatible internal system), served via CDN
  - Push notifications: event-driven pipeline from action → Kafka → notification workers → APNs/FCM
  - AI ranking: separate inference tier for feed ranking (not in main request path)
- **Known scale milestones:** At acquisition (2012): 1M users, 3 engineers, on AWS with sharded Postgres. Scaling story is the canonical "small team, big scale" reference.
- **Source:** existing knowledge (extensively published by Instagram engineering team)

### 4. TikTok
- **Primary pattern:** AI-augmented recommendation + CDN-first video delivery + event-driven engagement pipeline
- **Key components:**
  - For You Page (FYP): recommendation model consuming real-time engagement signals (watch time, replay, share) via event stream
  - Video delivery: heavy pre-caching and CDN prefetch; adaptive bitrate streaming (HLS/DASH)
  - Content ingestion: video transcoding pipeline at ingest (multiple resolutions/formats)
  - Engagement signals: Kafka pipeline for real-time feature generation feeding ML model serving
  - Dual-stack: ByteDance's internal systems (China) vs global stack (different cloud vendors)
- **Known scale milestones:** 1B+ MAU; recommendation pipeline processes billions of interactions/day; video delivery is their single largest infra cost
- **Source:** existing knowledge (ByteDance has limited public engineering content; reconstructed from industry analysis)

### 5. Discord
- **Primary pattern:** Event-driven + sharded real-time messaging + cell-based search
- **Key components:**
  - Real-time messaging backend: Elixir/BEAM (Erlang VM); chosen for concurrency model and reliability
  - Guild state: each guild's online presence maintained as a distributed process tree; relay processes handle fan-out to up to 15,000 users each
  - Message storage: migrated from Cassandra to ScyllaDB (C++ Cassandra-compatible, better performance); then added Elasticsearch cell-based search
  - Search: 40 Elasticsearch clusters organized as cells, sharded by guild_id (guild messages) and user_id (DMs); Big Freaking Guilds get dedicated clusters; median query latency improved from 500ms → <100ms after cell migration
  - Passive connections: >90% of user-guild connections marked passive for large servers, reducing fan-out overhead dramatically
  - Milestone: scaled to 1M+ online users in a single MidJourney server (2024, via relay + passive connection architecture)
- **Source:** [Discord engineering blog — How Discord Indexes Trillions of Messages (WebFetch)](https://discord.com/blog/how-discord-indexes-trillions-of-messages) + [InfoQ Discord/MidJourney 2024](https://www.infoq.com/news/2024/01/discord-midjourney-performance/)

### 6. Slack
- **Primary pattern:** Event-driven + WebSocket-based real-time + sharded multi-tenant data
- **Key components:**
  - Channels backed by MySQL sharded by workspace (tenant); each workspace is a shard unit
  - Real-time: WebSocket connections maintained per client; message fanout via Kafka → worker processes → WebSocket servers
  - Search: Elasticsearch per workspace; at enterprise scale, dedicated clusters per large tenant
  - Asset delivery: files stored in S3, served via Slack CDN
  - Cell-like isolation: each workspace is a logical cell; enterprise-tier workspaces can get dedicated infrastructure
- **Known scale milestones:** 10M+ DAU in 2019; 32M simultaneous users (peak COVID 2020); workspace-as-shard enables independent scaling
- **Source:** existing knowledge (Slack engineering blog extensively documented the sharding approach)

### 7. Notion
- **Primary pattern:** Collaborative CRDT sync + PostgreSQL block store + event-driven notifications
- **Key components:**
  - Block-based data model: every piece of content (page, paragraph, list item) is a block with parent/child relationships stored in Postgres
  - Real-time collaboration: CRDT (Conflict-free Replicated Data Type) operational transforms for concurrent edits; WebSocket for live sync
  - Single-table design in Postgres: all blocks in one table with polymorphic type field; enabled rapid iteration but required careful index design
  - Full-text search: migrated from naive Postgres full-text to dedicated search service
  - Export/import: background job queue for heavy exports (PDF, HTML)
- **Known scale milestones:** Notion famously hit scaling issues with their single-table Postgres design around 2021 (wrote "Herding elephants" post); solved with partitioning and caching
- **Source:** existing knowledge (Notion engineering blog — "Herding elephants" and related posts)

### 8. Linear
- **Primary pattern:** Local-first sync engine + PostgreSQL backend + event-driven updates
- **Key components:**
  - Local-first architecture: full application state synced to client SQLite; operations applied locally then synced to server (optimistic UI)
  - Sync engine: custom protocol syncing delta operations; server is authoritative but client is functional offline
  - PostgreSQL with logical replication used to push updates to sync workers
  - GraphQL API for external integrations
  - Minimal microservices: purposefully kept architecture simple; small team (~50 engineers) maintains remarkably fast product
- **Known scale milestones:** Public case study for local-first done right; cited alongside Figma and Liveblocks as local-first success stories
- **Source:** existing knowledge (Linear has described their sync engine architecture publicly)

### 9. Figma
- **Primary pattern:** Operational transforms (OT) collaborative editing + CRDT-adjacent sync + CDN-delivered canvas
- **Key components:**
  - Real-time collaboration: server-based operational transforms; all edits routed through a central server that resolves conflicts and broadcasts to other clients (different from pure CRDT)
  - Canvas rendering: WebGL-based renderer in browser; heavy use of Web Workers to keep rendering off main thread
  - File storage: design files stored as binary protobuf blobs in S3; version history as delta chain
  - Multiplayer infra: dedicated "multiplayer" service in Rust handling OT and WebSocket fanout; critical path for <50ms edit latency
  - CDN: static assets and fonts globally distributed; server-rendered thumbnails cached
- **Known scale milestones:** Figma's multiplayer architecture post (2019) is a canonical OT reference; at acquisition (2022) at ~4M users
- **Source:** existing knowledge (Figma engineering blog "How Figma's multiplayer technology works")

### 10. GitHub
- **Primary pattern:** Distributed Git storage + MySQL cluster + event-driven CI/CD pipeline
- **Key components:**
  - Git object storage: custom Gitaly service (Go) abstracts Git operations; repos stored on distributed file systems; DGit/Spokes for geo-replication (3-way replication across data centers)
  - Database: MySQL with custom GitHub-built tooling (Vitess-adjacent sharding); read replicas per data center
  - Actions (CI/CD): event-driven job dispatch; ephemeral runners (VMs or containers); queue-based work distribution
  - Pull request fanout: PR events publish to internal event bus consumed by webhooks, notifications, Actions triggers
  - Search: Elasticsearch for code search; "Blackbird" (GitHub's internal code search) rebuilt for semantic + syntactic search (2023)
- **Known scale milestones:** 100M+ repositories; 420M+ push events/day; DGit ensures ~0 data loss on node failure
- **Source:** existing knowledge (GitHub Engineering blog has extensive documentation on Gitaly, Spokes, Blackbird)

### 11. Stripe
- **Primary pattern:** Idempotency-first API + event-driven payments pipeline + multi-region active-active
- **Key components:**
  - Idempotency keys: every payment operation accepts a client-supplied idempotency key; server deduplicates and returns cached response for duplicate requests — critical for retry safety
  - State machine: PaymentIntent uses explicit state transitions (`requires_payment_method` → `requires_confirmation` → `requires_action` → `processing` → `succeeded`); predictable and auditable
  - Webhook delivery: async event delivery for non-synchronous payment outcomes (ACH, SEPA, etc.); retry-with-backoff; webhook signatures for authenticity
  - Layered API: new APIs (PaymentIntents, 2019) layered over legacy Charges API, preserving backward compatibility while enabling new payment methods
  - Multi-region: active-active across US-East, US-West, EU-Central, Asia-Pac; isolated failure domains
  - Ledger: double-entry bookkeeping in an internal accounting ledger ensures every debit has a matching credit
  - Scale: hundreds of billions in payment volume annually; thousands of transactions/second; 120+ countries
- **Source:** [Stripe Dev Blog — Payment API design (WebFetch)](https://stripe.dev/blog/payment-api-design) + [stripe.com/blog/engineering](https://stripe.com/blog/engineering) + [observabilityguy.medium.com Stripe architecture](https://observabilityguy.medium.com/the-architecture-behind-stripes-global-payments-in-seconds-52c834dc3961)

### 12. Shopify
- **Primary pattern:** Multi-tenant Rails monolith → modular decomposition + Kafka event bus + sharded MySQL (Vitess)
- **Key components:**
  - Shopify's architecture is the canonical "modular monolith done right at scale" example: core platform is a Rails app but internally decomposed into components with explicit boundaries
  - Database: MySQL sharded via Vitess; each shop (tenant) assigned to a pod; pod = shard unit
  - BFCM scaling: Shopify's Black Friday / Cyber Monday load is a public engineering benchmark; cell-based pod architecture absorbs traffic spikes by isolating tenants
  - Kafka: event bus for order events, inventory updates, webhook delivery
  - Edge: Cloudflare for DDoS protection and edge caching of storefront pages; custom Oxygen runtime for Hydrogen (their React storefront framework) on Cloudflare Workers
- **Known scale milestones:** 2023 BFCM: $9.3B in merchant sales, peak 3.1M requests/min; zero downtime
- **Source:** existing knowledge (Shopify Engineering blog has extensive BFCM postmortems)

### 13. Uber
- **Primary pattern:** Microservices + geo-partitioned data + real-time dispatch engine
- **Key components:**
  - Dispatch: supply-demand matching engine runs as a stateful service with geo cells; each city/region is a cell with its own dispatch instance
  - Trip data: custom geo-index (H3 hexagonal grid) for efficient proximity queries; PostgreSQL + PostGIS for persistence
  - Real-time location: driver location updates (~4/sec per driver) flow through Kafka; location index updated in Redis with TTL
  - Surge pricing: event-driven pipeline consuming supply/demand events to compute price multipliers
  - Storage: Cassandra for high-write trip data; MySQL for relational records; Docstore (Uber's document store over MySQL + Schemaless)
  - Observability: M3 (Uber's time-series metrics system, open-sourced); Jaeger for distributed tracing
- **Known scale milestones:** 5M+ trips/day; 15M+ rides/day at peak; 5,000+ microservices
- **Source:** existing knowledge (Uber Engineering blog is one of the most detailed in the industry)

### 14. Airbnb
- **Primary pattern:** SOA / microservices + GraphQL BFF + data warehouse + ML inference layer
- **Key components:**
  - Service-oriented migration (2012–2017): from Rails monolith to hundreds of services in Java/Kotlin/Go
  - GraphQL federation (2020+): adopted Apollo Federation for unified API gateway over microservices; Airbnb's frontend uses GraphQL as BFF
  - Search: custom relevance ranking pipeline; AirSearch service combines availability, pricing, and ML ranking
  - Payments: separate payment service with complex multi-currency and multi-entity accounting
  - ML platform: Bighead (Airbnb's internal ML platform) for model training + Bighead Serving for online inference; integrated into pricing, ranking, fraud detection
  - Reservations: Saga-based distributed transaction for booking (hold inventory → charge payment → confirm)
- **Known scale milestones:** 7M+ listings; 150M+ users; search and pricing ML runs on billions of price-points
- **Source:** existing knowledge (Airbnb Engineering blog extensively documented SOA migration and ML platform)

### 15. YouTube
- **Primary pattern:** CDN-first video delivery + event-driven transcoding + sharded MySQL (Vitess)
- **Key components:**
  - Video storage: videos stored in Google's Colossus distributed file system; served from ~80 PoPs globally via CDN
  - Transcoding: upload triggers async pipeline producing 10+ output formats/resolutions per video
  - Database: MySQL with Vitess for sharding at massive scale; Vitess was open-sourced and adopted broadly
  - Comments/metadata: Spanner for globally consistent metadata where needed; Bigtable for time-series engagement data
  - Recommendation: collaborative filtering + deep learning; YouTube's recommendation is one of the highest-stakes ML systems in the world by engagement impact
  - Search: custom indexing pipeline; YouTube search processes query + engagement signals for ranking
- **Known scale milestones:** 500+ hours of video uploaded per minute; 2B+ logged-in users/month; Vitess (open-sourced 2012) is now used by Slack, GitHub, PlanetScale
- **Source:** existing knowledge (YouTube/Google engineering papers + Vitess documentation)

---

## 3. Cost shapes by user tier

Best-effort rough monthly $ ranges using mainstream stack assumptions: managed Postgres (Aurora or RDS), containerized compute (ECS/EKS or equivalent), CDN (CloudFront), Redis cache, and basic observability (Datadog starter or equivalent). All figures assume AWS us-east-1 pricing as baseline. Hidden costs (data transfer, NAT gateway, EBS snapshots) add 15–30% to listed compute/db numbers — included in ranges below.

| Tier | Range monthly $ | Breakdown notes |
|------|-----------------|-----------------|
| 10k MAU | $150–$500 | Compute: 2x t3.medium ($60–80); DB: RDS t3.small or Aurora Serverless v2 ($50–100); CDN: minimal ($5–15); Redis: t3.micro ElastiCache ($15–25); Observability: free tier / self-hosted ($0–50); Data transfer: modest ($10–30). Low end = single-region, minimal HA. High end = multi-AZ, managed observability. |
| 100k MAU | $1,200–$4,000 | Compute: 4–8x m5.large or ECS autoscaling ($400–800); DB: Aurora 2 vCPU + 1 read replica ($300–600); CDN: ~500 GB/mo CloudFront ($40–80); Redis: r6g.large ($130–200); Observability: Datadog/Grafana Cloud ($200–400); Data transfer + NAT: ($100–300). Low end = careful optimization. High end = full managed stack, multi-AZ. |
| 1M MAU | $8,000–$25,000 | Compute: EKS cluster 10–20 nodes m5.xlarge ($1,400–2,800) + workers; DB: Aurora cluster 4–8 vCPU + 2–3 replicas ($1,500–3,000); CDN: 5–10 TB/mo ($400–850); Redis: r6g.xlarge cluster ($400–700); Observability: Datadog full ($1,000–2,000); Data transfer: significant ($1,000–3,000+); Background jobs/queues ($200–500). At 1M users, data egress is often the surprise — a 10 MB avg page × 1M users = ~10 TB, roughly $850 in CloudFront costs alone. |

**Important caveats:**
- Ranges are "rough mainstream stack assumptions" — not vendor quotes
- Video/media-heavy apps multiply CDN costs 5–20x
- These assume ~10–20% monthly active ratio from total registered users
- Source for component pricing: [mgt-commerce.com AWS Server Pricing 2026](https://www.mgt-commerce.com/blog/aws-cloud-server-pricing/) + [computingforgeeks.com AWS Costs Explained April 2026](https://computingforgeeks.com/aws-costs-explained-real-numbers/) + [spendark.com SaaS Hosting Cost Calculator 2026](https://spendark.com/calculator/saas/)

---

## 4. New patterns / shifts to incorporate

### 4.1 Cell-based architecture mainstreaming
- Was niche (Netflix, Tumblr) through ~2022; crossed into broader adoption in 2023–2025
- Now recommended as the isolation layer for any system requiring tenant-level failure isolation, not just hyperscale
- Discord's search infrastructure (40 Elasticsearch cells) is a public 2024 reference
- Shopify's "pod" architecture for tenant sharding is another live example
- **Actionable:** skill should present cell-based as a mature pattern, not an exotic one
- **Source:** [TechTarget cell-based vs microservices](https://www.techtarget.com/searchapparchitecture/tip/Exploring-cell-based-architecture-vs-microservices) + Discord WebFetch

### 4.2 Edge compute + serverless edge functions
- Three platforms dominate in 2026: Cloudflare Workers, Vercel Edge Functions, AWS CloudFront Functions
- Edge collapse latency from 150–300ms to <50ms for global users — a measurable conversion/SEO impact
- Pattern: "edge-first" — run auth, routing, A/B, personalization logic at the CDN PoP, not origin
- Stateful edge via Durable Objects (Cloudflare) changes the constraint model — edge is no longer purely stateless
- **Actionable:** add as distinct pattern or sub-pattern of CDN-cached delivery
- **Source:** [digitalapplied.com Edge Computing 2026](https://www.digitalapplied.com/blog/edge-computing-2026-web-performance-architecture) + [natlawreview.com edge serverless 2026](https://natlawreview.com/press-releases/edge-computing-and-serverless-hosting-gaining-ground-2026)

### 4.3 AI inference layer as architectural concern
- In 2025–2026, LLM inference endpoints have become a first-class infrastructure component alongside databases and queues
- Pattern: AI Gateway (proxy layer for LLM calls) provides caching, rate limiting, fallback routing — Cloudflare AI Gateway, Kong AI Gateway, Azure AI Gateway are concrete implementations
- Cost and latency of LLM calls require explicit capacity planning, separate from web tier
- Recommendation pipelines (TikTok, YouTube) are maturing from batch to real-time inference
- **Actionable:** skill should flag "AI inference tier" as a 2025-onward architectural concern worth calling out in system design discussions
- **Source:** [tensorblue.com Emerging Architectures 2026](https://tensorblue.com/blog/emerging-backend-architectures-for-2026-microservices-serverless-and-beyond) + existing knowledge

### 4.4 Local-first / sync engines
- Local-first architecture (app state in client SQLite/IndexedDB, synced to server) emerged as a named pattern around 2019 (Ink & Switch "Local-first software") and hit mainstream tooling availability in 2023–2025
- Implementations: Linear (custom sync engine), Figma (server-authoritative OT), Liveblocks (managed CRDT), ElectricSQL (Postgres → SQLite sync), Replicache
- Pattern solves: optimistic UI, offline support, real-time collaboration — at the cost of conflict resolution complexity
- **Actionable:** explicitly include in skill as a 2024-forward pattern for collaborative / offline-capable apps
- **Source:** existing knowledge + Linear/Notion public engineering posts

### 4.5 Stateful serverless / workflows-as-code
- Durable Objects (Cloudflare), Durable Functions (Azure), AWS Step Functions, and especially Temporal.io represent the maturation of stateful serverless
- Temporal specifically has become the dominant workflow orchestration platform in 2024–2025 for replacing custom saga logic, retry management, and distributed locking
- Pattern: model long-running business processes as durable workflows in code, not as database state machines
- **Actionable:** flag Temporal as the current standard tool when discussing Saga/orchestration pattern
- **Source:** existing knowledge (Temporal reached wide adoption; used by Stripe, Netflix, Coinbase, Uber)

### 4.6 eBPF-based networking and observability
- eBPF (extended Berkeley Packet Filter) enables kernel-level networking and observability without sidecar proxies
- Cilium (eBPF-based CNI + service mesh) has become the default Kubernetes network plugin at many large organizations in 2024–2025
- Reduces service mesh overhead compared to Envoy sidecar model
- **Actionable:** mention as evolution of service mesh pattern; recommend Cilium as 2025-forward default over Istio for teams prioritizing performance
- **Source:** existing knowledge

---

## 5. Anti-patterns surfaced by recent research

### AP-1: Premature microservices decomposition
- **Description:** Teams with fewer than 5–10 engineers decomposing into 10–20+ microservices before domain boundaries are understood
- **Why it fails:** Network overhead, distributed transaction complexity, separate deployment pipelines, and debugging difficulty outweigh any benefit when team is small or domain is still evolving
- **2025 evidence:** Major engineering voices (florian-kraemer.net Oct 2025, foojay.io 2025) explicitly calling this out. Amazon Prime Video reversal (2023) became the canonical public example
- **Recommendation:** Start with monolith or modular monolith; extract services only when a module has proven independence and team size justifies it

### AP-2: Serverless without observability budget
- **Description:** Adopting FaaS (Lambda, Cloud Functions) without allocating budget or time for distributed tracing, structured logging, and cold-start monitoring
- **Why it fails:** Cold start attribution, fan-out debugging, and cost anomaly detection require more sophisticated observability in serverless than in containerized workloads
- **Recommendation:** Treat observability (Datadog, Honeycomb, or OpenTelemetry + self-hosted) as a mandatory line item when adopting serverless

### AP-3: Multi-region without conflict resolution strategy
- **Description:** Deploying to multiple regions (active-active) without designing for concurrent writes to the same records
- **Why it fails:** "Active-active" implies every region can accept writes — without a conflict resolution strategy (last-write-wins, vector clocks, CRDTs, or region affinity routing), data corruption is inevitable
- **Recommendation:** Clarify write topology first: active-passive (one primary region), active-active-partitioned (writes route to user's home region), or true multi-master (requires CRDTs or consensus protocols like Paxos/Raft)

### AP-4: CQRS without operational maturity
- **Description:** Introducing CQRS (separate read/write models) in teams without experience managing eventual consistency and projection rebuilds
- **Why it fails:** Projection rebuilds on schema changes are expensive and operationally complex; eventual consistency introduces subtle bugs that surface under load; debugging split models requires understanding both sides simultaneously
- **Recommendation:** Apply CQRS only when read and write patterns are demonstrably incompatible (e.g., write-normalized DB, read-denormalized views), not as a default structure

### AP-5: CDN cache invalidation neglect
- **Description:** Serving dynamic content through CDN without a cache invalidation strategy, or treating CDN as only for static assets
- **Why it fails:** Stale content served to millions of users; cache stampede on invalidation; personalized content accidentally cached and served cross-user (severe security risk)
- **Recommendation:** Define cache-control headers explicitly per resource type; use surrogate keys / cache tags for targeted invalidation; never cache auth tokens or user-specific responses without vary headers

### AP-6: Sharding too early (or with the wrong key)
- **Description:** Implementing database sharding before exhausting read replicas and vertical scaling, or choosing a shard key that creates hot shards
- **Why it fails:** Sharding adds enormous operational complexity. Hot shard keys (e.g., shard by timestamp → all writes go to latest shard) destroy the benefit. Cross-shard queries become application-layer joins
- **Recommendation:** Shard only after read replicas + caching are insufficient. Choose shard key with high cardinality and even distribution (user_id typically good; created_at typically bad)

### AP-7: Synchronous inter-service calls for non-critical paths
- **Description:** Services making synchronous HTTP/gRPC calls to 3–5 downstream services in the hot path, without circuit breakers or timeouts
- **Why it fails:** Tail latency compounds multiplicatively (P99 of 5 serial services = 5× individual P99); one slow service degrades the entire request; no resilience if downstream is down
- **Recommendation:** For non-critical paths, use async messaging. For critical paths, implement circuit breakers (Resilience4j, Hystrix successor), timeouts, and fallbacks. Measure call chain depth

### AP-8: Ignoring the "egress tax"
- **Description:** Architecting for compute and database without accounting for cloud data transfer (egress) costs
- **Why it fails:** A 10 MB average page served to 1M users = 10 TB of data transfer = ~$850/month in CloudFront alone, before origin egress. Database replication across regions adds further egress. Teams discover this cost at scale unexpectedly
- **Recommendation:** Include data transfer in architecture cost modeling from day one. CDN with origin shield reduces origin egress. Evaluate Cloudflare (zero egress pricing) vs AWS for high-egress workloads
- **Source:** [computingforgeeks.com AWS Costs Explained April 2026](https://computingforgeeks.com/aws-costs-explained-real-numbers/) + [mgt-commerce.com AWS Pricing 2026](https://www.mgt-commerce.com/blog/aws-cloud-server-pricing/)

---

## Appendix: Search and fetch log

| # | Type | Query / URL | Key finding |
|---|------|-------------|-------------|
| 1 | WebSearch | cell-based architecture vs microservices 2025 2026 | Confirmed mainstreaming; hybrid model (microservices + cells) is emerging default |
| 2 | WebSearch | modular monolith vs microservices 2025 | Modular monolith is now "serious competitor"; Amazon Prime Video reversion cited |
| 3 | WebSearch | edge compute serverless patterns 2026 architecture trends | Cloudflare/Vercel/AWS dominate; stateful edge (Durable Objects) is 2024–2025 shift |
| 4 | WebSearch | AWS hosting cost SaaS 1 million users 2025 2026 monthly estimate | Confirmed egress tax; derived cost shape from component prices |
| 5 | WebSearch | Stripe system architecture engineering blog payments infrastructure | Confirmed idempotency, state machine, webhook, multi-region structure |
| 6 | WebSearch | Discord architecture scaling guilds messages engineering blog 2024 2025 | Confirmed Elixir BEAM, ScyllaDB migration, relay + passive connection model |
| 7 | WebFetch | discord.com/blog/how-discord-indexes-trillions-of-messages | Cell-based Elasticsearch: 40 clusters, latency 500ms→<100ms, Big Freaking Guilds pattern |
| 8 | WebFetch | stripe.dev/blog/payment-api-design | Confirmed PaymentIntent state machine, webhook async pattern, layered API design |
| 9 | WebFetch | mgt-commerce.com/blog/aws-cloud-server-pricing/ | AWS component prices; "hidden costs add 15–30%" confirmed; egress example quantified |
