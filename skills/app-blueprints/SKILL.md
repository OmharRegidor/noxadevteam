---
name: app-blueprints
description: "This skill should be used by Bryl whenever a new app, website or system is planned, and whenever the user asks what setup, stack or architecture is best for their app, how to scale it, or whether it is over-engineered. Picks the kind of app (public site, booking or internal tool, SaaS, shop, marketplace, mobile app, photo or video, chat or live, AI feature), takes its size from growth-plan, and recommends one setup - what to run now, what not to build yet and why, the rules that kind of app may never break, and the first thing that will need to change as it grows. Omhar and Gab build to it. Triggers on 'best setup', 'what stack', 'what architecture', 'how should I build', 'system design', 'design a system', 'how do I scale', 'scale up', 'do I need Redis', 'do I need microservices', 'cache or replica', 'SQL or NoSQL', 'queue or event', 'is this over-engineered', 'keep it simple'."
---

# App Blueprints

One clear recommendation per app: the smallest setup that meets the need, what is left out on
purpose, and what changes first when it grows.

**How it fits:** `growth-plan` sets the size. This skill says what that size means for this kind of
app. `scaling-foundations` explains the pieces. `system-design-patterns` is only for Busy and Large.

**Who:** Bryl recommends and writes it in the plan. Omhar and Gab build it. On reviews, compare the
project with its blueprint.

**Severity:** a broken "never break" rule is **P1**, or **P0** when it exposes data or moves money
twice. A piece from a later stage with no measured reason is **P2** "over-built for the stage".

## 1. The method

1. **Must do.** The two or three things it must do. Everything else is "later" or "out".
2. **How much.** Requests a second at the peak = users active in a day × actions each ÷ 100,000 × 3.
   Also work out storage a year (items a day × size × 365) and data sent out (views × size). Files
   often hit a limit before the servers do.
3. **What may be late, and what may never be wrong.** A like count may be late. Money, stock,
   bookings and messages may not be wrong. This decides most of the design.
4. **Draw the simplest version.** One app, one relational database, the host's CDN.
5. **What breaks first?** Name one thing. Fix only that, with the cheapest fix that works. Repeat
   until the numbers from step 2 fit, then stop.
6. **Remove each part in turn.** For every box in the drawing: what does the user see when it is
   down? Which data is the original, and which is a copy that can be rebuilt?

A part goes in the plan only when it has a number or a rule behind it. "We may need it one day" is
not a reason. If the maths says the app is small, tell the user so: that is good news.

## 2. The cheapest fix first

Stop at the first step that solves the measured problem:

1. Fix the slow query: an index, fewer queries.
2. A bigger plan for the database or server.
3. Files to object storage, public pages and images from the CDN.
4. Slow work out of the request and into a job.
5. More copies of the app server (often the host already does this).
6. A cache for the few answers read again and again.
7. A read copy of the database, for reads only.
8. A separate store for one job it is better at: search, or analytics.
9. Splitting the data across databases, or splitting the app into services.

Steps 1 to 4 carry most client projects. Steps 6 to 8 belong to Busy, step 9 to Large.

## 3. Find the kind of app

An app can be two kinds (a marketplace with chat). Use the main one for the setup, and add only the
"never break" rules of the other. The size limits are guides: when the real peak is known, use the
requests a second in `growth-plan` section 1. Each stage adds to the one before.

### Public website (company, landing page, portfolio, blog)
- **Run:** pages built ahead and served from the CDN. A database only if someone edits content; a
  form goes to email or one table. This holds at almost any traffic.
- **Never break:** the form has spam protection, and no lead is lost when email is down (save, then send).
- **Not needed:** an app server, a cache server, user accounts.

### Booking, clinic or internal tool
- **Starter** (most stay here for good): one app, one managed Postgres, a hosted login, a scheduled
  job for reminders.
- **Growing:** a job service with retries for reminders and calendar sync; reports in quiet hours.
- **Never break:** one slot, one booking, held by a database constraint, not by code alone. Staff
  see only their branch or role. Reminders are never sent twice.
- **Breaks first:** two people booking at once, then slow reports. Rarely traffic.

### SaaS (businesses sign in and share the app)
- **Starter** (up to 1,000 users): one app, one managed Postgres, a hosted login, file storage.
- **Growing** (up to 10,000): slow emails, imports and exports in jobs; two app copies and a standby
  database if downtime costs money (check what the host includes).
- **Busy** (up to 100,000): a cache for hot reads, limits per customer, reports on a read copy,
  gradual releases.
- **Large:** search index, a store for analytics, event stream; split by customer, a few services by team.
- **Never break:** every row belongs to a customer, and the database enforces it. A plan limit or a
  removed user takes effect at once.
- **Breaks first:** the database, usually from one big customer's report or import.

### Online shop
- **Starter** (up to 100 orders a day): **a hosted shop platform (such as Shopify) if it fits. Say so
  before offering a custom build.** If custom: one app, one Postgres, hosted checkout.
- **Growing** (up to 1,000): emails, invoices and stock sync in jobs, more capacity before each campaign.
- **Busy** (up to 10,000): product pages cached at the CDN, a search index, a cache; checkout reads
  the main database, never a copy.
