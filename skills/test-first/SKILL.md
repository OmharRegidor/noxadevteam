---
name: test-first
description: This skill should be used to run test-driven development (TDD) on every build that has logic. Before any app code is written, Franco turns the approved plan into unit tests that fail (red); then Omhar and Jazelei write only the code that makes them pass (green) and tidy it with the tests still passing (refactor). Runs in /noxa-build STEP 2.9 and /noxa-extend STEP 4.9, right after the build lock starts and before the build; solo /jazelei and /franco fixes follow the same red-green order. Covers frontend and backend logic (calculations, validation, data handling, API handlers, hooks, state, what happens on a click); never looks, layout or animation. Triggers on 'TDD', 'test first', 'test-driven', 'red green refactor', 'write the tests before the code', 'failing test first'.
---

# Test First (TDD)

Owner of the tests: **Franco**. Owners of the code: **Omhar** (server and data) and **Jazelei**
(screens and frontend logic). Every word the user reads follows `plain-language-brief`.

The order is fixed: **red, then green, then refactor.** No app code is written for a behaviour
until a test for it exists and has been seen failing.

## 1. When it runs

| Run | Step | Before |
|---|---|---|
| `/noxa-build` | STEP 2.9, the first step after the build lock starts | STEP 3 Build |
| `/noxa-extend` | STEP 4.9, the first step after the build lock starts | STEP 5 Build |
| Solo `/jazelei` build or fix with logic | before the first edit | the code change |
| `/franco` debug fix | already red first (`unit-tests`, "a test must be able to fail") | the owner's fix |

**Skip** on T0, when the plan's `## Tests first` says `N/A` (no logic: copy, styles, layout
only), or when the project has no test runner and the plan did not approve one. Each skip is one
`DECIDED` line in `calls-made.md` with the reason, and STEP 3.2 / 5.2 writes tests after the
build as before.

## 2. In the plan (Bryl, before the checkpoint)

Bryl writes a `## Tests first` section in `plan.md`, from the goals, acceptance criteria and Test
scenarios:

```
## Tests first
- Runner: <Vitest | Jest | node:test | "adds Vitest (new dependency)">
- T1 <behaviour in one sentence> · owner: omhar | jazelei · file: <test path>
- T2 ...
```

One line per behaviour that can be checked without a browser: each rule, calculation, check,
data change, API answer and error path, and for screens each state change on a user action
(React Testing Library). Edge cases get their own line. Looks, layout and motion never go here.
The user sees this list on the plan page and approves it with the plan, so nothing is asked later.

In `## Per-agent contracts`, Franco's contract **owns the test files** named above. Each
builder's DONE-WHEN starts with "every Tests first line it owns passes" and its DO-NOT says
"never edit a test file".

## 3. Red: Franco writes the failing tests (before any code)

1. Read `plan.md` (`## Tests first`, Types & signatures in the contracts, Test scenarios) and
   `goals.md`. Use the project's runner and naming (`unit-tests` sections 1 and 3).
2. Write one test per `T` line, named as a sentence. Import the module, function or component
   from the exact path and signature the contract names, even though it does not exist yet.
3. Run the suite. Every new test must **fail for the right reason**: the module is missing, the
   function returns nothing, or the result is wrong. A test that fails on a typo, a bad import
   path or a broken fake is Franco's to fix now. A test that passes before any code exists is
   wrong: fix it or delete it.
4. Old tests keep passing. Do not touch app code.
5. **No test is better than a bad test** (from Lauren Tan's pstack `tdd` and its "test behaviour,
   not implementation" rule). A bad test mostly checks fakes, copies the code's current internals,
   depends on timing or shared state, or needs heavy setup for a small rule. Judge each test with
   two imagined edits: break the behaviour (the test must fail) and change only the internals (the
   test must still pass). A `T` line that cannot get a good unit test gets the closest real check
   instead (a script, a browser step in the flow check) and a `DECIDED` line saying why.
6. Write `.noxa/<slug>/tests-first.md`:

```
# Tests first (red)
| T | Behaviour | Test file | Owner | Red reason |
|---|---|---|---|---|
| T1 | rejects a phone number with letters | src/lib/phone.test.ts | omhar | module not found |
Suite before build: <n> new failing (expected), <n> old passing
```

## 4. Green: the builders make them pass

Each builder gets `tests-first.md` and its test files in the spawn prompt, and works one test at
a time:
1. Write the smallest code that makes the next failing test pass.
2. Run that test, then the whole suite. Nothing that passed before may fail now.
3. **Refactor**: clean names, remove repeats, reuse what exists, with the tests still passing.
4. Next test.

A builder never edits, skips or deletes a test (`.skip`, `.only`, weaker expectations). A test
the builder thinks is wrong goes in the report as `TEST DISPUTE: <T id> <why>`; Franco decides
in STEP 3.2 / 5.2: fix the test (the plan meant something else) or keep it (the code is wrong).
Every dispute is logged in `calls-made.md`.

The builder's report lists each `T` line it owns as `green` or `still red (<why>)`.

## 5. After the build (Franco, STEP 3.2 / 5.2)

1. Run the whole suite. Every `T` line must be green.
2. Settle each `TEST DISPUTE`.
3. Add tests for logic the build added that no `T` line covers (`unit-tests`), so nothing new is
   untested.
4. Check each test can fail: break the line under test once, see it fail, undo
   (`unit-tests` section 3).
5. A `T` line still red is a P1 finding for its owner, fixed before the 9-Gate. The 9-Gate's
   unit gate blocks while any test fails, and the goal lock keeps the run going until it passes.

## 6. Report line (final report, "What was built")

```
Tests first: <n> written before the code, <n> green · <n> added after · disputes: <n>
```

## Boundaries

- Tests first covers logic, front and back. Looks, layout, motion and whole flows across pages
  stay with Gemini's screenshots, Franco's flow video and the E2E gate.
- No new test runner without the user's approval at the plan checkpoint (`unit-tests` section 1).
- Fast and isolated: no real network, database, email or clock (`unit-tests` section 3).
- The build lock holds: nobody asks the user anything from STEP 2.9 / 4.9 to the final report.
