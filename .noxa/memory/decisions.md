# Decisions

Append-only ADR log. One entry per run.

## ADR-001 — Team dashboard and weekly tech updates   (2026-11-15, team-dashboard-tech-trend-updates)
- **Context:** The user wanted the team's skills kept current with new tech, with a short story per find and a pop-up at 10 finds, without silent changes to the plugin.
- **Decision:** A separate private app (Next.js on Vercel, Convex data and weekly cron, GitHub sign-in for one account, free feeds plus Groq stories) reads a generated `team.json` from this repo. Approved finds come back through `/noxadevteam:tech-updates`, which drafts skill edits on a branch for review. The command treats find text as untrusted: exact pre-approved commands, edits limited to `skills/**`, `check-diff --no-renames` before commit, no push.
- **Consequences:** `team.json` must stay fresh (validator check). The plugin keeps no server. The dashboard repo has its own CI, rate limits on its private routes, and a deploy wrapper that refuses the test sign-in on prod.
