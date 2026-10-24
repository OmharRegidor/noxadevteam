---
name: ai-interface-design
description: This skill should be used by Gemini and Jazelei whenever a screen lets users work with an AI feature - a chat or assistant, AI-generated text, images or storyboards, AI search with answers, agents that take actions, or AI suggestions inside a form - so people understand what the AI is doing, trust it the right amount and stay in control - clear entry points and examples, streaming output, honest progress for slow work, showing sources and confidence, editing, retrying and comparing outputs, confirming actions before they happen, undo, feedback buttons, errors and limits explained, and privacy made visible. Works with ai-app-security (safety) and ai-feature-evals (quality). Triggers on 'AI chat', 'chatbot UI', 'assistant UI', 'AI feature design', 'AI generation screen', 'prompt box', 'streaming response', 'AI loading state', 'show sources', 'AI agent UI', 'human in the loop', 'regenerate', 'AI feedback', 'AI onboarding'.
---

# AI Interface Design

AI output is uncertain and sometimes slow. A good AI screen tells the user what is happening, lets
them check and fix the result, and never lets the AI act without their say.

**Who:** Gemini designs; Jazelei builds; Omhar provides streaming, job status and sources;
`ai-app-security` sets the safety rules; `ai-feature-evals` measures quality. Severity: an AI action
that spends money, sends messages or deletes data without the user confirming is **P0**; no way to
stop, retry or edit a result is P1.

## 1. Getting started

- Say what the AI can do here in one line, with 2 to 4 example prompts or one-tap starters drawn
  from real tasks ("Write a storyboard from my script").
- Put the AI where the task is (a "Draft with AI" button in the editor), not only in a separate
  chat.
- Ask only for what the AI needs; prefill from context (the open document, the selected item).

## 2. While it works

- **Stream text** as it is generated so the user sees progress within a second; show a stop button
  during generation.
- **Slow jobs** (images, video, long documents, batches): an honest progress indicator with steps
  ("Scene 3 of 8: generating background"), and let the user leave and come back (a job, with a
  notification when done, `backend-latency` section 4).
- Never fake "thinking" delays; never block the whole screen if the user can keep working.

## 3. Showing results

- Make AI content recognizable (a small label or icon) wherever it could be mistaken for a
  person's or verified data.
- **Sources:** for factual answers, show the sources used, linked, close to the claims; say when
  the AI is unsure or found nothing ("I couldn't find this in your documents").
- Structured results (lists, tables, scenes) are shown as real UI elements the user can edit, not
  a wall of text.
- Long outputs are scannable: headings, short paragraphs, and the answer first.

## 4. Staying in control

- **Edit** any result directly; **retry** or **regenerate** one part (one scene, one paragraph)
  without redoing everything; keep earlier versions to compare or restore.
- **Actions by AI** (send an email, create bookings, change settings, spend credits) show exactly
  what will happen and wait for the user's confirmation ("Create 12 bookings for March. Confirm");
  offer undo after (`ai-app-security` LLM06).
- Let users correct the AI's understanding (change the inputs or settings) instead of only
  rephrasing the prompt.

## 5. Errors, limits and cost

- Explain failures in plain words with the next step ("The image service is busy. We'll retry in
  a minute, or you can try again now"); failed items in a batch are marked and can be retried one by
  one.
- Show usage limits and costs before they are hit ("4 of 20 generations left this month").
- When the AI refuses or cannot help, say why in plain words and suggest what it can do.

## 6. Feedback and privacy

- Thumbs up and down (optional comment) on results; use them as golden-set cases
  (`ai-feature-evals` section 5).
- Say what data is sent to the AI provider and whether it is kept, in one line near the input and in
  the privacy notice (`cloud-and-privacy` section 4); let users delete their conversations.

## 7. Chat specifically

- Input stays reachable on phones (keyboard-safe area); multi-line input with Enter to send and
  Shift+Enter for a new line on desktop; drafts kept if the user leaves.
- Messages distinguish user and AI clearly; long conversations keep context visible (the document
  or item being discussed); a clear "New chat".
- Copy, share and continue actions on each answer.

## 8. Check

- The main AI task tested with Franco's simplicity walk, including a slow response, a failure, a
  stop and an edit.
- Report: `AI UI: streaming ✓ · stop ✓ · sources ✓/n/a · edit/retry per part ✓ · actions confirmed ✓
  · limits shown ✓ · feedback ✓ · privacy note ✓`.

Sources (checked 24 October 2026): [NN/g: AI and UX articles](https://www.nngroup.com/topic/ai/);
[Google People + AI Guidebook](https://pair.withgoogle.com/guidebook/);
[Microsoft Guidelines for Human-AI Interaction](https://www.microsoft.com/en-us/research/project/guidelines-for-human-ai-interaction/).
