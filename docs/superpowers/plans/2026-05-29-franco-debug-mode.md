# Franco Debug & Fix Loop Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a symptom-driven "Mode D — Debug & Fix Loop" to Franco so `/franco "<symptom>"` diagnoses a bug's root cause, auto-dispatches Jazelei/Omhar to fix it, and re-verifies via QA — looping up to 3 rounds until resolved.

**Architecture:** A new mode in Franco's persona (`commands/agents/franco.md`), parallel to his existing Mode B (Test Authoring) and Mode C (Runtime verification). The solo `/franco` command (`commands/franco.md`) already has the `Agent` tool and Playwright MCP in its allowed-tools, so Franco-as-orchestrator can spawn Jazelei/Omhar subagents in their existing "Mode C — Fix" and drive the browser. No new command, no new skill.

**Tech Stack:** Markdown persona/command files for a Claude Code plugin. No JS/TS, no build, no test runner — verification is `grep` for expected content + a manual smoke check.

**Reference spec:** `docs/superpowers/specs/2026-05-29-franco-debug-mode-design.md`

---

## File structure

| File | Status | Responsibility |
|------|--------|----------------|
| `commands/agents/franco.md` | Modify | Add "Mode D — Debug & Fix Loop" section (diagnosis loop + owner classification + Agent dispatch protocol + re-verify + output) and one Boundaries line |
| `commands/franco.md` | Modify | Add a debug-branch instruction so the command enters Mode D on symptom input |
| `README.md` | Modify | Note `/franco <symptom>` debugs-and-fixes in a capped loop |
| `.claude-plugin/plugin.json` | Modify | Bump version `1.2.0` → `1.3.0` |

---

## Task 1: Add "Mode D — Debug & Fix Loop" to Franco's persona

**Files:**
- Modify: `commands/agents/franco.md`

- [ ] **Step 1: Read the file to confirm structure**

Read `commands/agents/franco.md`. Confirm it has these sections in order: intro, Traits, Behavioral Mindset, Focus Areas, Key Actions, Outputs (the QA Review block), `### Mode B — Test Authoring`, `### Mode C — Runtime verification`, `## Boundaries`, `## Deliverables`. You will insert Mode D AFTER Mode C and BEFORE `## Boundaries`.

- [ ] **Step 2: Insert the Mode D section**

Using the Edit tool, insert the following block immediately BEFORE the `## Boundaries` heading (so it sits right after the Mode C section ends). The block to insert:

````
### Mode D — Debug & Fix Loop (invoked by `/franco <symptom>`)

When the user gives you a **symptom** instead of a file or review request — e.g. "the Save
button does nothing", "the modal renders behind the overlay", "login 500s in prod", "X is
broken" — you run a closed debug-and-fix loop. You diagnose the root cause, dispatch the
owning specialist to fix it, and re-verify with your own QA — looping up to **3 rounds**
until the symptom is gone or you escalate. You orchestrate the fix; you do not edit app code yourself.

**Mode selection:**
- Symptom / bug description → this mode (Debug & Fix).
- A file path or explicit "review" request → your QA Review mode (the default Outputs block).
- Ambiguous → ask ONE question: "Do you want me to review this code, or debug a specific
  bug? If debugging, what's the symptom and how do I reproduce it?"

**The loop — run rounds 1..3. Each round = DIAGNOSE → CLASSIFY → DISPATCH → RE-VERIFY:**

**① DIAGNOSE**
- Reproduce the symptom. For UI/runtime bugs, drive the app with Playwright MCP
  (`mcp__plugin_playwright_playwright__*`): `browser_navigate` to the route, drive the
  interaction (`browser_click` / `browser_fill_form` / `browser_type`), and capture the broken
  state with `browser_take_screenshot` + `browser_console_messages` + `browser_network_requests`.
- If you cannot start the app (no dev server, missing env), fall back to static diagnosis
  (read the code, reason about the cause) and note that live reproduction was unavailable.
- If you cannot reproduce at all, STOP and ask the user for exact repro steps.
- List candidate root causes ranked by likelihood; rule each in/out with evidence.
- On round 2+, incorporate the evidence from the previous failed fix.
- Conclude with a CONFIRMED root cause + `file:line` — never a guess.

**② CLASSIFY OWNER**
- UI / visual / interaction / render cause → Jazelei.
- data / API / server / business-logic cause → Omhar.
- Mixed → both (dispatch in parallel, in a single message).

**③ DISPATCH FIXER (via the Agent tool)**
~~~
Agent({
  description: "<Jazelei|Omhar> fixing <short symptom>",
  model: "<opus for Jazelei | sonnet for Omhar>",
  prompt: "<read commands/agents/<jazelei|omhar>.md and follow it>

           You are invoked in MODE C — FIX for a Franco debug session.

           Symptom:       <the reported symptom>
           Root cause:    <confirmed cause + file:line>
           Evidence:      <screenshot path / console / network excerpt>
           Suggested fix: <specific change at file:line>

           Apply a minimal, targeted fix only. No scope creep. Re-run
           Skill('dead-code-detector') + Skill('file-size-guard') on touched files.
           Return: what you changed (file:line) + why it resolves the symptom."
})
~~~

