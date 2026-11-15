# Brief: Noxa team dashboard with weekly tech updates

## Summary
Here's what I understood
- Building: a private web dashboard for your team, plus a weekly job that finds new tech and explains it.
- For: you, so you can keep your agents' skills current and decide what to adopt.
- Main steps: (1) Every week, a Convex timer reads free sources (official release notes, GitHub releases, npm, Hacker News) for about 20 tech areas. (2) Groq writes a short plain-words story for each find, rates how well it fits, and links the skills and agents it affects. (3) At 10 waiting finds, the dashboard shows a pop-up to review them. (4) You approve or skip each one. (5) A new command in Claude Code drafts the approved skill changes on a branch for you to review.
- Done means: you sign in and see 9 agents and their skills; a run adds finds with story, source link and fit rating; the pop-up appears at 10; approve and skip work; the command drafts a branch from approved finds.
- Design: technical · quiet / small motion / balanced · Instrument panel look (Braun) · never AI-look patterns.
- Not in this version: Supabase, Vercel's timer, Groq web search, automatic changes to your team, other people signing in.
- Decided: new private repo noxa-team-dashboard; Vercel hosting, Convex data and timer, GitHub sign-in; Strix on your local copy only.
- Assumed: quiet look with small motion; fit rated High / Medium / Low; pop-up returns each visit while 10+ wait; skips can be undone; Bryl proposes the tech areas on the plan page.

## Decisions
| # | Question | Answer | Source |
|---|---|---|---|
| 1 | Where does the search job run? | Convex cron (user first asked for Vercel cron; switched to Convex's built-in timer once Convex was chosen). Vercel only hosts the dashboard | user |
| 2 | How often? | Once a week | user |
| 3 | What happens on approve? | The team drafts the exact skill edits on a branch; the user reviews; merging makes the new team version | user |
| 4 | Dashboard content | Team (9 agents) + their skills + current plugin version + the new-tech feed with the pop-up | user |
| 5 | AI | Groq (user has a key) writes each story and rates fit | user |
| 6 | How finds are found | Free feeds: official release notes, GitHub releases, npm, Hacker News. Groq does not search | user |
| 7 | Storage | Convex (replaces the earlier Supabase answer) | user |
| 8 | Drafting the update | A new command in this plugin, run in Claude Code: pulls approved finds and drafts skill edits on a branch. No AI cost on the server for drafting | user |
| 9 | Access | Only the user, sign-in with GitHub via Convex Auth, allowlist of one GitHub account | user |
| 10 | Code home | New separate private repo: local `~/Desktop/noxa-team-dashboard`, GitHub `OmharRegidor/noxa-team-dashboard`, created and pushed by the team | user |
| 11 | What is tracked | About 20 tech areas, each mapped to the skills and agents it affects (not one search per skill) | user |
| 12 | Pop-up rule | Appears when 10 finds are unreviewed (not yet approved or skipped); opening it reviews them one by one | user |
| 13 | Look | Show 3 directions; feeling "technical"; density balanced | user |
| 14 | Setup steps that need the user (Convex login, GitHub OAuth app, Groq key) | Done before the build, with exact steps given after plan approval | user |
| 15 | Deploy | Yes, to a Vercel project at the end of the build; only the user can sign in | user |
| 16 | Attack test (Strix) | Yes, local dev server only | user |
| 19 | Boldness and motion | Quiet look, feedback motion only | assumed |
| 18 | Design direction | 3. Instrument panel, like Braun (see design-brief.md ## Direction) | user |
| 17 | Done means | 5 checks: sign in and see 9 agents + skills; a run adds finds with story, source link, fit rating; pop-up at 10 unreviewed; approve and skip work; the command drafts approved finds on a branch | user |
| 20 | How the dashboard gets the team list (plugin repo is private) | Convex reads team.json weekly with a fine-grained GitHub token that can only read OmharRegidor/noxadevteam | user |
| 21 | Where the command keeps the dashboard address and token | Shell variables NOXA_DASHBOARD_URL and NOXA_DASHBOARD_TOKEN in ~/.zshrc | user |
| 22 | Codebase map | Approved at Gate #1 | user |
| 23 | Fit rating | High / Medium / Low with a one-line reason | assumed |
| 24 | Pop-up after closing without review | Shows on every visit while 10 or more finds are unreviewed; count always in the header | assumed |
| 25 | Undo a skip | Yes, from a small Skipped list that moves a find back to unreviewed | assumed |
| 26 | Which tech areas | Bryl proposes about 20 areas mapped to skills on the plan page; the user approves or edits it there | assumed |
| 27 | Test-only sign-in | Yes, on the local dev copy only; a deploy check fails if it is found live | user |
| 28 | Push 1.38.0 to main at the end | Yes, only after every check passes | user |
| 29 | The 20 tech areas table | Approved as written | user |
| 30 | Phone layout | The "Approved, waiting to draft" panel sits below the feed on phones; unchanged on computers | user |
| 31 | Agent colours | Each agent has its own colour per mockup/index.html, always with initials and name | user |

## Facts found
- This repo is a Claude Code plugin of Markdown files with no app, server or package.json: `.noxa/memory/codebase-map.md`
- 9 team personas plus Diwa and Zelix live in `commands/agents/*.md`; 105 skills in `skills/*/SKILL.md`
- `skills/tech-trial/SKILL.md` section 4 already defines a monthly, reviewed skill refresh (draft old line, new line, source; user approves; bump version and CHANGELOG)
- Plugin version is in `.claude-plugin/plugin.json` (1.37.0)
- The local gh CLI is logged in to a different account than OmharRegidor; repo creation needs the user to switch account or create it
- The plugin repo is private (raw GitHub URL returns 404)
- Groq's built-in web search (compound) may have been removed on 24 Oct 2026 (usagepricing.com report); not relied on

## Target user
- Persona: Omhar, the plugin's owner and only user of the dashboard
- Job-to-be-done: keep the team's skills current with real, relevant tech, and decide quickly what to adopt
- Usage context: computer, about once a week, after the pop-up or when curious
- Tech proficiency: power user (developer)
- Accessibility / constraints: plain words in every story (layman's terms), WCAG AA

## Open items
- none
