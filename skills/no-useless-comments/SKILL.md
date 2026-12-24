---
name: no-useless-comments
description: HARD RULE for every agent that writes or edits a code or Markdown file. A comment is allowed only when it links to an external URL. Everything else a comment would say goes into a clearer name, a type, a test or the commit message. Covers code comments, hidden Markdown comments and side notes in instruction files. scripts/scan.py lists every comment that breaks the rule. Runs while building and again in the Completion Mandate. Triggers on 'no comments', 'too many comments', 'few comments', 'useless comments', 'clean up comments', 'remove comments', 'AI comments', 'comment slop', 'trim this skill', 'shorten CLAUDE.md'.
---

# No Useless Comments

**A comment is allowed only when it contains an external URL** that a reader needs: a bug report, a
spec, vendor docs. One line, next to the code it is about:

```ts
// https://bugs.webkit.org/show_bug.cgi?id=<number>
```

Use only a real page you opened. Never add a link to save a comment. `localhost` and private
addresses do not count.

## Where the words go instead

| You want to write | Do this |
|---|---|
| What the code does | Rename or split until it reads that way |
| Why a value is what it is | Name the constant: `MAX_RETRIES_BEFORE_SUPPORT_CALL = 3` |
| "Do not change this" | A type, lint or test that fails (`make-it-impossible`) |
| A workaround | Fix the cause, or link the upstream issue |
| What you changed | The commit message |
| A decision | `.noxa/memory/decisions.md` |
| TODO, or old code | Do it, list it in the report, or delete it |

## Lines a tool reads are not comments

Keep them: `#!`, `eslint-disable`, `@ts-expect-error`, `noqa`, build pragmas, generated-file markers,
licence and copyright headers, and doc comments or docstrings that a tool in this project turns into
docs, types or help text.

## Markdown and instruction files

For `CLAUDE.md`, `AGENTS.md`, skills, rules and READMEs:

- No hidden `<!-- -->` comments and no side notes, history or background.
- State each rule once, in one line. Keep a reason only when the rule is unclear without it.
- Do not explain what a current model already knows.
- Keep every command, path, number, limit and safety rule.

Content people asked for (reports, docs, articles) is not a comment.

## Check

```
python3 <plugin>/skills/no-useless-comments/scripts/scan.py <changed files>
```

1. Scope: this run's changed files. In files you only edited, fix the comments in the parts you
   touched and leave the rest, unless the user asks for a full clean-up.
2. The file's owner fixes each line listed. Never change behaviour to remove a comment, except to
   fix the cause of a workaround.
3. Never edit vendored files (a folder with a `NOTICE.md` or `LICENSE` from someone else).
4. Run the tests again.

Report: `Comments: removed <n> · kept with a URL <n> · workarounds fixed <n> · open <file:line or none>`
