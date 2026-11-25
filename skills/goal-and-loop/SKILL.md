---
name: goal-and-loop
description: This skill should be used when work needs to keep going without the user prompting each step, or needs something slow watched over time. It covers the team's goal lock and Claude Code's built-in /goal, /loop, /ship and /steward commands. The goal lock (hooks/goal-lock.cjs, a Stop hook like /goal) keeps a run or a solo agent working until every goal in .noxa/<slug>/goal-lock.json is done, then makes it show the user the result; every pipeline starts it at the build lock. /goal keeps Claude working until a checkable finish line is true; only the user can start it, so Bryl writes the exact line to paste. /loop repeats a check on a timer or at a self-chosen pace; Gab proposes it for deploys, CI runs, migrations and DNS, and the main session starts it after the user agrees. /ship (commit, push, open a pull request, review, fix, watch until merged) and /steward (watch an open pull request) are user-only too, so a GREEN run ends with the exact /ship line to type. Triggers on a verify loop that ends ESCALATE, 'keep going until', 'until all tests pass', 'don't stop until', 'watch the deploy', 'check the CI', 'poll', 'wait for the migration', 'tell me when it's live', 'ship it', 'open a PR', '/ship', '/steward', 'watch my PR'.
---

# Goal and Loop

The team's goal lock, four built-in Claude Code commands (`/goal`, `/loop`, `/ship`, `/steward`), and when the team uses each. Every word the user reads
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

## Goal lock: the team's own `/goal`

`/goal` is a Stop hook: after each turn, it checks the finish line and keeps Claude working if
it is not met. Only the user can start `/goal`, so the plugin ships the same kind of hook,
`hooks/goal-lock.cjs`, which the team starts itself by writing a lock file. While the lock
holds, the agent cannot end its turn until every goal is reached. Then it must show the user
the result.

**The lock file:** `.noxa/<slug>/goal-lock.json` (gitignored). Write it with the Write tool, not
Bash: the write stamps this session's id on it, so the lock never holds the user's other
sessions.

```json
{
  "slug": "<slug>",
  "state": "running",
  "attempts": 0,
  "maxAttempts": 5,
  "goals": [
    { "id": "G1", "text": "<the goal, in the user's words>", "status": "not done" }
  ]
}
```

- `status` is `not done`, `done` or `waiting on you` (only the user can unblock it: a key, an
  account, a choice). Set `done` only with evidence: the goal-check video, a passing test, a
  command's output.
- `maxAttempts` is how many extra turns the hook may force (default 5). Each one can be a full
  fix round, so it costs tokens; keep it at 5 unless the user asks for more.

**What the hook does when the agent tries to stop:**
- A goal is still `not done` → the stop is blocked: "keep going", with the open goals named. Fix
  what blocks them, re-check each goal, update the statuses. Never ask the user.
- Every goal is `done` or `waiting on you` → one last block: "show the user the result". Show
  the goal table (each goal, its status, one line on the evidence), then the report.
- `maxAttempts` used up → one last block: stop fixing, report each open goal, what was tried,
  what blocks it, and a ready `/goal` line for the user.
- It never blocks while background agents are still running (their results wake the session),
  and it fails open on any error.

**Who starts it:**

| Run | Goals | Starts | Updates statuses |
|---|---|---|---|
| `/noxa-build`, `/noxa-extend` | `goals.md` from the plan | the orchestrator, when the build lock starts | after each verify round, from Franco's goal table |
| `/noxa-verify` | `goals.md` if present, else the expected-behavior brief as G1 | the orchestrator, after STEP 1 | the same |
| A solo builder (`/jazelei`, `/franco`, `/gemini`) | the user's finish line as G1 (more if they named more) | that agent, before its first edit, when the task has a checkable finish line | that agent, after it checks its own work |

Read-only commands (`/noxadevteam`, `/bryl`, `/omhar`, `/custodio`, `/gab`, `/manny`, `/android`)
never start a lock; they do not edit files. The user
can turn the lock off with `NOXA_GOAL_LOCK=off`, or by setting `"state": "stopped"` in the file.

## `/goal`: keep going until it is done

**Use it when** a job has a clear, checkable finish line and needs more turns than a normal run:
- **A run whose goal lock ran out.** The goal lock gives up after its `maxAttempts`; the final
  report gives a ready line to finish the job.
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

## `/ship` and `/steward`: send the work as a pull request

Built-in Claude Code commands (v2.1.330 or later). **Only the user can start them**, by typing
them; no agent, skill or pipeline can. So the team tells the user when, and gives the exact line.

| | `/ship [effort] [PR] [+bot]` | `/steward [PR]` |
|---|---|---|
| What it does | Commits the work, pushes the branch, opens a pull request, runs `/code-review` (default `high`), fixes the real problems, then watches the pull request: failed checks, merge conflicts, reviewer and bot comments | Only the watch, on an open pull request, with no new review |
| Merges? | Never. The user merges | Never |
| Stop it | `/ship stop`; `/tasks` shows a running watch | the same |

Docs: https://code.claude.com/docs/en/ship-command.md

**When the team offers it:**
- **A run ends GREEN** (`/noxa-build`, `/noxa-extend`, `/noxa-verify`, after the Completion
  Mandate and the final security scan). The pipelines never commit, so `/ship` is the "send it"
  step. The final report ends with the line in a fenced block: `/ship high` for T2 and T3,
  `/ship medium` for T0 and T1. Add `+<bot>` when the repository has a review or lint bot the
  user named.
- **A pull request is already open** and must be watched until it is merged: Gab offers
  `/steward` instead of a `/loop` on the pull request.
- Never on `VETOED`, `KILLED`, `BLOCKED`, or while a goal lock still holds: there is nothing safe
  to send yet.

**What the user needs** (say it in one line when it is missing): GitHub, the GitHub CLI signed in
(`gh auth login`), git 2.38 or later, and **auto mode** for the watch. In bypass-permissions mode
the watch does not start, and in plan mode `/ship` does nothing. Every step counts against the
user's usage. Not in cloud or background sessions.

**Do not** say it is running, and do not commit, push or open the pull request yourself to "help"
it: `/ship` does that, under the user's eyes, with `Esc to cancel` before the commit and the push.
`/ship` commits all uncommitted work, so before offering it, list any file in the working tree that
must stay out of git (handoff notes, private PDFs, secret files) so the user can move it first.

## Rules for all of them

- Only from the main session. Inside a pipeline, the orchestrator shows the proposal. The goal
  lock also works only in the main session: a subagent never writes `goal-lock.json`.
- Plain words, and the exact line to paste or run, every time.
- Name the stop. A goal or loop without a stop condition is not allowed.
- Nothing secret in the line: no keys, tokens or passwords. The line is saved in the session.
