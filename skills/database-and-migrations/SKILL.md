---
name: database-and-migrations
description: This skill should be used by Omhar whenever he designs tables, writes queries, changes a schema or connects a serverless app to Postgres (Supabase, Neon, RDS, or self-hosted), so the data is correct, fast and changed without downtime - table and constraint design, indexes proven with EXPLAIN ANALYZE, no N+1 queries, transactions and isolation for money and stock, connection pooling for serverless (Supabase Supavisor transaction mode on port 6543 with prepared statements off), and a safe migration playbook (lock_timeout, CREATE INDEX CONCURRENTLY, NOT VALID then VALIDATE, expand and contract, batched backfills, a rollback plan). Triggers on 'database design', 'schema', 'table design', 'index', 'slow query', 'EXPLAIN', 'N+1', 'transaction', 'deadlock', 'race condition in database', 'connection pool', 'too many connections', 'Supavisor', 'pgbouncer', 'prepared statement', 'migration', 'zero-downtime migration', 'alter table', 'backfill', 'Prisma', 'Drizzle'.
---

# Database and Migrations

The database is the one part of a backend you cannot simply redeploy. Get the shape and the
constraints right, prove queries are fast, and change it without locking out users.

**Who:** Omhar designs, writes and migrates; Custodio checks RLS and access; Gab runs backups
(`cloud-and-privacy`). Severity: a migration that can lock a busy table, a missing constraint that
allows bad money or stock data, or no pooler on serverless is **P1**; a missing index on a hot
query is P2.

## 1. Tables and constraints

- Every table: a primary key (UUID v7 or `bigint identity`), `created_at` and `updated_at`
  (`timestamptz`, UTC).
- The database enforces what must always be true: `NOT NULL`, `UNIQUE` (including the natural
  business key, e.g. one booking per slot, which also backs Custodio pillar 5), foreign keys with
  an explicit `ON DELETE`, and `CHECK` constraints (amount >= 0, status in an allowed set).
- Money as integer minor units (`bigint`) or `numeric`, never `float`. Times as `timestamptz`.
- Enum-like values: a `CHECK` constraint or a lookup table (Postgres enums are hard to change).
- Normalize first; denormalize only for a measured read problem, and keep the copy in sync in the
  same transaction or with a trigger.
- Supabase: RLS on every table with policies (Custodio Hard Ship-Blocker 1); data model rules for
  tenants, roles and deletion in `data-modeling-and-lifecycle`.

## 2. Indexes, proven

- Index foreign keys, columns in frequent `WHERE`, `JOIN` and `ORDER BY`, and the columns RLS
  policies filter on. Composite indexes in the order the query filters (equality first, then range,
  then sort).
- **Prove it:** run `EXPLAIN (ANALYZE, BUFFERS)` on every query the main journey runs, with
  realistic data volume (seed a few thousand rows); a sequential scan on a large table for a
  selective query is a finding.
- **An index is skipped** when the search starts with a wildcard (`LIKE '%x'`), wraps the column in a
  function (index `lower(email)` instead), leaves out the first column of a composite index, or matches
  a large share of the rows (use a partial index for the small slice, such as `WHERE status = 'pending'`).
- Do not add indexes speculatively; each one slows writes. Remove unused ones
  (`pg_stat_user_indexes`).
- Search text: see `data-modeling-and-lifecycle` section 6.

## 3. Queries

- **No N+1:** never query inside a loop; load related rows with a join, an `IN (...)`, or the ORM's
  include/with; batch with a DataLoader-style helper where a request resolves many items.
- Select the columns needed, not `*`, on wide tables and hot paths.
- Every list query has a `LIMIT` (`api-design-standard` section 4); cursor pagination uses an
  indexed, unique sort key (`created_at, id`).
- Parameterized queries only (the ORM or query builder does this; raw SQL uses placeholders).
- Set `statement_timeout` for the app's role (for example 10 to 30 s) so one bad query cannot hold
  connections forever.

## 4. Transactions and concurrency

- A business action that writes more than one row (an order and its items, a payment and the
  booking) runs in **one transaction**.
- **Money, stock, seats, credits:** prevent two requests from both passing a check:
  - an atomic update with the check in the `WHERE` (`UPDATE stock SET qty = qty - 1 WHERE id = $1
    AND qty > 0 RETURNING qty`), or
  - a unique constraint that makes the second insert fail, or
  - `SELECT ... FOR UPDATE` on the row inside the transaction.
  Never read, check in code, then write in separate statements. `FOR UPDATE` cannot lock a row that
  does not exist yet ("no booking for this slot"), so back it with a unique constraint.
