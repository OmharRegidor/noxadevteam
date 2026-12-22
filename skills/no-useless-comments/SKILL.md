---
name: no-useless-comments
description: This skill should be used after code is written and before it is reviewed or shipped, to remove code comments that add nothing - comments that repeat what the code says, narrate the change ("added X", "now uses Y"), leave dead commented-out code, or hide a workaround - and to fix the real problem a workaround comment points to. Keeps comments that carry a reason the code cannot show, licence headers and real constraints, and offers to turn a "do not change" comment into a check. Runs in the Completion Mandate after /simplify, on the run's changed files only. Jazelei and Omhar fix, Franco confirms nothing broke. Adapted from Lauren Tan's pstack (`no-comments`, MIT). Triggers on 'too many comments', 'useless comments', 'clean up comments', 'AI comments', 'remove comments', 'comment slop'.
---

# No Useless Comments

AI-written code is full of comments that repeat the line under them. They cost the reader time
and go stale. A good comment says **why**, never **what**. Every word the user reads follows
`plain-language-brief`; the code-habit rules in `avoid-ai-tells` still apply.

Method from Lauren Tan's pstack (`no-comments`); see `NOTICE.md`.

## 1. Scope

The files the caller names, else this run's changed files (`git diff --stat HEAD` plus new
files). Never the rest of the project: old comments elsewhere are not this run's job.

## 2. Look with fresh eyes

Spawn one subagent that did not write the code (model `opus`), give it the scope and this
section, and have it return one line per comment: `file:line · verdict · reason`.

| Verdict | Comment | Action |
|---|---|---|
| **DELETE** | Repeats the code (`// increment count`), narrates the edit (`// now uses the new API`), labels the obvious (`// constructor`), or is commented-out code | Delete it |
| **FIX CODE** | Explains confusing code that could be clearer (`// x is the user id`) | Rename or reshape the code, then delete the comment |
| **ROOT CAUSE** | Hides a workaround (`// hack: retry because it sometimes fails`, `// TODO remove this guard`) | Fix the cause at the first place it went wrong; if it is outside this run's lanes, keep the comment and list it as open work |
| **ENCODE** | A constraint (`// do not change this order`, `// must match the server enum`) | Keep it, and offer the cheapest check that enforces it (`make-it-impossible`) |
| **KEEP** | Says why (a business rule, a browser bug with a link, a number's source), licence headers, public API docs, `eslint-disable` with a reason | Leave it |

## 3. Act (the lane owners)

1. The main session checks the list: reject any verdict that would change behaviour, touch a
   file outside the scope, or delete a KEEP.
2. DELETE and FIX CODE: the file's owner applies them (Jazelei for screens, Omhar for server).
3. ROOT CAUSE: the owner makes the smallest in-scope fix and removes the workaround.
4. ENCODE: listed under "Needs your call" in `mandate-report.md`, with the check it could become.
5. The Completion Mandate's re-gate proves nothing broke.

## 4. Report

```
## Comments
- Deleted: <n> · code clarified: <n> · workarounds fixed: <n> · kept: <n>
- Could become a check: <comment> -> <proposed check>   (or: none)
- Open: <workaround outside this run, file:line>   (or: none)
```

## Boundaries

- Never delete a licence header, a legal notice, generated-file markers or doc comments on a
  public API.
- Never change behaviour to remove a comment, except a ROOT CAUSE fix the re-gate then checks.