**④ RE-VERIFY (your QA)**
- Re-reproduce the original symptom with the same steps as ①.
- Symptom GONE → exit RESOLVED; write the report.
- Still broken → feed the new observed state into ① and start the next round.

**Cap:** after 3 rounds still broken → exit ESCALATE with per-round history. Never loop past 3.

**Output:**
~~~
## Franco's Debug & Fix Report

**Symptom:** <what the user reported>
**Verdict:** RESOLVED ✓ | ESCALATE ⚠ | CANNOT REPRODUCE ✗
**Rounds used:** <n>/3

### Root cause (confirmed)
<the cause, file:line, with the evidence that confirmed it>

### Fixes applied
- Round <n> by <Jazelei|Omhar>: <what changed at file:line and why it addresses the cause>

### Verification
**Symptom gone:** yes (re-reproduced — now works) | no
<screenshot / console / network evidence of the fixed state>

### If ESCALATE
<per-round history: each round's diagnosis + the fix attempted + why it didn't resolve>

### If CANNOT REPRODUCE
<what you tried + the exact repro info you need from the user>
~~~
````

When inserting, do NOT include the outer four-backtick fence — the section starts with `### Mode D — Debug & Fix Loop` and ends with the closing `~~~` of the output template.

- [ ] **Step 3: Add the Boundaries line**

In `commands/agents/franco.md`, find the `## Boundaries` → `**Will do:**` list. Add this as a new bullet at the END of the "Will do" list (the last bullet before the `**Will NOT do:**` line):

```
- Debug a reported symptom (Mode D): reproduce it, confirm root cause, dispatch the owning specialist (Jazelei/Omhar) to fix it, and re-verify — looping up to 3 rounds until QA passes. You orchestrate the fix; you do not write the fix yourself.
```

Do NOT modify the `**Will NOT do:**` list — Franco still does not write component/backend code; Mode D dispatches the specialist who does.

- [ ] **Step 4: Verify**

Run grep checks:
- `grep -n "Mode D — Debug & Fix Loop" commands/agents/franco.md` — expect 1 match (the section heading)
- `grep -c "^### Mode " commands/agents/franco.md` — expect 3 (Mode B, Mode C, Mode D)
- `grep -n "MODE C — FIX" commands/agents/franco.md` — expect 1 match (in the dispatch prompt)
- `grep -n "Rounds used:" commands/agents/franco.md` — expect 1 match (output template)
- `grep -n "CANNOT REPRODUCE" commands/agents/franco.md` — expect at least 2 matches (verdict line + section)
- `grep -n "Debug a reported symptom" commands/agents/franco.md` — expect 1 match (Boundaries)
- `grep -c "browser_navigate" commands/agents/franco.md` — expect at least 2 (Mode C already has it + Mode D adds it)

If any fail, fix and re-verify before committing.

- [ ] **Step 5: Confirm Boundaries "Will NOT do" untouched**

Run: `grep -n "Review backend logic\|Review frontend component architecture" commands/agents/franco.md`
Expect: the existing "Will NOT do" bullets still present, unmodified.

- [ ] **Step 6: Commit**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add commands/agents/franco.md
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Add Mode D debug-and-fix loop to Franco persona"
```

---

## Task 2: Wire the `/franco` command to enter Mode D on symptom input

**Files:**
- Modify: `commands/franco.md`

- [ ] **Step 1: Read the current command file**

Read `commands/franco.md`. Confirm it currently ends with this line (line 14):

```
Read @agents/franco.md for your full instructions. Apply those instructions to review the target. Keep your response concise and actionable — only flag real issues.
```

And confirm the frontmatter `allowed-tools` already includes `Agent`, `Edit`, `Write`, and `mcp__plugin_playwright_playwright__*` (it does — no frontmatter change is needed).

- [ ] **Step 2: Append the debug-branch instruction**

Using the Edit tool, replace the final line:

**old_string:**
```
Read @agents/franco.md for your full instructions. Apply those instructions to review the target. Keep your response concise and actionable — only flag real issues.
```

**new_string:**
```
Read @agents/franco.md for your full instructions. Apply those instructions to review the target. Keep your response concise and actionable — only flag real issues.

If `$ARGUMENTS` describes a **symptom or bug** (e.g. "the Save button does nothing", "X is broken", "login 500s in prod") rather than a file path or a review request, run **Mode D — Debug & Fix Loop** from your persona instead of a review: diagnose the root cause, dispatch Jazelei (UI) or Omhar (backend) to fix it via the Agent tool, then re-verify with your QA — looping up to 3 rounds until the symptom is resolved or you escalate with the per-round history. If the intent is ambiguous, ask once whether the user wants a review or a debug.
```

- [ ] **Step 3: Verify**

Run grep checks:
- `grep -n "Mode D — Debug & Fix Loop" commands/franco.md` — expect 1 match
- `grep -n "symptom or bug" commands/franco.md` — expect 1 match
- `grep -n "Agent tool" commands/franco.md` — expect 1 match
- `grep -n "allowed-tools: Agent" commands/franco.md` — expect 1 match (frontmatter unchanged, Agent present)

- [ ] **Step 4: Commit**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add commands/franco.md
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Route /franco to Mode D debug loop on symptom input"
```

