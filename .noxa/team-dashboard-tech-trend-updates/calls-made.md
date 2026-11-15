# Calls the team made for you: team-dashboard-tech-trend-updates
| # | Question | What we chose | Why | To change it |
|---|---|---|---|---|
| 1 | Convex Auth 2.0.0 (3 days old) or 0.0.98? | `@convex-dev/auth` 0.0.98 with `@auth/core` 0.41.3 | 2.0.0 is a new major, not yet in the docs; the plan names `@auth/core`; majors need a trial first | trial 2.0 outside the project, then bump |
| 2 | TypeScript 7.0.2 (newest) or 5.9.3? | 5.9.3 | `typescript-eslint` supports only TypeScript below 6.1 | move up when `typescript-eslint` supports 7 |
| 3 | ESLint 10 or 9? | 9.39.5 | the plan says 9.x; Next's lint plugins are tested on 9 | bump after a trial |
| 4 | React 19.2.x (plan) or 19.3.x? | 19.3.1 | Next 16.4.6's own template ships React 19.3; newest patch of that line | pin back to 19.2.x in `package.json` |
| 5 | Tailwind via `@tailwindcss/postcss` (plan) or `@tailwindcss/turbopack`? | `@tailwindcss/turbopack` 4.3.5, no `postcss.config.mjs` | it is what Next 16.4's official template uses | swap the loader in `next.config.ts` |
| 6 | Keep the template's `cacheComponents` and `partialPrefetching`? | Turned off | not in the plan; Convex Auth reads cookies in the root layout, which Cache Components would force behind Suspense | turn on in `next.config.ts` after a trial |
| 7 | Leave `dash/app/` empty? | Left a 3-file placeholder (`layout.tsx`, `page.tsx`, `globals.css` with only the Tailwind import) | `next build` needs a root layout and page; Jazelei replaces all 3 | none needed |
| 8 | A moderate `minimatch` warning in the lint tools | `overrides` pins it to 11.0.8 for `typescript-eslint` | `npm audit` now shows 0 issues; lint still passes | remove the override when `typescript-eslint` updates |
| 9 | Dependabot opened major bumps (TypeScript 7, ESLint 10, @types/node 26) on day 1 | Closed them; Dependabot now skips major versions (security updates still come) | majors need a trial (tech-trial section 2); TypeScript 7 breaks lint | remove the `ignore` block in `.github/dependabot.yml` |
| 10 | Which variables must `check-prod-env` require? | The plan's 5 plus `AUTH_GITHUB_ID`, `AUTH_GITHUB_SECRET`, `JWT_PRIVATE_KEY`, `JWKS` | sign-in on prod fails without them | edit `REQUIRED` in `scripts/check-prod-env.mjs` |
| 11 | Commit author for the new repo | `OmharRegidor <omharregidor@gmail.com>`, set for that repo only | matches the plugin repo; the machine's global git user is another account | `git config user.email` in the repo |
| 12 | `typecheck` failed in CI (`LayoutProps` not found) | `typecheck` runs `next typegen` before `tsc --noEmit` | Next 16 makes those types at build time; CI has no `.next` folder | none needed |
| J1 | How does the e2e test sign in? | Dev-only form under the GitHub button ("Test sign-in, development only") calling signIn("e2e"); dropped from production builds | plan answer 1; the test value is never stored in the app | remove `components/TestSignIn.tsx` |
| J2 | Refused-account marker | `/signin?refused=1` or NOT_ALLOWED shows "This dashboard is private." | simplest | change the text in `app/signin/page.tsx` |
| J3 | Feed order note | "Newest first" in the feed; pop-up stays oldest first | matches `finds.list` | ask to flip the order |
| J4 | Drafting count text | "Approved, waiting to draft: N" | matches goal G5 | edit `components/DraftPanel.tsx` |
| J5 | Phone order | Feed, then drafting, then team; on computers drafting sits top right | brief decision 30 | edit `components/Dashboard.tsx` |
| J6 | Agents shown in team panel | The 9 core agents in team order; Zelix as a skill group | mockup | edit `components/TeamPanel.tsx` |
| J7 | Release title row | Shown only when it adds more than product and version | less noise | edit `components/FindSpec.tsx` |
| J8 | Drafted with no edit | "Drafted, no edit needed, on branch <name>" | clear status | edit `lib/status.ts` |
| J9 | Failed sources | First 3 named, then "<n> more did not answer." | plan limit of 3 | edit `components/RunStatus.tsx` |
| J10 | Run now while running | Disabled; "A run is already going." / "The run did not start. Try again." | no double runs | edit `components/RunStatus.tsx` |
| J11 | Status filter | URL updated with history.replaceState, no server round trip | fast, shareable | edit `components/FeedPanel.tsx` |
| J12 | Panel data fails | Each panel says "<panel> did not load." with Try again, plus page error.tsx | one failure never blanks the page | edit `components/PanelBoundary.tsx` |
| J13 | Favicon | `app/icon.svg`, an ink dial | public/ is Gab's; removes a 404 | replace the file |
| J14 | Shared building blocks | `components/ui.tsx` (Button, Dot, Chip, AgentChip, PanelHeading, EmptyState, LoadingBox, ErrorLine) | no repeated styles | n/a |
| 13 | `commands/agents/zelix.md` line 1 has no " -- " (persona files are protected) | `team-json.mjs` also reads `# <Name> <Role>`: Zelix, "Design Lead" | the persona file cannot be edited; the 9 core personas all use " -- " | add " -- " to zelix.md line 1 in a later release |
| 14 | Zelix's catalog skills are table rows, not `Skill("x")` mentions | `team.json` lists them under the Zelix agent and in group `zelix` | the catalog is Zelix's skill list | none needed |
| 15 | Feed sources that did not work as written | `facebook/react` and `facebook/react-native` moved to `react/react` and `react/react-native`; `TanStack/query` (dated tags, no versions) became npm `@tanstack/react-query`; `GoogleChrome/web-vitals` (no GitHub releases) became npm `web-vitals`; ASVS and Context7 get a tag pattern. All 8 RSS/Atom URLs answered 200 | each source must give versioned releases | edit `dash/convex/lib/areas.ts` |
| 16 | Which Groq model? | `GROQ_MODEL=openai/gpt-oss-120b` on dev (Gab sets the same on prod), `reasoning_effort: low`, reasoning hidden, up to 1,500 output tokens | newest production model on Groq's live models page with JSON mode; its reasoning tokens would not fit in 500 | change `GROQ_MODEL` in Convex env |
| 17 | Groq fit reason over 160 characters | shortened, not rejected; the story still must be 20 to 600 characters | a long reason is not a bad answer | `parseStory` in `dash/convex/lib/groq.ts` |
| 18 | How a pending story is retried without the release notes | `finds.notes` keeps the plain-text notes only while the story is pending, then is cleared; new index `finds.by_status_reviewed` gives "oldest approval first" | the retry needs the notes; the command needs approval order | none needed |
| 19 | Dev bearer for the command tests | Omhar made a throwaway dev-only bearer, set its SHA-256 as `DASHBOARD_TOKEN_SHA256` on dev, and saved the value in the run scratchpad (`dev-dashboard-bearer.txt`, mode 600) for Franco's G7; delete it after G7 | the plan's dev token was not set yet; your real token stays prod-only | Gab may replace it with `npx convex env set` |
| 20 | GitHub refusal page | Convex Auth sends a refused GitHub sign-in back to `redirectTo` without a `code`; the sign-in button should use `redirectTo: "/signin?refused=1"` so the page can show "This dashboard is private." (a success is sent on to `/` by `proxy.ts`) | there is no other signal from Convex Auth | Jazelei's `SignInButton` |
| 21 | Team read on dev | fails with 404 until `team.json` is on GitHub `main` (release 1.38.0); dev uses the snapshot from `seed:saveTeam` | expected per plan | push the release |
| R1 | G6 empty Skipped text | "Nothing skipped." (mockup state text) instead of "Nothing here yet." | the approved mockup names a sentence per tab | edit `components/FeedPanel.tsx` EMPTY_TITLES |
