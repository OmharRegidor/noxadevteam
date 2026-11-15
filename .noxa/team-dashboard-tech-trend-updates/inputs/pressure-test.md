# Pre-Plan Pressure-Test — team-dashboard-tech-trend-updates
**Verdict:** CAUTION

| Lens | Panelist | Vote | Biggest risk | Must-address constraint |
|------|----------|------|--------------|--------------------------|
| Feasibility | Omhar | CAUTION | One weekly cron action does all areas x feeds x Groq calls; Groq free tier ~30 calls/min, Convex action 10 min limit; a mid-run failure loses later finds; re-runs can duplicate (no unique constraint in Convex) | Cron only fans out one scheduled action per area; each find saved through a mutation that checks an `areaId + releaseId` index first; Groq calls spaced with up to 2 retries; per-area success/error written to `runs`; GitHub calls use the token (anonymous limit 60/hour) |
| Security | Custodio | CAUTION | Prompt injection: untrusted feed text and Groq output reach a Claude Code session that can edit files and run shell, with the dashboard token in the shell | Command treats find text as data only: allowed-tools Read + Edit limited to `skills/**`; Bash only fixed `git switch -c`, `git add skills/...`, `git diff`; no push, no WebFetch; find text wrapped in delimiters and labeled untrusted; verify the diff touches only `skills/*.md` before marking drafted. Every Convex query and mutation checks the allowlist on the server |
| Scope | Manny | CAUTION | Noise: every patch release becomes a find (30+ a week); fit is rated without reading the skill | One find per package per run (newest version, smaller ones listed inside); drop patch releases unless they fix a security problem; send Groq the affected skill's current version line and save only when it differs. Add the undo-skip story (decision 25) |
| UX | Gemini | CAUTION | Loop breaks after approve: drafting happens later in the terminal and is forgotten | "Approved, waiting to draft: N" panel with the exact `/noxadevteam:tech-updates` command, a copy button and the last draft run date; drafted finds show status and branch name. Drop patch releases so the pop-up is not a weekly chore |

## Constraints carried into the plan
- [ ] Fan-out: one scheduled action per tech area; idempotent save via `areaId + releaseId` index; Groq spacing + 2 retries; per-area status in `runs`; GitHub token on every GitHub call
- [ ] Noise control: one find per package per run, patch releases dropped unless security; Groq gets the skill's current line and the find is saved only when it differs
- [ ] Command lockdown: Read + Edit on `skills/**` only; Bash limited to fixed git commands; no push, no WebFetch; untrusted find text delimited; diff check before marking drafted
- [ ] Server-side allowlist check in every Convex query, mutation and HTTP action (HTTP action uses the bearer token instead)
- [ ] "Approved, waiting to draft: N" panel with copy-able command, last draft date, drafted status with branch name
- [ ] Undo skip: Skipped list, undo moves to `new`, count updates, dedupe still holds (prd.md non-goal is superseded by brief decision 25)