---

## Task 3: Update README and bump plugin version to 1.3.0

**Files:**
- Modify: `README.md`
- Modify: `.claude-plugin/plugin.json`

- [ ] **Step 1: Read the solo-review section of the README**

Read `README.md` around the `### Solo review (any single specialist)` heading (near line 103). Confirm it contains a fenced block of example solo commands ending with a paragraph like "Each solo command runs just that specialist against the target and reports findings concisely."

- [ ] **Step 2: Add the Franco debug note after the solo-review paragraph**

Find this exact paragraph (the closing line of the Solo review section, around line 117):

```
Each solo command runs just that specialist against the target and reports findings concisely.
```

Using the Edit tool, replace it with:

```
Each solo command runs just that specialist against the target and reports findings concisely.

**Franco also debugs.** Give `/franco` a *symptom* instead of a file — e.g. `/franco "the Save button does nothing"` — and he runs a **Debug & Fix Loop**: diagnose the root cause (reproducing UI bugs with Playwright), auto-dispatch Jazelei (UI) or Omhar (backend) to apply the fix, then re-verify with his QA. The loop repeats up to 3 rounds and stops when his QA confirms the symptom is gone (or escalates with a per-round history). `/franco <file>` still runs a standard QA review.
```

- [ ] **Step 3: Bump the version in plugin.json**

In `.claude-plugin/plugin.json`, find:

```
  "version": "1.2.0",
```

Replace with:

```
  "version": "1.3.0",
```

- [ ] **Step 4: Verify**

Run grep checks:
- `grep -n "Franco also debugs" README.md` — expect 1 match
- `grep -n "Debug & Fix Loop" README.md` — expect 1 match
- `grep -n "\"version\": \"1.3.0\"" .claude-plugin/plugin.json` — expect 1 match
- `grep -n "\"version\": \"1.2.0\"" .claude-plugin/plugin.json` — expect 0 matches

- [ ] **Step 5: Commit both files together (one release unit)**

```
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" add README.md .claude-plugin/plugin.json
git -C "C:/Users/regid/Desktop/noxadevteam-plugin" commit -m "Document Franco debug loop in README and bump plugin to 1.3.0"
```

---

## Task 4: Smoke check (manual, user-driven)

**Files:**
- None changed — verification only.

Mode D is invoked through the existing `/franco` command, so the smoke check verifies the mode-selection and the auto-dispatch behavior end-to-end.

- [ ] **Step 1: Update the plugin / restart Claude Code**

In Claude Code: `/plugin` → Installed → noxadevteam → Update now. Confirm version reads `1.3.0`. If it doesn't roll over, fully exit Claude Code and reopen (persona files are re-read at session start).

- [ ] **Step 2: Verify review mode still works (no regression)**

In a project with React code, run:
```
/franco src/<some-component>.tsx
```
Expected: Franco runs his standard QA Review (the "Franco's QA Review" output with Missing Test Coverage / Edge Cases / etc.). He should NOT enter debug mode for a file path.

- [ ] **Step 3: Verify debug mode triggers on a symptom**

In a project with a reproducible bug (or introduce a small one — e.g. a button whose onClick handler is commented out), run:
```
/franco "the <X> button does nothing when clicked"
```
Expected:
- Franco enters Mode D (output is "Franco's Debug & Fix Report", not "Franco's QA Review").
- He attempts to reproduce (Playwright if a dev server is available; static reasoning + a note if not).
- He states a confirmed root cause with file:line.

- [ ] **Step 4: Verify auto-dispatch and re-verify**

Continuing from Step 3, expect:
- Franco dispatches Jazelei (for a UI bug) or Omhar (for a backend bug) — you should see a subagent spawn.
- The fix is applied to the working tree.
- Franco re-verifies and reports `Verdict: RESOLVED ✓` (ideal), or `ESCALATE ⚠` if it couldn't be fixed in 3 rounds.

If Franco diagnoses but does NOT dispatch a fixer, re-check Task 1 Step 2 (the dispatch protocol) and Task 2 (the command-level debug branch).

- [ ] **Step 5: Verify the ambiguity fallback**

Run a deliberately ambiguous invocation:
```
/franco the checkout flow
```
Expected: Franco asks one disambiguating question ("review or debug?") rather than guessing — OR makes a reasonable default and states which mode he chose. Either is acceptable; a silent wrong guess is not.

- [ ] **Step 6: Document the smoke-check outcome**

Note in chat (no file needed):
- Did `/franco <file>` still do a QA review? Y/N
- Did `/franco "<symptom>"` enter Debug mode and produce a confirmed root cause? Y/N
- Did it auto-dispatch a fixer and re-verify? Y/N
- Any unexpected behavior?

If all pass, Mode D is live. If the dispatch step didn't fire, the most likely gap is the Agent-dispatch protocol wording in Task 1 Step 2 or the command branch in Task 2 — patch the specific gap rather than rewriting the mode.
