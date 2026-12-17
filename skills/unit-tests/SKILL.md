---
name: unit-tests
description: This skill should be used by Franco to write unit tests. After the build in /noxa-build and /noxa-extend (before the quality gate), after /franco fixes a bug (a test that would have caught it), and whenever the user asks for unit tests. Tests the logic (calculations, validation, data handling, hooks, API handlers) with the project's own runner (Vitest or Jest), fast and isolated, including edge cases. Triggers on 'unit test', 'write tests', 'add tests', 'test coverage', 'regression test', 'vitest', 'jest'.
---

# Unit Tests

Owner: **Franco**. Every word the user reads follows `plain-language-brief`.

## When

| Moment | What to test |
|---|---|
| Before the build (`/noxa-build` STEP 2.9, `/noxa-extend` STEP 4.9) | TDD: the plan's `## Tests first` lines as failing tests, before any app code (`test-first`) |
| After the build (`/noxa-build` STEP 3.2, `/noxa-extend` STEP 5.2) | Every test-first test green, then the new or changed logic no test covers yet |
| After `/franco` fixes a bug | One test that fails on the old code and passes on the fix |
| The user asks | What they name, or the riskiest untested logic first |

## 1. Find the runner

Read `package.json`. Use what the project has: Vitest, Jest, or the framework's own (for
example `node:test`). Follow its config and the project's naming: `*.test.ts` next to the
file, or a `tests/` folder, whichever the project already uses.

**No runner?** Do not add one on your own: it is a new dependency in the user's project.
Inside a pipeline, Bryl's plan proposes Vitest and the user approves it at the plan
checkpoint. If the plan did not, do not ask: the build runs hands-off (`hands-off-build`).
Write no tests, list the tests you would write in your report, and return
`DECIDED: no new test runner -> tests listed for later (the plan did not approve one)`.
Outside a pipeline, ask the user first.

## 2. What to test

Test the **logic**, not the markup:
- functions that calculate, decide, format or check (prices, dates, form validation)
- data handling: what is saved, read, filtered or changed
- hooks and state changes
- API handlers: the right answer for good input, the right error for bad input

For each, cover: the normal case; edge cases (empty, zero, too long, wrong format, missing
field); and each error path. For a component, test what the user sees and does (React
Testing Library: find by role or label, click, type), never its internals.

Skip what a unit test cannot prove: layout, looks, whole flows across pages (that is the
Flow check on video), and third-party code.

## 3. Rules

- **Fast and isolated.** No real network, database, email or clock. Fake them at the edge
  (`vi.mock` / `jest.mock`, a fixed date, a fixed random seed).
- **Test what the code does, not how.** A test must survive a refactor that keeps behaviour.
- **One behaviour per test**, named as a sentence: `rejects a phone number with letters`.
- **A test must be able to fail.** For a bug fix: run the test on the old code first and see
  it fail, then on the fix and see it pass. For new code: break the line under test once,
  confirm the test fails, then undo.
- **Do not chase a coverage number.** Cover the logic that matters and the paths that can break.
- Do not change app code to make a test pass. A failing test that shows a real bug is a
  finding for the owner (Jazelei for UI, Omhar for server).

## 4. Finish

1. Run the whole unit suite, not just the new tests. Everything passes.
2. Report, in plain words:

```
Unit tests
- Added: <n> tests in <files>
- Covers: <the logic, in plain words>
- Bugs found: <none | finding + owner>
- Suite: <n> passed, <n> failed
```
