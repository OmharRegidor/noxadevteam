---
name: contract-authoring
description: Turn Bryl's plan into one contract per builder with EXCLUSIVE file ownership — owned-file globs that must be disjoint across agents — plus types/signatures, a verifiable DONE-WHEN checklist, DO-NOT guardrails, and a REPORT format. Writes a "## Per-agent contracts" section into .noxa/<slug>/plan.md so parallel builders never collide. Used by Bryl in the Plan step for tiers >= T1.
---

# Contract Authoring

Parallel builders are only safe when no two of them can touch the same file. This skill turns the
plan's file-by-file task list into a contract per builder, with disjoint ownership and a clear
definition of done.

## Inputs
- `.noxa/<slug>/plan.md` (the file-by-file task list + component/backend breakdown).
- The tier's builder list (from `.noxa/<slug>/inputs/triage.md`).
- `.noxa/memory/codebase-map.md` "Protected files" (never owned by anyone).

## Procedure
1. Group every planned file under exactly one builder by domain (frontend → Jazelei, backend →
   Omhar, etc.).
2. If a file is needed by two builders (e.g. a shared type), assign it to ONE owner and record the
   interface the other consumes under **Types & signatures**.
3. **Verify disjointness:** the union of `Owns` globs across contracts must not overlap. If they do,
   reassign until disjoint. This is a hard requirement — never finish with overlapping ownership.
4. Write one contract per builder into a `## Per-agent contracts` section of `plan.md`.
5. **Tests first (TDD, `test-first`).** When `plan.md` has a `## Tests first` section that is not
   `N/A`, add a contract for Franco that owns every test file it names. Each builder's DONE-WHEN
   starts with "every Tests first line it owns passes", and its DO-NOT includes "never edit, skip
   or delete a test file". Test files stay disjoint from the builders' `Owns` sets.

## Contract format (one per builder)
~~~
### Contract: <Agent> (<domain>)
- Owns (exclusive): <glob/path list>
- Types & signatures: <interfaces/props/route shapes this agent implements>
- DONE-WHEN: <verifiable checklist from the plan's test scenarios + breakdown>
- DO-NOT: <other domains, protected files, shared tokens, scope creep>
- REPORT: files written · which DONE-WHEN items pass · any deviations
~~~

## Boundaries
- Ownership globs MUST be disjoint; a file owned by two agents is a defect to fix before finishing.
- Never assign a "Protected file" (from the codebase map) to any builder.
- Contracts describe ownership and done-ness; they do not write code.
- For a single-builder run, still emit the one contract — DONE-WHEN/DO-NOT/REPORT still apply and
  disjointness is trivially satisfied.
