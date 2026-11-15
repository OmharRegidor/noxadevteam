---
name: tech-trial
description: This skill should be used by every agent before using a library, framework, API, SDK, design system or tool version that is new to the project or new since the agent's training - so the team always works from current documentation and never experiments inside a client project. Look up the exact version with Context7 (and the web for release notes), check it is maintained and fits the stack, build a small test outside the project, record what was learned, and add it to the project only with plan approval. Also covers keeping skill files current through a reviewed monthly refresh. Triggers on 'new library', 'new framework', 'new version', 'upgrade to', 'latest version', 'is this still current', 'try this tool', 'should we use', 'migrate to', 'breaking changes', 'release notes', 'Context7', 'up to date docs', 'outdated'.
---

# Tech Trial

The agents' own knowledge has a cut-off date; libraries ship new versions every month. So the team
checks current docs every time, and tests anything new outside the client project before it goes
in.

**Who:** every agent. Bryl applies it at plan time (any new dependency or major upgrade in the plan
names its trial); builders apply it before writing code with a library; Custodio checks new
packages with `supply-chain-security`.

## 1. Always: look it up first (every run)

Before writing code that uses a library, framework, platform API or design guideline:
1. Read the version the project uses (`package.json`, lockfile, `app.json`, `build.gradle`).
2. **Context7:** `resolve-library-id` for the library, then `query-docs` with the exact version in
   the question ("Next.js 16 route handlers", "Supabase JS v2 auth"). Use the library ID directly
   when known (e.g. `/vercel/next.js`).
3. For anything released in the last months, also read the official release notes or changelog on
   the web.
4. Follow the docs, not memory. When docs and memory disagree, the docs win; say so in the report.
5. Context7 not available in this run: use WebFetch on the official docs, and say "docs checked
   on the web".

## 2. Before adding something new: a trial

Something is "new" when the project does not use it yet, or it is a major version upgrade, or it
appeared after the agent's training.

1. **Check it is worth it:** maintained (a release in the last 6 months), widely used or backed by
   a known publisher, licence fits (`supply-chain-security` section 1), supports the project's
   stack and versions (React 19, the Node version, the New Architecture for React Native), and its
   size is acceptable (`performance-testing` budgets).
2. **Build a small test outside the project:** in the session scratchpad (or a throwaway branch
   or folder never merged), a minimal example of exactly the use case the plan needs, from the
   current docs. Run it. For UI, look at it in the browser at phone and desktop widths.
3. **Record the result** in `.noxa/<slug>/trials/<name>.md`:

   ```
   # Trial: <library> <version> · <date>
   Use case: <what the plan needs> · Docs: <Context7 ID or URL>
   Worked: yes | partly | no · Size: <KB> · Licence: <name> · Maintained: <last release>
   Gotchas: <what differed from memory or blog posts>
   Recommendation: adopt | adopt with care | do not adopt (<why>)
   ```

4. **Add it to the project only when the plan approves it** (a new dependency is a decision for
   the user, `hands-off-build`). During the build lock, a trial that fails means using what the
   project already has, logged as a call.
5. Delete the scratch test afterwards (the user's standing rule on generated files).

## 3. Upgrades of what the project already uses

- Read the migration guide for every major version between the current and the target.
- Upgrade on a branch, one major dependency at a time; run the quality gate, the goal checks and
  the visual comparison.
- Use the official codemods when they exist.

## 4. Keeping skill files current (weekly, reviewed)

Skill files cannot update themselves. A weekly check keeps them fresh without silent changes:

1. The Noxa team dashboard's weekly Convex run reads the release notes and standards the skills
   depend on (about 20 tech areas: React, Next.js, React Native and Expo, Supabase, Tailwind,
   TanStack Query, Playwright, OWASP lists, WCAG, Apple and Android, Core Web Vitals,
   OpenTelemetry, Claude Code and Context7, and more). It writes a short story and a fit rating
   for each find, and the user approves or skips each one there.
2. `/noxadevteam:tech-updates` pulls the approved finds and drafts each change that affects a
   skill (the old line, the new line, the source) on a new branch.
3. The user reviews the branch and merges only the edits they want, then bumps the plugin version
   and the CHANGELOG through the release steps as usual.

Without the dashboard, run the same check by hand monthly.

## 5. Report line

`Docs: <library> <version> via Context7 ✓ (or web) · Trial: <name> → <adopt | not adopted>, notes .noxa/<slug>/trials/<name>.md`

Sources (checked 24 October 2026): [Context7](https://github.com/upstash/context7) (tools
`resolve-library-id` and `query-docs`; name the version in the question; use library IDs for exact
matches).
