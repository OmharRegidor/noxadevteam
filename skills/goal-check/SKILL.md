---
name: goal-check
description: This skill should be used to turn what the user said "done" means into numbered, checkable goals (Bryl, in Planning Mode, writes .noxa/<slug>/goals.md), and then to prove each goal on video against the running app (Franco, in the verify-and-fix loop's goal lane). A goal that the video does not show is a P1 finding the loop fixes. GREEN requires every goal done. Triggers on 'goals', 'is it aligned with what I asked', 'check it matches the goal', 'acceptance check', 'done means', 'prove it works on video', 'goal check'.
---

# Goal Check

Tests prove the code does what the code says. The goal check proves the app does what **the
user** asked for. Each goal is acted out in the browser, recorded, and judged from the frames.

## 1. Writing the goals (Bryl, Planning Mode)

Write `.noxa/<slug>/goals.md` from `brief.md` (its "Done means" answer, main steps and
decisions), `ux-directive.md`'s per-goal acceptance criteria, and `prd.md`'s stories when they
exist. Its headings and columns are read by other agents; keep them exactly:

```markdown
# Goals: <feature>

| # | Goal | Start | Steps | Pass when | Width | From |
|---|---|---|---|---|---|---|
| G1 | A customer can book a cleaning without help | /book | pick "Deep clean"; pick the first free day; pick 10:00; fill name and phone; press "Book" | the confirmation screen shows the service, day and time; no error on screen or console | 390, 1440 | brief Decision 3 |
| G2 | A full day cannot be booked | /book | pick a day with no free times | the day is shown as full and cannot be picked | 390 | brief Decision 7 |
```

Rules:
- **One goal per thing the user will judge the work by.** The main journey is always G1. Add
  each side path the brief keeps in scope (cancel, empty, error, a role that sees less).
  Usually 3 to 8 goals.
- **Goal** is in the user's words, never code words.
- **Steps** are things a person does on screen, in order, with the real labels from the plan or
  mockup. No step may need a value the brief does not give; use sample data the plan names.
- **Pass when** is something you can see in a frame: text on screen, a screen that appears, a
  thing that cannot be clicked. Never "works well" or "feels fast". A time limit is allowed
  when the brief set one.
- **Width:** the device the brief says matters most; both 390 and 1440 when it says both.
- A goal that needs a key or account the user does not have yet gets `needs: <key>` in
  **From**.
- **Design match (screens with a `design-brief.md`):** add one goal, `D1 Looks and moves as
  agreed`. Steps: open each main screen at the brief's widths and scroll it top to bottom.
  Pass when: every Must have is on screen; the story sections appear in the agreed order; each
  named motion effect is seen in the frames where it was agreed (and is still with reduced
  motion); fonts and colours match `look.md`; nothing on the Never list appears. A miss is P1.
- Backend-only work with no screen: the goal acts through the API instead (Steps are requests,
  Pass when is the response), and the check uses no video.

## 2. Checking the goals (Franco, in the verify-and-fix loop)

The orchestrator has started the dev server. For each goal:

1. **Write the goal as a Playwright Test spec** with `Skill("playwright-e2e")`, in the project's
   e2e folder as `goals-<slug>.spec.ts`, one `test` per goal, named `G1 <goal>`. Each step is a
   `test.step` with an `expect` after it, and the last `expect` is the **Pass when**. Put at the
   top: `test.use({ video: 'on', viewport: { width: <width>, height: 900 } });` (one `describe` per
   width when the goal has two). The spec stays in the repo: next time it
   runs in the quality gate as a normal e2e test.
2. **Run it:** `npx playwright test <spec> --output .noxa/<slug>/artifacts/goal-video`.
3. **Watch it.** A passing `expect` is not enough: the user judges by what they see. Cut each
   video into frames with `Skill("video-capture")`'s `frames` command, and look at the frames
   for each step and for the end screen. Compare the end screen with the approved mockup when
   there is one.
4. **Judge each goal:**
   - `done`: the spec passed AND the frames show the **Pass when** as the user would see it.
   - `not done`: the spec failed, or it passed but the frames show something else (an error
     toast, a blank area, the wrong screen, text cut off, a layout far from the mockup).
   - `waiting on you`: the goal has `needs: <key>` and the key is missing. Not a finding.
5. **Report each `not done` as a finding:** `category: goal`, `source: franco-qa`, severity
   **P1** (P0 for G1, the main journey), `location` best guess, `evidence` the frame and second,
   e.g. `.noxa/<slug>/artifacts/evidence/G1-step4-6.2s.png`, `description` what the goal needed
   and what the video showed, `suggested_fix`. Owner by kind: screen problems Jazelei, data or
   server problems Omhar.
6. **Delete as you go.** Copy only the frames you cite into `.noxa/<slug>/artifacts/evidence/`,
   then delete `goal-video/` and every other frame (`clean`). The loop deletes `evidence/` after
   its final verdict.

**Which goals each round.** Round 1 checks every goal. Later rounds re-check the goals still
`not done`, plus any `done` goal whose screens or server code the last fix touched. Before the
loop can say GREEN, every goal must be `done` (or `waiting on you`) after the last fix.

**No Playwright Test, and it cannot be added** (the plan did not approve it): walk each goal
with the Playwright MCP tools, record it with `Skill("video-capture")` using `--step` for the
clicks, take frames, and judge the same way. Say "goal specs not saved" in the report.

**Runtime unavailable:** every goal is `not checked`, the report says why, and the loop's
GREEN is marked "goals not checked on video".

## 3. What the user sees

The final report opens with the goal table, one line each:

```
G1 Book a cleaning without help: done (booked in 5 steps, confirmation shown)
G2 A full day cannot be booked: done
G3 Pay by card: waiting on you (add STRIPE_SECRET_KEY to .env.local)
```

Every word follows `plain-language-brief`.
