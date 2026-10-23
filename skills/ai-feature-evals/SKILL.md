---
name: ai-feature-evals
description: This skill should be used by Franco whenever a build adds or changes a feature that uses an AI model (a chatbot, an agent with tools, summaries, extraction, classification, generated images or text, RAG, a pipeline like script-to-storyboard), so its quality is tested like any other code - a golden set of 20 to 50 real examples with clear pass/fail rules, deterministic checks (schema, format, tool calls) before judgment-based ones, an AI judge only with a written rubric and spot checks by a person, scores tracked with cost and speed, a gate in CI on every prompt, model or tool change, and checks after launch for drift, using promptfoo or DeepEval, or a plain test file. Omhar builds the feature; Franco owns the evals. Triggers on 'evals', 'test the AI', 'LLM testing', 'prompt testing', 'golden set', 'AI quality', 'promptfoo', 'DeepEval', 'LLM as a judge', 'hallucination', 'the AI got worse', 'model upgrade'.
---

# AI Feature Evals

An AI feature gives different answers to the same input, and a small prompt change can quietly
make it worse. Evals are its tests: a fixed set of real cases, run on every change, with a
number that must not drop.

**Who:** Franco writes and runs the evals; Omhar fixes the feature; Custodio's `ai-app-security`
covers attacks (prompt injection and the rest). Severity: a drop below the plan's pass mark on the
golden set, or any failure on a "must never" case, is **P1**.

## 1. The golden set

- **20 to 50 cases to start**, from real or realistic inputs: typical requests, the hardest ones,
  edge cases (empty, very long, another language, off-topic), and every bug found so far.
- Each case has the input and **what a pass looks like**: an exact value, required facts, required
  fields, forbidden content, or a rubric. Keep them in the repo
  (`evals/<feature>/cases.yaml` or `.jsonl`) and add a case for every bug fixed.
- **"Must never" cases** are their own group: leaking another user's data, inventing prices or
  medical claims, calling a tool without confirmation. One failure fails the run.

## 2. Checks, cheapest and surest first

1. **Deterministic:** the output parses and matches its schema (Zod or JSON Schema), required
   fields are present, lengths and formats are right, the right tool was called with valid
   arguments, a classification equals the expected label. These are plain assertions.
2. **Reference checks:** contains or excludes key facts, similarity to a reference answer.
3. **Judge-based** (tone, helpfulness, faithfulness to sources) only when 1 and 2 cannot decide:
   an AI judge with a written rubric and examples of pass and fail, a different or stronger model
   than the one tested where possible, and a person spot-checking about 10% of judged cases each
   time the rubric changes.
- **RAG:** score retrieval (did the right documents come back) separately from the answer (did it
  use them without inventing anything).
- **Images and media:** deterministic checks first (size, format, count, file names, the scene
  number in the right place); then a vision model with a rubric ("no people or characters in a
  background-only image", "matches the reference style"), spot-checked by a person.

## 3. Running it

- **promptfoo** (`npx promptfoo eval` with a `promptfooconfig.yaml`) or **DeepEval** (pytest-style)
  when the project is happy to add a dev tool (the plan approves it); otherwise a plain test file
  in the project's runner that loads the cases and asserts.
- Run the same case 3 times when output varies, and count a case as passing only if it passes
  every time (or set the pass rule in the plan, e.g. 2 of 3).
- Record for each run: pass rate per group, cost (tokens or currency) and time per case.

## 4. The gate

- The plan sets the pass mark, e.g. "at least 90% of the golden set, 100% of must-never".
- Every change to a prompt, model, model settings, tool definition or retrieval runs the evals
  in CI (or in the verify loop's functional lane). Below the pass mark, or a "must never" failure,
  blocks the change like a failing test.
- A model upgrade is a change: run the evals on the old and new model and compare quality, cost
  and speed before switching. A small quality gain at a much higher cost goes to the user to
  decide.
- Results are kept (`evals/<feature>/results/` gitignored, a summary in the report), so a drop is
  visible against the last run.

## 5. After launch

- With the client's agreement, log inputs and outputs (no personal data beyond what the privacy
  notice covers) and review a sample each week.
- Turn every real failure into a golden-set case.
- Watch cost per request and error rate; alert when either jumps (Gab).

## 6. Report

```
AI evals (<feature>): golden set <n> cases · pass <n%> (mark <n%>) · must-never <n>/<n> ✓
checks: deterministic <n> · judge <n> (spot-checked <n>) · avg cost <x>/case · avg time <s>/case
```

Sources (checked 24 October 2026): [promptfoo](https://www.promptfoo.dev);
[DeepEval](https://deepeval.com); [LLM eval regression suites (MetaCTO)](https://www.metacto.com/blogs/llm-evals-regression-suite-production);
[golden sets (PromptLayer)](https://www.promptlayer.com/glossary/eval-golden-set). Numbers such as
20 to 50 starting cases are common practice from these guides, not a standard.
