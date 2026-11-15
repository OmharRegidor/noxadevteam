# PRD: Noxa team dashboard with weekly tech updates

Two parts, one product:
- **Part A, the dashboard (new private repo `noxa-team-dashboard`):** shows the team and gathers new tech each week.
- **Part B, the update command (this plugin):** turns the finds the user approved into drafted skill edits on a branch.

Binding inputs: `brief.md` (decisions 1-22, never re-decided here), `design-brief.md` (Instrument panel, Braun), `../codebase-map.md` (approved at Gate #1).

## Problem & why now
The team's 105 skills name exact library versions and standards that change every month. Today the only refresh is a manual monthly checklist (`tech-trial` section 4) that depends on the user remembering to run it, so skills go stale silently. The user wants new tech to come to him each week, explained in plain words, with a fast approve or skip and a drafted edit he can review.

## Target users
- **Omhar, owner and only user.** Power user, developer, on a computer about once a week. Job: keep the agents' skills current with real, relevant tech and decide quickly what to adopt. Needs plain words in every story (layman's terms) and WCAG AA.
- No other user can sign in (one GitHub account on the allowlist).

## Find lifecycle
`new` (unreviewed) -> `approved` or `skipped` (user, on the dashboard) -> `drafted` (set only by the command, only from `approved`).
- Only `new` counts toward the pop-up and carries the orange dot.
- `skipped` and `drafted` are final in this version.
- The same release (same tech area + same source link, or same package + version) is stored once, never twice.

## User stories

**S1. Sign in and see the team** (done-means 1)
As Omhar, I want to sign in with GitHub and see my 9 agents, their skills and the current plugin version, so I know what the team looks like today.
- AC: signing in with the allowlisted GitHub account opens the dashboard; it lists 9 agents (name + role) with their linked skills, the shared skills shown once as "used by everyone", the rest grouped (Zelix, pipeline, unplaced), and the plugin version.
- AC: any other GitHub account is refused with a plain message ("This dashboard is private.") and sees no data; signed-out visits go to sign-in.
- AC (edge): if the weekly team read fails (token expired, repo unreachable), the last good team list stays on screen with "Team list last updated <date>. The latest read failed." Never an empty page.

**S2. Weekly run adds explained finds** (done-means 2)
As Omhar, I want a weekly job to read free sources for about 20 tech areas and add each new release as a find with a plain-words story, so new tech comes to me.
- AC: one run reads official release notes, GitHub releases, npm and Hacker News for the tracked areas; each new item becomes a find with: name, version or date, short plain-words story (what it is, what changed, why it may matter), source link, fit rating, tech area, affected skills and agents.
- AC: affected skills and agents come from the area's fixed mapping, not from the AI; the AI only writes the story and the fit rating.
- AC: a run can be started by hand (for testing and done-means 2) as well as by the weekly timer.
- AC (error, feed down): one failing source does not stop the run; the others still add finds, and the dashboard shows "Last run <date>: 3 of 4 sources read. Hacker News did not answer."
- AC (error, Groq fails): the find is still saved with source link and mapping, story "Summary not ready yet", fit "Not rated"; the next run retries the story. Approve and skip still work.
- AC (duplicate): a release already stored (any status) is not added again, across runs and across sources.
- AC (empty, no finds this week): the feed shows "No new releases this week. Last checked <date>." and the pop-up count does not change.
- AC (safety): feed text and AI output are shown as plain text only, never run as instructions or rendered as HTML.

**S3. Pop-up at 10 unreviewed** (done-means 3)
As Omhar, I want a pop-up when 10 finds are waiting, so I review in one sitting instead of checking every day.
- AC: when the count of `new` finds reaches 10 or more, the dashboard shows the pop-up ("10 new finds to review") on load; opening it walks through them one by one, oldest first.
- AC: closing the pop-up without reviewing is allowed; a count of unreviewed finds stays visible in the header.
- AC (edge): at 9 or fewer, no pop-up; the count still shows. Reviewing finds until the count drops below 10 does not re-trigger it.

**S4. Approve or skip** (done-means 4)
As Omhar, I want to approve or skip each find, so only the ones I choose become edits.
- AC: approve sets the find to `approved`, skip to `skipped`; the change saves at once, the orange dot goes away and the count drops by one.
- AC: the feed can be filtered by status (new, approved, skipped, drafted).
- AC (error): if the save fails, the find stays as it was and the user sees "Not saved. Try again." No silent loss.
- AC (edge): a double click saves once.

