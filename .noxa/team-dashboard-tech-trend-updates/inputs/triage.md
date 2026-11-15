# Triage — team-dashboard-tech-trend-updates
Tier: T3 (full)
Score: 7  (files: 3, domains: 2, complexity: 2)
Risk flags: [auth/login (GitHub sign-in via Convex Auth), infra/deploy (Vercel + Convex deploy, new repo)]  → override applied (min T2); score already T3
Run: ux=yes · pressure-test=yes · plan+checkpoint=yes
Builders: jazelei (dashboard UI), omhar (Convex schema, cron, feeds, Groq, auth), gab (new repo, Vercel + Convex deploy), plugin command in this repo (omhar)
Review lanes: gemini (visual vs mockup), franco (runtime + goals on video + regression of plugin flows), custodio (auth allowlist, secrets, Strix local), manny, gab
Rationale: a new app in a new repo (Next.js + Convex) plus a new plugin command; frontend, backend, data and deploy; sign-in and deploy raise risk.
