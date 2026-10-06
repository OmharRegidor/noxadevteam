---
name: playwright-e2e
description: Generate and run Playwright E2E tests from a plan. Use during /noxa-build Phase 4 to author tests/e2e specs covering golden path, validation errors, loading/empty/error states, and auth/permission cases.
---

# Playwright E2E

## When to invoke
- During /noxa-build Phase 4 (Franco)
- Whenever generating new E2E specs for a feature

## Prerequisites
- Playwright installed in the project: check `package.json` for `@playwright/test`. If missing, scaffold via `npm init playwright@latest` (interactive — confirm with user before running in /noxa-build).
- `tests/e2e/` directory exists or will be created.
- Dev server can be started — check `package.json` for `dev` script.

## Procedure

### Step 1: Read the plan
Open `.noxa/<slug>/plan.md` and locate:
- "User Flow" Mermaid diagram → identifies the golden path.
- "Test scenarios" section → enumerates required cases.

### Step 2: Match existing patterns
List `tests/e2e/` if it exists. Read 1–2 existing specs to identify:
- Page Object Model (POM) usage or inline selectors.
- Fixture patterns (auth helpers, test data).
- Base URL convention.
- Wait/assertion idioms (`expect(locator).toBeVisible()` vs `waitForSelector`).

Match the existing style. Do NOT introduce a new convention.

### Step 3: Generate the spec file

Create `tests/e2e/<slug>.spec.ts` with this structure:

```ts
import { test, expect } from "@playwright/test";

test.describe("<feature description>", () => {
  test("golden path: <one-line description>", async ({ page }) => {
    await page.goto("/<starting-route>");
    // <steps for happy path>
    await expect(page.getByRole("<role>", { name: "<accessible name>" })).toBeVisible();
  });

  test("validation error: <case>", async ({ page }) => {
    // <trigger invalid input>
    await expect(page.getByText("<expected error message>")).toBeVisible();
  });

  test("loading state shows briefly", async ({ page }) => {
    // <trigger slow request via route interception>
    await page.route("**/api/<endpoint>", route => setTimeout(() => route.continue(), 500));
    // <assert skeleton or spinner visible>
  });

  test("empty state when no data", async ({ page }) => {
    await page.route("**/api/<endpoint>", route => route.fulfill({ json: [] }));
    await expect(page.getByText("<empty state copy>")).toBeVisible();
  });

  test("error state when request fails", async ({ page }) => {
    await page.route("**/api/<endpoint>", route => route.fulfill({ status: 500 }));
    await expect(page.getByRole("alert")).toBeVisible();
  });

  // If feature has auth gates:
  test("redirects unauthenticated users to login", async ({ page }) => {
    await page.goto("/<protected-route>");
    await expect(page).toHaveURL(/\/login/);
  });
});
```

### Step 4: Selector discipline
- Prefer `getByRole`, `getByLabel`, `getByText` — accessibility-aligned.
- Use `data-testid` only when semantic selectors are impossible.
- Avoid CSS class selectors (brittle to refactors).

### Step 5: Run the tests

```bash
npx playwright test tests/e2e/<slug>.spec.ts --reporter=line
```

If a dev server is needed and Playwright config has `webServer` set, Playwright will start it. Otherwise the test author must ensure it's running.

### Step 6: Diagnose failures
For each failing test:
1. Read the assertion that failed.
2. Capture screenshot: `--screenshot=only-on-failure` (default in most configs).
3. Classify:
   - **Real bug** (implementation doesn't match plan) → flag in report; do NOT modify the test to pass.
   - **Selector drift** (UI changed but test didn't) → fix the selector.
   - **Timing/flake** (passes on rerun) → flag as flaky; add `await expect(...).toBeVisible({ timeout: 5000 })` rather than `page.waitForTimeout`.
   - **Test bug** (assertion wrong) → fix.

### Step 7: Emit the report to `.noxa/<slug>/test-report.md`

```
# Test Report: <slug>

**Outcome:** PASS (n/n) | FAIL (m/n)
**Spec:** tests/e2e/<slug>.spec.ts

## Results
| Test | Status | Duration | Notes |
|------|--------|----------|-------|
| golden path | ✅ PASS | 2.3s | |
| validation error | ✅ PASS | 1.1s | |
| loading state | ❌ FAIL | 5.0s | Skeleton not shown; real bug — see screenshot |
| empty state | ✅ PASS | 0.9s | |
| error state | ✅ PASS | 1.0s | |

## Failures
### loading state shows briefly
**Diagnosis:** Real bug — component renders nothing during loading instead of skeleton.
**Suggested fix:** Add `if (isLoading) return <Skeleton />` to <component> at <path>.
**Screenshot:** .noxa/<slug>/artifacts/loading-state-failed.png

## Flaky tests
None.
```

## Anti-patterns this skill prevents
- Tests that "just check the page loads" with no real assertions.
- Brittle CSS selectors that break on refactor.
- Tests that pass because they wait for nothing in particular (`waitForTimeout`).
- Modifying tests to make them pass when there's a real bug.
- Skipping non-golden-path scenarios.

## Recording a flow on video (Franco's Flow check)

To prove a whole flow works on video, add this at the top of the spec:
`test.use({ video: { mode: 'retain-on-failure', show: { actions: {}, test: { level: 'step' } } } });`
and run it with `--output .noxa/<slug>/artifacts/flow-video`. A passing run keeps no video; a
failing one keeps a video with each action labeled. Delete the folder once the video is used.
If the project's Playwright is too old for `show`, use `video: 'retain-on-failure'`.