- **Large:** browsing and buying become separate parts; stock held for a few minutes with an expiry;
  a waiting line on sale days.
- **Never break:** card numbers never touch the app. Stock goes down in one atomic step. One order,
  one charge, even on a retry. Cart and account pages are never cached for everyone.
- **Breaks first:** sale day, which can be 10 times a normal day or more. Plan for it by date. Under
  pressure, switch off recommendations first and checkout last.

### Marketplace (many sellers)
- **Starter** (up to 1,000 listings): one app, one Postgres with its own search, a payments
  provider that pays out sellers.
- **Growing** (up to 10,000): photos go straight to storage, jobs resize them; a second login step
  for sellers; a search service only when Postgres search is measured as too slow or too weak.
- **Busy** (up to 100,000): a cache, read copies, limits against copying of listings.
- **Large:** search and orders split, with a separate add-only money ledger.
- **Never break:** never hold sellers' money yourself. Only the owner edits a listing. Location data
  is removed from photos. The ledger is added to, never edited.
- **Breaks first:** search, then photos.

### Mobile app
- **Starter** (up to 1,000 users): a backend service such as Supabase, or one API; Apple and Google push.
- **Growing** (up to 10,000): photos straight to storage, resumable; the app asks only for what changed.
- **Busy** (up to 100,000): push messages sent in batches from a job, because a push to everyone
  brings everyone back at once; limits per device.
- **Large:** features switched from the server, an API layer for the app, users placed by region.
- **Never break:** old versions stay on phones, so add fields and never rename or remove them. Set a
  minimum supported version from day one. Every write can be sent twice safely.
- **Breaks first:** your own push campaign, and old versions after an API change.

### Photo or video
- **Starter** (up to 100 uploads a day): files in object storage from the first day, details in the
  database, a CDN in front.
- **Growing** (up to 1,000): direct resumable uploads, a job that makes sizes, a status on each file.
  For video, use a video service before building your own.
- **Busy** (up to 10,000): workers added as the line grows, video quality that adapts to the
  connection, an alert on the age of the oldest job.
- **Large:** old originals moved to cheaper storage, views counted from an event stream, feeds built ahead.
- **Never break:** no files in the database. Private files open only with a link that expires. Every
  upload is checked for type and size. A delete removes every size and copy.
- **Breaks first:** the bill for data sent out, then the processing line.

### Chat or live updates
- **First ask how live.** Changes every few minutes: poll. News one way (progress, alerts): server-sent
  events. Both sides talk: WebSocket or a managed service (Supabase Realtime, Ably, Pusher).
- **Starter** (up to 100 online) **and Growing** (up to 1,000): the managed service and one Postgres;
  push for people who are offline, sent from a job.
- **Busy** (up to 10,000): connections held by simple servers that only pass messages, the logic
  elsewhere, a shared list of who is connected where.
- **Large:** messages split by conversation, regions.
- **Never break:** save the message first, then deliver it. The server numbers messages in each
  conversation. The phone gives each message an id, so a resend shows once. On reconnect the app
  asks for everything after the last number it has.
- **Breaks first:** everyone reconnecting at once after a deploy or outage. Reconnect after a random, growing wait.

### AI feature or agent
- **Starter:** the model called from the server only, answers streamed, usage saved per user, a hard
  spending limit.
- **Growing:** long tasks in jobs with a status; repeated answers cached where safe; a second model
  or a clear message for outages.
- **Never break:** the key stays on the server. A limit per user, as well as in total. The model never
  gets more access than the user has (`ai-app-security`).
- **Breaks first:** cost, then the provider's rate limits. Rarely your servers.

## 4. Choosing between two options

Read `references/choices.md` when the plan must pick a database, an id, a cache or read copy, a job or
an event, a live-update method, or one app against services. It also lists failures by name, with
the sign and the fix, for reviews and incidents.

## 5. Tell the user

One recommendation, not a menu. In plain words, about 120 words:

> **Best setup for you:** <the setup in one sentence>.
> **Why:** <the size and busiest moment, one line>.
> **Not building yet:** <2 or 3 items>, because <plain reason>.
> **The rule we protect:** <the never-break rule that matters most>.
> **First thing to change when you grow:** <one step>, when <a sign we can measure>.
> **What you give up:** <the honest downside of this choice>.
> **Cost:** about <range> a month (checked on <date>).

If the user asks for something bigger than they need, say so once with the reason and the cost,
then follow their choice and record it in `decisions.md`.

In `plan.md`, under `## Growth stage (growth-plan)`:

```
- Blueprint: <kind of app> at <stage> · never break: <rules> · breaks first: <what> · next step: <what, when>
```

On a review:

```
Blueprint: <kind> at <stage> · matches | over-built: <items> | missing: <items> · never-break rules ✓ | broken: <rule, where>
```

Based on the lessons, cheatsheets and blueprints of [Designed to Scale](https://designed-to-scale.vercel.app)
by @DilumSanjaya, read 24 December 2026 and rewritten in our own words with sizes fitted to `growth-plan`.
The public website, booking and AI blueprints are the team's own.
