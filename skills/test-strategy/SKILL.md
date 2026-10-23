---
name: test-strategy
description: This skill should be used by Franco on every build with a plan (T1 and above), and whenever the user asks for a test plan, so testing is aimed where failure costs most - a risk-ranked test plan with entry and exit criteria, the right mix of test types for the kind of app, test data and environments, integration tests with fake APIs (MSW) or real databases in containers, timed exploratory sessions, a standard bug report, and proof the tests are good (mutation testing with Stryker, property-based tests with fast-check, a flaky-test rule). Triggers on 'test plan', 'test strategy', 'what should we test', 'risk-based testing', 'exploratory testing', 'test data', 'seed data', 'integration tests', 'MSW', 'testcontainers', 'mutation testing', 'Stryker', 'property-based testing', 'fast-check', 'flaky test', 'bug report'.
---

# Test Strategy

A senior tester does not test everything equally. They find what would hurt most if it broke,
test that hardest, and prove the tests themselves would catch a bug.

**Who:** Franco writes the test plan with Bryl's plan and runs it. Omhar and Jazelei keep the test
data and fakes working. The other QA skills (`accessibility-testing`, `performance-testing`,
`cross-platform-testing`, `api-and-release-testing`, `ai-feature-evals`) plug into this plan.

## 1. The risk-ranked test plan (in plan.md's Test scenarios)

For each feature in the plan, score **impact** (money, data, legal, the main journey = high) and
**likelihood** (new code, complex logic, many states, outside services = high). Then:

| Risk | Testing |
|---|---|
| High impact, high likelihood | unit + integration + end-to-end + exploratory session; tested on every browser in `cross-platform-testing` |
| High impact, low likelihood | integration + end-to-end on the main path |
| Low impact, high likelihood | unit tests on the logic, one end-to-end smoke |
| Low, low | covered by the smoke test and the goal check |

Write the result as a short table in the plan: feature, risk, which test types, which skills.
**Entry criteria** (when testing starts): the build passes the quality gate. **Exit criteria**
(when testing is done): every goal done (`goal-check`), no open P0/P1, high-risk features tested at
every level listed, and the checks from the other QA skills that apply have passed.

## 2. The right mix of test types

- **Static** (types, lint) catches the most for the least: always on (`nine-gate-quality`).
- **Unit** for logic with many cases: calculations, validation, parsing (`unit-tests`).
- **Integration** for the parts working together: a route with its database, a component with its
  data. For most web apps this is the widest layer (the "testing trophy").
- **End-to-end** for the journeys users pay for (`playwright-e2e`, `goal-check`); few, stable,
  on the main paths and the costly side paths.
- Pick the shape by app type: a logic-heavy backend leans on unit and integration; a UI-heavy app
  leans on integration and end-to-end. Say which in the plan.

## 3. Test data and environments

- **Seed data** in code (a `seed` script), never copied from production. Realistic: long names,
  accents, emoji, empty fields, the maximum lengths. → findings for missing seeds are P2.
- **Factories** (a function that builds a valid user, order, booking with overrides) instead of
  hand-written objects in each test.
- **Each test sets up and cleans up its own data**, so tests can run in any order and in parallel.
- **Outside services are faked in tests:** HTTP calls with MSW (Mock Service Worker) or the
  provider's test mode (Stripe test keys, a test inbox such as Mailpit for email). Never real
  charges, real emails or real SMS from tests.
- **Databases in integration tests:** a real database of the same kind (a local Supabase,
  or Postgres in a container with Testcontainers), reset between tests. Mocking the database
  hides the bugs integration tests are for.
- **Time and randomness** are controlled (fake timers, fixed seeds, a fixed time zone in CI), so a
  test gives the same answer every run.

## 4. Exploratory sessions (high-risk features)

Scripts only find what someone thought of. For each high-risk feature, Franco runs one timed
session in the live app with the Playwright tools:

- **Charter (one line):** "Explore <area> with <resources or approach> to discover <kind of
  problem>", e.g. "Explore checkout with slow network and double clicks to discover lost or
  duplicate orders".
- **Timebox:** 20 to 40 minutes.
- **Tours to use:** the money path, the back button and refresh at every step, two tabs at once,
  interrupting (close, reopen, lose network), the longest and strangest inputs, a user with no
  data and a user with a lot, wrong permissions.
- **Notes:** what was tried, bugs found (as findings), questions, and areas that need a script.

## 5. Bug reports (every finding Franco writes)

```
Title: <what is wrong, where> (e.g. "Booking confirms a time that is already taken")
Severity: P0-P3 · Area: <screen or endpoint> · Found in: <commit or build>
Steps: 1. ... 2. ... 3. ...
Expected: <what should happen>   Actual: <what happens>
Evidence: <frame, screenshot, log line, request and response>
Environment: <browser/device, viewport, account type, data>
Frequency: always | sometimes (<n of m>) | once
```

Severity is the impact on users and the business; priority is set by Bryl in triage.

## 6. Prove the tests are good

- **Coverage is a hint, not a goal.** Low coverage on high-risk code is a finding; a high number
  alone proves nothing.
- **Mutation testing** on high-risk logic (money, permissions, validation): Stryker
  (`npx stryker run`, JavaScript and TypeScript) changes the code on purpose and checks that a test
  fails. A surviving mutant in high-risk code is a missing test (P2). Run it on those files only;
  it is slow on a whole codebase.
- **Property-based tests** for logic with many possible inputs (parsers, price and date math,
  validation): fast-check generates thousands of inputs and shrinks a failure to the smallest
  case. Use it where a few examples cannot cover the space.
- **Flaky tests:** a test that passes on retry is a bug, not luck. Quarantine it (mark it and keep
  it out of the gate) for at most one run, find the cause (timing, shared data, order, network),
  fix it, and bring it back. Never fix a flaky test with a fixed `sleep` or by raising retries.

## 7. How Franco reports it

In the execution report: `Test plan: <n> features · risk H/M/L <n>/<n>/<n> · exploratory sessions
<n> · mutation score on high-risk files <n%> or not run · flaky quarantined <n>`.

Sources: ISTQB Foundation Level syllabus v4 (risk-based testing, test levels, entry and exit
criteria; check [istqb.org](https://www.istqb.org) for the current version);
[Stryker Mutator](https://stryker-mutator.io); [fast-check](https://fast-check.dev);
[MSW](https://mswjs.io); [Testcontainers](https://testcontainers.com). Checked 24 October 2026.
