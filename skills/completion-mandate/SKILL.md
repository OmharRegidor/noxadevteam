---
name: completion-mandate
description: The blocking finish for Noxa's Dev Team. After Wave 2 returns GREEN, runs five steps — /simplify, /code-review, code-reuse-auditor, dead-code-detector, then re-runs the 9-Gate to prove nothing broke, and finally Diwa logs the run's key learning. Auto-applies mechanical cleanups; surfaces ambiguous review items. The team is not done until this completes. Invoked by /noxa-build, /noxa-extend, /noxa-verify after a GREEN Wave 2.
---

# Completion Mandate (blocking finish)

The team is **not done until the mandate finishes.** After Wave 2 is GREEN, this step cleans the
work, proves the cleanup didn't break anything, and records what was learned — then the run may ship.

## When to invoke

- `/noxa-build` STEP 4.5, `/noxa-extend` STEP 6.5, `/noxa-verify` — **only when the Wave 2 verdict is
  GREEN.** Skip entirely on VETOED / KILLED / ESCALATE / BLOCKED (there's nothing to finish cleanly).
- Tier **T1+** only. T0 skips the mandate.

## Inputs the caller must provide

- `slug`, `target` (the run's changed files), `cap` (gate re-run cap, default 3).

## The five steps (in order)

Apply mechanical cleanups, prove they're safe, then record the learning.

1. **`/simplify`** — run the `/simplify` skill over the run's changed files. It applies
   reuse / simplification / efficiency / altitude cleanups (quality only; it does not hunt bugs).
2. **`/code-review`** — run the `/code-review` skill over the changed files for correctness.
   **Apply** clear, unambiguous fixes. **Surface** (do not silently apply) anything ambiguous or
   behavior-changing — list it in `mandate-report.md` under "Needs your call."
3. **`Skill("code-reuse-auditor")`** — flag any new code that duplicates an existing artifact;
   consolidate the obvious duplications, list the rest.
4. **`Skill("dead-code-detector")`** — remove unused exports / imports / params / dead blocks the
   run introduced.
4b. **`Skill("no-useless-comments")`** — delete comments that only repeat the code, clarify the
   code they excuse, fix the workaround a comment hides (in this run's lanes), and list
   constraint comments that could become checks.
5. **Re-run the gate** — invoke `Skill("nine-gate-quality")` (`slug`, `target`, `cap`) to prove the
   cleanups (steps 1–4) didn't break anything. If a cleanup broke a gate: prefer to **fix** it (the
   gate's own fix loop handles owner dispatch); if a specific cleanup can't be made safe within the
   gate's cap, **revert that one cleanup** and note it — never ship a broken simplify. Exit clean.
5b. **`Skill("make-it-impossible")`** — if this run's `findings.json` has two or more findings with
   the same root cause, or a finding class an earlier run also had, fix that class at the highest
   level that works (structure, types, lint, test, rule last) and prove the check fails on the real
   mistake. Re-run the gate if it added a check. None repeated: one line, `none`.
6. **Diwa vault-learning** — invoke `Skill("knowledge-vault")` with `mode=log` to record the run's
   **key learning** (one durable note in `Learnings/Dev/`). **Graceful no-op** if no Obsidian vault is
   configured — the mandate still completes.

## Termination

- **COMPLETE** — cleanups applied (or safely reverted), the re-run gate is PASS, learning logged (or
  no-op). Write `mandate-report.md`, return `COMPLETE`. The run may proceed to Persistence + ship.
- **BLOCKED** — a cleanup could not be made safe and could not be reverted without losing required
  work (rare). Write `mandate-report.md` with the blocker, return `BLOCKED`.

## `mandate-report.md` template

```markdown
# Completion Mandate — <slug>
**Verdict:** COMPLETE ✓ | BLOCKED ✗

## Cleanups applied
- /simplify: <files touched — what was simplified>
- /code-review: <clear fixes applied>
- code-reuse-auditor: <duplications consolidated>
- dead-code-detector: <unused code removed>
- no-useless-comments: <deleted / clarified / workarounds fixed / kept>

## Made impossible
- <class> · level · check · proven on <past mistake>   (or: "none")

## Re-gate result
- 9-Gate after cleanup: PASS  (or: reverted <cleanup> because it broke <gate>)

## Needs your call (surfaced, not applied)
- <ambiguous / behavior-changing code-review finding> — <file:line> — <why it needs a human>
- (or: "None.")

## Learning logged
- Diwa → Learnings/Dev/: "<the run's key learning>"  (or: "No vault configured — skipped.")
```

## Reminders

- Runs **only on a GREEN Wave 2**. It is the last quality step before ship.
- Edits the working tree; never commits — the calling command owns commits.
- Never ship a cleanup that breaks a gate — fix or revert.
- Auto-apply mechanical cleanups; surface judgment calls. Don't silently rewrite behavior.