- **Hold, pay, confirm:** save a hold with an expiry and commit, take the payment with no transaction
  open, then confirm in a second transaction. A job releases expired holds; a payment that lands
  after the expiry is confirmed if the slot is still free, else refunded.
- Lock several rows in the same order everywhere (lowest ID first) to avoid deadlocks.
- Keep transactions short: no outside API calls inside a transaction (use the outbox,
  `backend-reliability` section 4).
- Retry a transaction on serialization or deadlock errors (SQLSTATE `40001`, `40P01`), a bounded
  number of times.

## 5. Connections (serverless)

Serverless functions open many short-lived connections; Postgres allows few.

- **Supabase from serverless (Vercel, Netlify, Lambda, edge):** connect through **Supavisor in
  transaction mode (port 6543)**. Transaction mode does not support prepared statements or
  session-level features (`SET`, `LISTEN/NOTIFY`, advisory locks across transactions, temporary
  tables across transactions). Turn prepared statements off in the client: Prisma `?pgbouncer=true`
  on the URL, Drizzle/postgres.js `prepare: false`, node-postgres without a statement `name`.
- **Migrations and long-lived servers:** use the direct connection or session mode (port 5432).
- Create the database client **once per function instance** (module scope), never per request.
- Other hosts: their pooler (Neon's pooled URL, RDS Proxy, PgBouncer) with the same rules.
- Put the function's region next to the database (`backend-latency` section 2).

**Read copies (Busy stage and above):** they run slightly behind. After a user writes, read their data
from the main database for a few seconds; money, stock and permission checks always read the main
one. A read copy is not a backup.

## 6. Safe migrations (the playbook)

Every migration is a file in the repo, reviewed like code, applied by the pipeline, never typed
into a production console.

**At the top of every migration** on a live database:
```sql
SET lock_timeout = '5s';        -- fail fast instead of queueing behind a long transaction
SET statement_timeout = '15min';
```

| Change | Safe way |
|---|---|
| Add a column | nullable, or with a constant default (fast in modern Postgres); no volatile default |
| Add an index | `CREATE INDEX CONCURRENTLY` (not inside a transaction block); afterwards check it is valid (`pg_index.indisvalid`), and drop and recreate if not |
| Add a foreign key or CHECK | `ADD CONSTRAINT ... NOT VALID`, then `VALIDATE CONSTRAINT` in a separate step |
| Make a column NOT NULL | add a `CHECK (col IS NOT NULL) NOT VALID`, validate it, then `SET NOT NULL` (fast once the check exists), then drop the check |
| Rename or change the type of a column | **expand and contract**: add the new column, write to both, backfill in batches, switch reads, stop writing the old one, drop it in a later release |
| Drop a column or table | first ship code that no longer uses it; drop in a later release |
| Backfill data | in batches (1,000 to 10,000 rows) with a pause, resumable, outside the schema migration |

- Old and new application code must both work with the database during the deploy window.
- Know the rollback: a down migration, or the forward fix, written before applying.
- Take or confirm a backup before a migration that changes or deletes data (`cloud-and-privacy`).
- Supabase: `supabase migration new` and `supabase db push` (or the project's tool: Prisma Migrate,
  Drizzle Kit), with migrations tested on a local or branch database first.

## 7. Review checklist (Omhar)

- [ ] Constraints enforce the rules; money and time types correct; RLS on.
- [ ] Hot queries have an index proven with EXPLAIN ANALYZE; no N+1; every list limited.
- [ ] Multi-row actions in one transaction; money and stock checks are atomic.
- [ ] Serverless connects through the pooler with prepared statements off; client created once.
- [ ] Migrations follow the playbook; rollback known; backup confirmed for data changes.

Sources (checked 24 October 2026): [Supabase: disabling prepared statements](https://supabase.com/docs/guides/troubleshooting/disabling-prepared-statements-qL8lEL);
[Supavisor FAQ](https://supabase.com/docs/guides/troubleshooting/supavisor-faq-YyP5tI);
[PostgreSQL: ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html) and
[CREATE INDEX](https://www.postgresql.org/docs/current/sql-createindex.html);
[Bytebase: Postgres migration without downtime](https://www.bytebase.com/blog/postgres-schema-migration-without-downtime/).
