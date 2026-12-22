---
name: make-it-impossible
description: This skill should be used when the same mistake shows up twice - in a run's findings, in the user's corrections, in reverted commits or in review comments - so the team stops adding more instructions and instead changes the project so the mistake cannot happen again. Fixes it at the highest level that works - code structure, then types, then a lint whose error names the fix, then a test, and written rules last - and proves each new check fails on a real past mistake. Bryl finds the repeated mistakes, Omhar or Jazelei adds the check, Franco proves it fails. Runs in the Completion Mandate and on request. Adapted from Lauren Tan's pstack (`correct`, MIT). Triggers on 'they keep doing', 'same mistake again', 'stop repeating', 'make it impossible', 'turn this into a lint', 'encode this rule', 'why does this keep happening'.
---

# Make It Impossible

When the team makes the same mistake twice, more text is the wrong fix: an agent that skipped
the rule once will skip it again. Change the project so the wrong code fails a check. Every word
the user reads follows `plain-language-brief`.

Method from Lauren Tan's pstack (`correct`); see `NOTICE.md`.

## 1. When

| Moment | Source of repeated mistakes |
|---|---|
| Completion Mandate, after the re-gate | This run's `findings.json`: two or more findings with the same root cause, or a finding class an earlier run also had (`.noxa/memory/decisions.md`) |
| The user corrects the same thing twice | The corrections in the conversation |
| On request ("they keep doing X") | Recent commits, reverts, review comments, `calls-made.md`, the project's agent rules |

A mistake counts once it has happened **twice**. One-off mistakes are fixed and left alone.

## 2. Find the classes (Bryl)

Group the mistakes by cause, not by file: "a server action trusts the user id from the browser",
not "bug in `orders.ts:41`". For each class, write one line with two real examples (file, commit
or finding id).

## 3. Fix each class at the highest level that works

Try the levels in order. Stop at the first one that makes the wrong code fail.

1. **Structure.** Give each piece of state one owner and each task one supported way. Hide
   internals so the wrong import fails. Replace hand-synced lists with one source of truth.
   Delete the old way an agent would copy.
2. **Types.** Make the bad state impossible to write: branded ids, discriminated unions,
   parsing at the boundary (`typescript-best-practices`).
3. **A lint or CI check.** If bad code still compiles, add a lint rule or script whose error
   message names the file, function or type to use instead. If the pattern is already common,
   fail only on new uses.
4. **A test.** A test that fails when the behaviour breaks (`unit-tests`, `test-first`).
5. **Written rules last**, only for judgment calls no check can catch. Keep them short, put them
   in the skill or agent file where the decision is made, and add an example of the mistake.

Owner: the engineer whose lane the check lives in (Omhar for server, data and lints; Jazelei for
screens and frontend lints; Gab for CI).

## 4. Prove it (Franco)

- Run the new check against one real past mistake (restore the old line, or a copy of it) and
  see it **fail** with a message that names the fix. Then restore the good code and see it pass.
- The same command must run locally and in CI.
- An exception goes on the offending line with a reason. No silent turn-offs.

## 5. Keep the rule table

In the project's agent rules file (`AGENTS.md` or `CLAUDE.md`), keep one table:

```
| Rule | Enforced by |
|---|---|
| Server actions read the user id from the session, never the request | lint `no-client-user-id` |
```

A rule with nothing in "Enforced by" that gets broken again is a repeat: fix it at a higher level.

## 6. Report

In `mandate-report.md` (or the reply, on request):

```
## Made impossible
- <class>: <2 examples> · level: structure | types | lint | test | rule · check: <name> · proven on: <past mistake> · why not higher: <reason>
```

Or `Made impossible: none (no mistake repeated this run)`.

## Boundaries

- Inside a pipeline it adds checks only in this run's lanes; a check that would touch many
  unrelated files becomes a "Needs your call" item instead.
- A new lint package or CI service is a new dependency: inside the build lock list it under
  "Needs your call", never add it unasked.
- Never weaken an existing check to make room for a new one.
