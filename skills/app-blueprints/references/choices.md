# Choices, failures and numbers

For Bryl, Omhar and Gab. The first option in each row is the default. Move right only when its
reason is true for this project.

## 1. Which one to pick

| Choice | Default | Pick something else when |
|---|---|---|
| Database | Relational (Postgres) | Every read is by one key at very high volume: key-value. One job clearly does not fit: a search, analytics or file store, fed as a copy |
| More capacity | Bigger plan | Near the biggest plan, or one failure must not stop the app: more copies |
| Slow reads | Index | Same few answers again and again: cache. Many different reads: read copy. Same files, far away: CDN |
| Too many writes | Batch them, bigger plan | One machine truly cannot hold them: split the data by a key most queries use |
| Login state | Hosted login with short tokens | Logins must end at once: a session store |
| ID | UUID v7 | One database and never shown: a counter. Must be impossible to guess: UUID v4. 64-bit ids from many writers at huge volume: Snowflake |
| API | REST | Many kinds of client with very different screens: GraphQL with cost limits. Between your own services: gRPC |
| Another part must act | Direct call, if the answer is needed now | It can wait and one worker does it: a job. Several parts react: an event |
| Live updates | Polling | One way: server-sent events. Both ways, often: WebSocket |
| Protect a number or slot | One atomic statement plus a constraint | Code must decide between read and write: a short row lock. People edit for minutes: a version check |
| When copies disagree | Refuse, for money, stock and bookings | Answer with what you have, for likes, counts and feeds. Choose per action, not per app |
| Copying the database | Asynchronous | No confirmed write may be lost: one synchronous standby (slower writes) |
| Reports | Query the main database in quiet hours | They slow the app: a read copy. Millions of rows a day: an analytics store, filled nightly |
| Fresh numbers | Nightly or hourly job | The answer is worthless in minutes (fraud, trending): a stream |
| Heavy lists (feeds) | Build when read | Reads far outnumber writes: build when written. A few accounts are huge: build theirs when read |
| Shape of the app | One app with clear modules | Many teams wait on each other's releases: move one part out at a time |
| One action, several systems | Keep it in one database transaction | It cannot be: do it in steps, each with an undo. Riskiest step first, charging and emailing last |
| Release | The host's normal deploy with rollback | Risky change with good metrics: a small share of users first |
| Regions | One region, near the users | Users on several continents and measured slowness: CDN first, then a read copy, then regions |

**What each one costs:** cache, freshness. Read copy, delay. Split data, simple queries. Job, a later
answer. Events, a flow that is hard to follow. Services, network failures between parts. Say the
cost in the plan next to the choice.

## 2. Failures by name

| What you see | Cause | Fix |
|---|---|---|
| Slow for everyone at the busy hour, normal at night | No spare capacity | Less work per request, then a bigger plan. Aim for about 70% busy at the peak |
| The database floods when a popular cached item expires | Everyone refills it at once | One request refills, the rest wait; random expiry times |
| Requests for things that do not exist keep hitting the database | "Not found" is not cached | Cache it briefly, and rate limit |
| A slow provider takes the whole app down | Calls without a time limit | Time limits, a fallback, a separate limit of calls per provider |
| A service cannot recover | Everyone retries at once | Growing random waits, a cap on retries, stop calling for a while |
| One customer slows everyone | No fair share | Limits per customer as well as per user |
| "I saved it and it shows the old value" | Read from a copy that is behind | After a write, read from the main database for a few seconds |
| One seat sold twice | Two requests checked at the same moment | Atomic update or row lock, plus a unique constraint |
| Everything stalls during payments | A lock held while waiting for the provider | Hold with an expiry, pay, then confirm in a second step |
| Random aborted transactions | Two transactions lock rows in opposite order | Always lock in the same order, and retry |
| Charged or emailed twice | A retry after a lost answer | Idempotency key; jobs safe to repeat |
| The order exists but nothing followed | Crash between saving and announcing | Outbox |
| The oldest job keeps getting older | Work arrives faster than it is done | More workers, a cap, tell senders to slow down |
| The same job fails forever | Bad input | Count attempts, then set it aside and alert |
| Errors only during deploys | New database shape, old code still running | Add, copy, switch, then remove |
| Errors for some seconds after each deploy | Traffic before the app is ready | Readiness check, finish open requests before stopping |
| A bad change emptied data in every copy | Copies repeat mistakes | Point-in-time recovery, tested. A copy is not a backup |
| Changing the id in the address shows someone else's data | Login checked, ownership not | Check the owner on every request, and row-level security |
| A user made themselves admin | The API saved every field it was sent | A list of fields that may be changed |
| Someone sees another person's page | A private page cached for everyone | `private` or `no-store` on anything personal |

**In an incident:** restore service first (roll back), then ask what changed, then look at error and
speed charts, one slow request's trace, and its logs. Afterwards, write down the cause without blame
and the change that stops it happening again (`make-it-impossible`).

## 3. Rough numbers for the maths

Use these for a first estimate only. A measured number from the project always wins.

| Thing | About |
|---|---|
| One day | 100,000 seconds (86,400) |
| 1 million requests a day | 12 a second on average, 25 to 40 at the peak |
| Memory cache, indexed query, trip across an ocean | 1 ms, a few ms, 75 to 200 ms |
| 1 KB × 1 million, 1 MB × 1 million | 1 GB, 1 TB |
| Allowed downtime at 99%, 99.9%, 99.99% | 3.7 days, 8.8 hours, 53 minutes a year |
| Three parts in a row, each 99.9% | 99.7% together |
| Three instant retries | 4 times the load; across 3 layers, up to 64 times |
| A table with 6 indexes | 7 writes for every new row |

Source: [Designed to Scale](https://designed-to-scale.vercel.app) by @DilumSanjaya, read 24 December 2026,
in our own words.
