---
name: hands-off-build
description: This skill should be used by the orchestrator of /noxa-build and /noxa-extend, and by every agent they dispatch, so the user answers every question before the build starts and is never interrupted after it. Splits a run into the ask window (grill, readiness sweep, plan page, mockup) and the build lock (build, tests, gates, verify loop, finish), where nobody asks the user anything. After the lock, an open question becomes a call the team makes and logs in calls-made.md, shown in the final report. Triggers on 'don't ask me while building', 'work on your own', 'work independently', 'hands-off', 'just show me the result', 'stop interrupting', 'ask everything first'.
---

# Hands-off Build

The user wants to answer everything once, up front, and then see the finished result. So a run
has two halves:

```
 ASK WINDOW (the user answers)                   BUILD LOCK (the user is not asked anything)
 grill · readiness sweep · map (extend) ·    ->  build · unit tests · quality gate ·
 pressure-test STOP · plan page + goals ·        verify loop + goal check on video ·
 fonts and colours · mockup                      completion mandate · final report
```

The line between them is the moment the user approves the mockup (or the plan, when there are no
screens). After it, the next thing the user reads is the final report.

## 1. The ask window: ask everything now

1. **Grill** (`grill-me`), including its **readiness sweep**: the questions a builder would
   otherwise stop and ask halfway through. A question the team does not ask now is a question it
   must answer for itself later, so ask anything that changes what the user will see or pay for.
2. **Goals.** Bryl turns the brief's "Done means" into `.noxa/<slug>/goals.md` (the `goal-check`
   skill). The plan page shows them as "How we'll know it's done". Approving the plan approves the
   goals: they are the finish line the team checks itself against on video.
3. **Builder pre-mortem.** Before Bryl returns the plan, he reads each contract as its builder
   would and lists every question that builder could hit. Each one is either settled by
   `brief.md`, `plan.md` or the codebase, or returned as `NEEDS ANSWER`. The orchestrator asks
   all of them before showing the plan page, up to 4 per `AskUserQuestion`, recommended answer
   first, and adds the answers to `brief.md`'s Decisions table.
4. **Small calls, shown once.** The plan ends with `## Calls we'll make without asking`: the
   small choices the team will make on its own (wording of error messages, the order of form
   fields, sample data for empty screens). The plan page lists them in one line each, so the user
   can object at approval instead of during the build.
5. **Keys and accounts.** Every outside service the plan uses needs its key before the lock.
   The plan page names each key and where it goes (`.env.local`, never in chat). If the user
   does not have one yet, the plan says so and the build uses a clearly named placeholder.
6. **The final security scan** (`final-security-scan`) runs after the final report and asks one
   fixed question about its time and tokens. Say once in the grill that adding "I accept that the
   Claude Security scan may take a long time and use a lot of tokens" to the build command runs
   it inside the build with no question.
7. **Approval starts the lock.** When the user approves the mockup (or the plan, with no
   screens), say one line and start:
   `Building now. I won't ask you anything until it's done. You'll get the result and a list of
   the calls we made.`

**Resume is not a question.** When the user runs `/noxadevteam:noxa-build <slug>` or
`/noxadevteam:noxa-extend <slug>` on an approved plan, typing the slug is the yes. Say
`Building from the plan approved on <date>.` and continue.

## 2. The build lock: no questions

From the first build step to the final report:

- **Nobody calls `AskUserQuestion`.** Not the orchestrator, not a skill, not an agent.
- **`NEEDS ANSWER` becomes a call.** An agent that hits an open question answers it itself, in
  this order, and keeps working:
  1. `brief.md` (the user's words win)
  2. `plan.md`, `goals.md`, the approved mockup
  3. the project's own conventions (`codebase-map.md`, existing code)
  4. the team's standards (`ui-ux-psychology`, `ui-craft`, `secret-safety`)
  5. the option that is safest, simplest, and easiest to change later
  It returns `DECIDED: <question> -> <choice> (<reason>)` in its report. If an agent still
  returns `NEEDS ANSWER`, the orchestrator decides the same way, as Bryl.
- **Log every call** in `.noxa/<slug>/calls-made.md`:

  ```markdown
  # Calls the team made for you: <slug>
  | # | Question | What we chose | Why | To change it |
  |---|---|---|---|---|
  | 1 | Which test runner? | No new runner; tests listed for later | the plan did not approve a new tool | approve Vitest and run /noxa-verify <slug> |
  ```

- **Never add what was not approved.** A new dependency, paid service, data migration,
  deleted data or email to real people that the plan did not approve is not a call the team
  makes. Build without it, mark the goal that needs it as `waiting on you`, and list it in the
  final report.
- **A missing key is not a stop.** Build behind the placeholder, check everything else, and mark
  the goals that need the key as `waiting on you`.
- **A security problem is fixed the safe way, not asked about.** The safe choice is the one the
  user would make. Custodio's veto becomes a P0 the loop fixes (see `verify-and-fix-loop`). Only
  what the team cannot fix safely reaches the user, in the final report.
- **Ending early is allowed; interrupting is not.** `KILLED`, `BLOCKED`, `ESCALATE` and a
  `file-size-guard` or protected-file halt end the run with a report. The run never pauses
  mid-way to wait for an answer.

## 3. The final report

The user reads the result once, so it leads with what they asked for:

1. **The goals**, each `done`, `not done` or `waiting on you`, with one line on what the video
   showed (from `goal-check`).
2. **Calls we made for you**, from `calls-made.md`, 1 line each.
3. **What needs you**, if anything: a key to add, a security choice the team could not make
   safely, a goal still open when the goal lock ran out (with the `/goal` line from
   `goal-and-loop`). While the goal lock holds, the run keeps fixing instead of reporting.
4. Then the rest of the pipeline's report.

Every word follows `plain-language-brief`.
