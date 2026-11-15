# Completion Mandate — team-dashboard-tech-trend-updates
**Verdict:** COMPLETE ✓

## Cleanups applied
- /simplify: dash: feeds read in parallel in runArea, team read and skill reads side by side, shared storyFields, fail(), newestFinishedRun, simpler toFindView; plugin: team-json.mjs reads zelix.md once. Reverted one cleanup (sharing isMainModule) because the tests copy tech-updates.mjs alone.
- /code-review: applied 2 fixes (GitHub release beats npm copy of the same version; pendingStories drops exhausted finds before batching). Then 3 more review items fixed by Omhar: security patches get their own key and are never "already current"; "seen, no impact" releases recorded in a `seenReleases` table so Groq does not re-judge them; command exit 5 with clear messages on 429 and 413, and a failure step for Mark.
- code-reuse-auditor: validate.mjs imports parseFrontmatter and CORE_AGENTS from team-json.mjs; one sleep, shared literals and Trigger type, team types from the validator.
- dead-code-detector: removed unused SkillGroup type and an unused test export.

## Re-gate result
- 9-Gate after cleanup: PASS (dash format, lint, typecheck, 154/154 tests, build; plugin validator 0 errors, 35/35 tests). Dash commits ce937f4, 5f99282.

## Needs your call (surfaced, not applied)
- `convex/http.ts:94`: one shared rate-limit counter per route means a stranger can lock the owner's command out for up to 1 minute. Custodio accepted this for a one-user app; per-client limits would need a trusted client id.
- `convex/lib/noise.ts:60`: Hacker News text posts without a link share one key (query stripped). Low impact.
- `convex/lib/groq.ts:110`: the 2.5 s gap between Groq calls holds per area only; overlapping slow areas could hit Groq's limit (retries handle it).
- `convex/finds.ts:45`: counts reads up to 4,000 finds per change and caps at 1,000; fine at Starter size, a counter table later.
- `convex/lib/fetchWithTimeout.ts:36`: size cap checked after reading the body and in characters.
- `@axe-core/playwright` installed but not used in the e2e spec (Franco ran axe by hand).
- Core agent list kept in three places; refusal check matches error text.

## Learning logged
- Diwa → Learnings/Dev/lock-down-ai-that-reads-web-text.md: "Lock down an AI that reads web text and then edits files"
