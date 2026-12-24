---
name: data-modeling-and-lifecycle
description: This skill should be used by Omhar (with Bryl at plan time) whenever a project has accounts, roles, teams or clients' separate data, keeps history, deletes or archives records, needs search, or shows live updates - roles and permissions modeled in the data and checked on the server (RBAC, with ownership and attribute rules where needed), multi-tenant isolation (a tenant ID on every row plus Supabase RLS), audit history of who changed what, soft delete and retention, safe data backfills, search (Postgres full-text search first, a search service when needed), and realtime updates (Supabase Realtime, server-sent events or WebSockets) that respect permissions. Triggers on 'roles', 'permissions', 'RBAC', 'admin vs user', 'multi-tenant', 'tenant', 'organization', 'workspace', 'teams', 'audit log', 'activity history', 'soft delete', 'archive', 'data retention', 'backfill', 'data migration', 'search', 'full-text search', 'realtime', 'live updates', 'websocket', 'notifications'.
---

# Data Modeling and Lifecycle

Who may see and change each record, how clients' data stays apart, what history is kept, what
happens when something is deleted, and how users find and follow their data.

**Who:** Bryl settles the model in the plan (the grill asks about roles and clients); Omhar builds;
Custodio checks access (`appsec-baseline` section 5). Severity: one tenant or user able to see
another's data is **P0**; a permission checked only in the UI is P0; missing audit history where the
plan asked for it is P2.

## 1. Roles and permissions

- Start with **roles** (RBAC): a small, named set (`owner`, `admin`, `staff`, `customer`), and a
  table of which role may do which action (`bookings:create`, `bookings:cancel_any`). Keep the
  table in code as one source of truth, used by the API and to show or hide UI.
