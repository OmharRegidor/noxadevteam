---
name: goal-and-loop
description: This skill should be used when work needs to keep going without the user prompting each step, or needs something slow watched over time. It covers Claude Code's two built-in commands. /goal keeps Claude working until a checkable finish line is true; only the user can start it, so Bryl writes the exact line to paste. /loop repeats a check on a timer or at a self-chosen pace; Gab proposes it for deploys, CI runs, migrations and DNS, and the main session starts it after the user agrees. Triggers on a verify loop that ends ESCALATE, 'keep going until', 'until all tests pass', 'don't stop until', 'watch the deploy', 'check the CI', 'poll', 'wait for the migration', 'tell me when it's live'.
---

# Goal and Loop

Two built-in Claude Code commands, and when the team uses each. Every word the user reads
follows `plain-language-brief`.

| | `/goal <finish line>` | `/loop [interval] <task>` |
|---|---|---|
| What it does | Claude keeps working, turn after turn, until the finish line is true | Runs a task again and again: every interval, or at a pace Claude picks (1 minute to 1 hour) |
| How it ends | The finish line is true; a checker judges it impossible; an error; or the user types `/goal clear` | The task calls itself done and stops; Esc; a timed loop expires after 7 days |
| Who starts it | **Only the user.** No agent can start it | The main session, through the built-in `loop` skill, after the user says yes |
| Owner on the team | **Bryl** writes the line | **Gab** proposes the loop |
| Runs where | This session | This session, only while Claude Code is open and idle between turns |

Neither works inside a subagent. A subagent that needs one returns the proposal to the main
session, which shows it to the user.

Docs: https://code.claude.com/docs/en/goal.md and https://code.claude.com/docs/en/scheduled-tasks.md

## `/goal`: keep going until it is done

**Use it when** a job has a clear, checkable finish line and needs more turns than a normal run:
- **A run that ends `ESCALATE`.** `/noxa-build`, `/noxa-extend` and `/noxa-verify` stop after 3
  fix rounds. Their final report gives a ready line to finish the job.
- **A big job with a test-shaped finish line**: "every test in the payments folder passes",
  "no type errors left after the upgrade", "all 40 pages load without console errors".

**Do not use it** for open-ended work ("make it better"), for anything that needs a decision
from the user partway through, or for anything a single normal run can finish.

**How Bryl writes the line.** One sentence, at most 4,000 characters, that a checker can judge
from what Claude did and printed:
1. **The finish line, made checkable.** Name the command to run and the result to see:
   "`/noxa-verify <slug>` returns GREEN", "`npm test` passes with 0 failures".
2. **The scope.** The files or findings it covers: "the 2 remaining P1 findings in
   `.noxa/<slug>/verify-report.md`".
3. **A way out.** "or stop after 5 attempts and say what blocks it". A goal with no exit can
   spend a lot before a checker calls it impossible.
4. **The rails.** Anything it must not do: "without changing files outside `src/booking/`".

Show it in a fenced block, ready to paste, with one line saying what it will do:

```
/goal the 2 remaining P1 findings in .noxa/add-booking/verify-report.md are fixed and /noxa-verify add-booking returns GREEN, without changing files outside src/booking/, or stop after 5 attempts and say what blocks it
```

Never start it yourself, and never phrase it as already running. The user decides.

## `/loop`: watch something slow

**Use it when** the team must wait for something outside this session that changes on its own
clock: a deploy going live, a CI run, a long database migration, DNS or an SSL certificate,
a review status on a pull request.

**Do not use it** to wait for the team's own agents (they report back when they finish), for
a one-off check, or for anything that needs the user's decision each time.

**How Gab proposes it.** Ask first with `AskUserQuestion`, because every run of the loop costs
tokens. Say in plain words:
- what it checks, and the exact command or page it looks at
- how often: match the thing's real pace. A CI run of about 8 minutes needs one check at about
  8 minutes, not eight 1-minute checks. Prefer the self-paced loop (no interval) with a clear
  stop condition.
- when it stops: "when the deploy shows Ready, or after 1 hour"
- what happens then: "I tell you, with the live link" or "I start the next step"

On a yes, the main session invokes the built-in `loop` skill with that task, for example
`/loop check the Vercel deploy for this commit; stop when it shows Ready or Error, then tell me`.
On a no, give the user the same line to run later.

**Always stop it.** When the stop condition is met, end the loop (the self-paced loop ends
itself; a timed loop is deleted). Never leave a loop running after its job is done.

## Rules for both

- Only from the main session. Inside a pipeline, the orchestrator shows the proposal.
- Plain words, and the exact line to paste or run, every time.
- Name the stop. A goal or loop without a stop condition is not allowed.
- Nothing secret in the line: no keys, tokens or passwords. The line is saved in the session.