**S5. Draft approved finds on a branch** (done-means 5)
As Omhar, I want a plugin command that pulls my approved finds and drafts the skill edits on a branch, so I review real edits instead of starting from a blank page.
- AC: the command reads the dashboard address and token from shell variables `NOXA_DASHBOARD_URL` and `NOXA_DASHBOARD_TOKEN`, never from a file; missing variables give the exact lines to add to `~/.zshrc`.
- AC: it pulls only `approved` finds through the token-protected endpoint; a wrong token is refused by the dashboard and the command says so plainly.
- AC: it follows `tech-trial` section 4: for each find, it checks the source, drafts each skill edit as old line / new line / source, writes them on a new branch, and shows the list.
- AC: after the branch is made, it marks those finds `drafted`; finds it could not draft stay `approved` with the reason in the report.
- AC (empty): no approved finds gives "Nothing approved yet. Open the dashboard to review." and no branch.
- AC (edge): it refuses to start on a dirty working tree (tracked changes) and says why; it stages only the skill files it edited; it never edits vendored skill folders or persona files, never pushes and never merges.
- AC (edge): an approved find whose skills need no change is reported as "No edit needed" and still marked `drafted`.

**S6. Look and feel** (design-brief)
As Omhar, I want a quiet instrument-panel look in dark and light, so the weekly check is fast to scan.
- AC: each find reads like a spec table; one orange dot means "unreviewed" and nothing else; motion only on buttons and pop-up open and close (about 0.1 s); WCAG AA in both modes; nothing from the `avoid-ai-tells` list.

## Scope & non-goals
- In scope: Part A (sign-in, team view, weekly + manual run, feed, pop-up, approve/skip, token-protected endpoint for approved finds and marking drafted, deploy to Vercel, local Strix test) and Part B (team list source kept current in this repo, the new command, `tech-trial` section 4 pointing to it, release `1.38.0`).
- Non-goals: Supabase; Vercel's timer; Groq web search; any automatic change to the team (merging is always the user's); other people signing in; AI cost on the server for drafting; email or push alerts; undoing skip or drafted; editing persona or vendored skill files; mobile app.

## Diagrams

### Flow
```mermaid
flowchart TD
    Cron[Weekly Convex timer or manual run] -->|reads| Feeds[Release notes, GitHub releases, npm, HN]
    Feeds -->|new item| Dup{Already stored?}
    Dup -->|yes| Drop[Ignore]
    Dup -->|no| Story[Groq writes story + fit rating]
    Story -->|saved as new| Count{10 or more new?}
    Count -->|no| Feed[Feed shows count]
    Count -->|yes| Popup[Pop-up: review one by one]
    Popup -->|approve| Approved[approved]
    Popup -->|skip| Skipped[skipped]
    Approved -->|command pulls| Branch[Draft skill edits on a branch]
    Branch -->|marks| Drafted[drafted]
    Branch -->|user reviews and merges| Release[New team version]
```

### Sequence
```mermaid
sequenceDiagram
    participant Cron as Convex cron
    participant Src as Free feeds
    participant Groq
    participant DB as Convex data
    participant UI as Dashboard (Next.js)
    participant Cmd as Plugin command
    Cron->>Src: fetch new releases per tech area
    Src-->>Cron: items (one source may fail)
    Cron->>DB: skip items already stored
    Cron->>Groq: story + fit for each new item
    Groq-->>Cron: text, or error (saved as "not rated")
    Cron->>DB: insert finds as new, log run
    UI->>DB: sign in (GitHub, allowlist), read team + finds
    UI->>DB: approve / skip
    Cmd->>DB: GET approved finds (Bearer NOXA_DASHBOARD_TOKEN)
    DB-->>Cmd: approved finds
    Cmd->>Cmd: draft edits on new branch (tech-trial s4)
    Cmd->>DB: POST mark drafted (find ids)
```

### ERD
```mermaid
erDiagram
    TECH_AREA ||--o{ FIND : groups
    TECH_AREA }o--o{ SKILL : affects
    AGENT }o--o{ SKILL : uses
    RUN ||--o{ FIND : adds
    RUN ||--o{ SOURCE_RESULT : logs
    TECH_AREA {
        string slug
        string name
        string[] sources
        string[] skillNames
    }
    FIND {
        string title
        string version
        string sourceUrl
        string dedupeKey
        string story
        string fit
        string status
        number publishedAt
        number reviewedAt
        number draftedAt
    }
    RUN {
        number startedAt
        number finishedAt
        string trigger
        number findsAdded
    }
    SOURCE_RESULT {
        string source
        string outcome
        string error
    }
    AGENT {
        string name
        string role
    }
    SKILL {
        string name
        string description
        string group
    }
    TEAM_SNAPSHOT {
        string pluginVersion
        number readAt
        string outcome
    }
```

## Prior art
- Project (`noxa-memory`): `tech-trial` section 4 (monthly reviewed refresh: check release notes, draft old line / new line / source, user approves, bump version and CHANGELOG); privacy guard blocks `.env` reads (hence shell variables); write commands must be allowed in the validator; vendored skills stay byte-identical; team list is machine-readable from persona line 1 + `Skill()` mentions (88 of 105 skills linked).
- Personal vault (Diwa `recall`): none passed in.

## Success metrics
- Each week a run completes with at least 3 of 4 sources read, and zero duplicate finds.
- 100 % of finds with a story have source link and fit; "not rated" finds get a story by the next run.
- Pop-up to all 10 reviewed in under 5 minutes.
- Approved to drafted branch in one command run; the user merges at least one drafted branch a month, so skills never go a month without a reviewed refresh.