- Add **ownership and attribute rules** only where roles are not enough ("staff may edit bookings
  at their own branch", "customers may cancel their own booking up to 24 h before").
- Check on the **server**, in the service layer, for every action (function level) and every
  record (object level). The UI hides what a user cannot do; it never decides.
- Role changes take effect at once (check the current role per request, or re-issue the session).
- Admin and support access to a client's data is logged (section 3) and, where the client wants it,
  time-limited.

## 2. Multi-tenant apps (organizations, workspaces, clinics, stores)

- Every tenant-owned table has a `tenant_id` (or `org_id`) column, `NOT NULL`, indexed, with a
  foreign key.
- **Two locks:** every query filters by the caller's tenant in the repository layer, **and**
  Supabase RLS policies (or Postgres RLS) enforce it in the database, so a forgotten filter still
  cannot leak data.
- The tenant comes from the authenticated session (a membership lookup or a signed claim), never
  from a request parameter the user can change.
- Unique constraints include the tenant (`UNIQUE (tenant_id, slug)`).
- Cache keys, file paths, search indexes and realtime channels include the tenant
  (`backend-latency`, sections 6 and 7 below).
- Users in several tenants: membership table with a role per tenant.

## 3. Audit history

For actions on money, permissions, personal data and anything the client may need to prove later:

- An append-only `audit_log` table: `id, tenant_id, actor_id, action, entity_type, entity_id,
  before, after, ip, user_agent, created_at`. Written in the same transaction as the change (or by a
  database trigger for full coverage).
- The app cannot update or delete audit rows (no update/delete grants, an RLS policy that allows
  only insert and read for admins).
- RLS does not stop Supabase's `service_role`: also `REVOKE UPDATE, DELETE, TRUNCATE` on the table from
  it, and add a trigger that rejects updates and deletes.
- Keep for the period the plan sets; personal data in `before`/`after` follows the retention rules
  in section 4.
- Show it where useful ("Edited by Ana on 3 Nov, 10:42").

**Money and stock records:** never edit a recorded payment or stock movement. Add a correcting row
(-1,000, then +100), approved by the right role. Keep the history and the current balance in two
tables, updated in the same transaction.

## 4. Deleting, archiving and keeping

- Decide per table in the plan:
  - **Hard delete** for data with no business or legal need to keep (drafts, sessions).
  - **Soft delete** (`deleted_at timestamptz`) where users expect undo or records are referenced by
    history (orders, invoices). All normal queries exclude deleted rows (a view, the ORM's filter,
    or RLS); unique constraints become partial (`WHERE deleted_at IS NULL`).
  - **Archive** old, rarely read data to a separate table or storage.
- **Retention:** each kind of personal data has a keep-for period (`cloud-and-privacy` section 4);
  a scheduled job deletes or anonymizes what is past it, including soft-deleted rows and files.
- **Account deletion:** a user's request removes or anonymizes their personal data everywhere
  (tables, files, search index, analytics, the providers you sent it to) within the period the law
  sets, while keeping records the law requires (invoices) in anonymized form.

## 5. Changing existing data safely

- Data backfills and corrections are scripts in the repo, reviewed, run in batches, resumable,
  logged, and tested on a copy first (`database-and-migrations` section 6).
- Take or confirm a backup before; record what changed (counts) in the run log.
- Never fix production data by hand in a console without a written script and a second reviewer.

## 6. Search

- **Postgres first:** full-text search (`tsvector` with a GIN index, `websearch_to_tsquery`) for
  words; `pg_trgm` with a GIN index for typo-tolerant name and prefix search. Enough for most client
  apps up to hundreds of thousands of rows.
- A search service (Meilisearch, Typesense, Algolia, Elasticsearch/OpenSearch) only when the plan
  needs ranking tuning, facets at scale, or very large data; keep it in sync from the outbox
  (`backend-reliability` section 4), and filter results by tenant and permissions in the query.
- Vector search for AI features: `pgvector` in Postgres, with permission filtering before results
  reach the model (`ai-app-security` LLM08).
- Debounce search requests on the client (`frontend-data-safety` section 4).

## 7. Realtime updates

- **Pick the simplest that works:** polling for rare updates (`frontend-data-safety` section 5);
  server-sent events for one-way updates (job progress, notifications); Supabase Realtime or
  WebSockets for two-way or many-to-many (chat, collaborative editing, live dashboards).
- **Permissions apply to every message:** a subscription to a channel checks the user's access to
  that tenant and record (Supabase Realtime with RLS on the tables or authorized private channels);
  never broadcast private data on a channel anyone can join.
- Messages are notifications to refetch, or carry only the data the subscriber may see.
- **Chat:** save the message first, then deliver it. The server gives each message the next number in
  its conversation, and the client gives it an ID so a resend is stored once.
- Clients reconnect after a random, growing wait, then ask for everything after the last number they have.
- Notifications: stored in a table (so they are not lost while offline), marked read per user, and
  delivered live when connected; push to phones through the provider (Expo push, FCM, APNs) from a
  job.

## 8. Review checklist (Omhar)

- [ ] Roles and permissions in one place; checked on the server per action and per record.
- [ ] Tenant ID on every tenant table; filtered in code and enforced by RLS; tenant from the session.
- [ ] Audit log append-only, written with the change.
- [ ] Delete, soft-delete or archive decided per table; retention job; account deletion covers
      everything.
- [ ] Backfills scripted, batched, tested, backed up.
- [ ] Search on Postgres unless the plan says otherwise; results permission-filtered.
- [ ] Realtime channels authorized; reconnect and refetch.

Sources (checked 24 October 2026): [Supabase: Row Level Security](https://supabase.com/docs/guides/database/postgres/row-level-security);
[Supabase Realtime authorization](https://supabase.com/docs/guides/realtime/authorization);
[PostgreSQL: full-text search](https://www.postgresql.org/docs/current/textsearch.html) and
[pg_trgm](https://www.postgresql.org/docs/current/pgtrgm.html);
[OWASP: Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html).
