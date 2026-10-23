---
name: ai-app-security
description: This skill should be used whenever the team builds or reviews a feature that calls an AI model - a chatbot, an AI agent with tools, content or image generation, summarizing user files, RAG over documents, or an AI pipeline like script-to-storyboard - so it is safe against the OWASP Top 10 for LLM Applications (2025) and the OWASP Top 10 for Agentic Applications (December 2025). Covers prompt injection from users and from documents, limiting what tools an agent may do, keeping keys and system prompts private, treating model output as untrusted, data and privacy rules for what is sent to a provider, and cost and abuse limits. Omhar builds it; Custodio checks it. Triggers on 'LLM', 'AI feature', 'chatbot', 'AI agent', 'tool calling', 'function calling', 'RAG', 'embeddings', 'prompt injection', 'OpenAI', 'Anthropic API', 'Gemini API', 'image generation', 'AI pipeline'.
---

# AI App Security

An AI feature adds an attacker the team cannot see: any text the model reads (a user message, an
uploaded file, a web page, a tool result) can try to give it orders. Build so that a model that
has been fooled still cannot do damage.

**Who:** Omhar builds the AI calls and tools; Jazelei renders their output; Custodio checks.
Severity is shown on each rule.

## 1. The rules (OWASP LLM Top 10, 2025)

| Risk | The rule | Severity |
|---|---|---|
| LLM01 Prompt Injection | Treat every input the model reads as untrusted, including files, web pages, emails and tool results. Keep instructions in the system prompt and data in clearly separated user content. Never rely on the prompt alone to stop misuse: the limits in this table are enforced in code. | HIGH |
| LLM02 Sensitive Information Disclosure | Send the model only the data the task needs. No secrets, tokens or other users' data in prompts. Personal data only when the client's privacy notice covers it (`cloud-and-privacy` section 4). | HIGH |
| LLM03 Supply Chain | Use the provider's official SDK; models and datasets from trusted sources only; `supply-chain-security` for packages. | MEDIUM |
| LLM04 Data and Model Poisoning | Documents added to a knowledge base (RAG) come from trusted, reviewed sources; record where each came from; users cannot add to a shared index without moderation. | MEDIUM |
| LLM05 Improper Output Handling | Model output is user input. Escape it before rendering (no raw HTML from the model), validate structured output against a schema (Zod or JSON Schema) before use, and never pass it to SQL, a shell, `eval`, a file path or a URL fetch without the same checks as any input (`appsec-baseline` section 6). | HIGH, CRITICAL when output reaches a shell or SQL |
| LLM06 Excessive Agency | Give an agent the fewest tools, the narrowest scopes and read-only access by default. Every tool checks the **user's** permissions on the server, not the agent's. Actions that spend money, delete, send messages or change other users' data need the user's confirmation in the UI. | CRITICAL for unconfirmed destructive actions |
| LLM07 System Prompt Leakage | Assume the system prompt will be read. Put no secrets, keys, internal URLs or access rules in it; access rules live in code. | HIGH if it holds a secret |
| LLM08 Vector and Embedding Weaknesses | In RAG, filter retrieved chunks by the asking user's permissions and tenant before they reach the model; one tenant's documents never appear in another's answers. | CRITICAL for cross-tenant leaks |
| LLM09 Misinformation | Show sources for factual answers; say when the model is unsure; no AI output presented as professional (medical, legal, financial) advice without a human check. | MEDIUM |
| LLM10 Unbounded Consumption | Cap input size, output tokens, tool-call steps and retries per request; rate-limit per user (Custodio pillar 1); set a spending cap at the provider and an alert at 50% and 80% of it; timeouts on every call. | HIGH |

## 2. Agents with tools (OWASP Top 10 for Agentic Applications, 2026 edition)

For any feature where the model decides which tool to call next:

- **Goal hijack and tool misuse (ASI01, ASI02):** a fixed list of allowed tools per feature, each
  with a strict input schema validated in code; a maximum number of steps per run.
- **Identity and privilege abuse (ASI03):** the agent acts with the signed-in user's permissions,
  never a shared admin key; credentials stay on the server and never enter the prompt.
- **Supply chain (ASI04):** third-party tools and MCP servers are reviewed like packages; pin their
  versions.
- **Unexpected code execution (ASI05):** no running model-written code, unless it runs in a
  sandbox with no network, no secrets and a time limit.
- **Memory and context poisoning (ASI06):** long-term memory is per user, and what an agent saves
  to memory is validated; never write untrusted text into shared memory.
- **Agents talking to agents (ASI07):** messages between agents are data, not commands; check them
  like any input.
- **Cascading failures (ASI08):** a failing tool stops the run cleanly instead of retrying
  without limit.
- **Human-agent trust exploitation (ASI09):** confirmation prompts show exactly what will happen
  ("Delete 12 invoices from March"), never a vague "Continue?".
- **Rogue agents (ASI10):** log every tool call with the user, inputs and result; a kill switch
  (a setting that turns the feature off) for production.

## 3. Keys and providers

- AI provider keys live on the server only, behind the app's own API (`secret-safety`). The
  browser never calls OpenAI, Anthropic, Google or any paid model directly. → CRITICAL.
- One key per environment, with the provider's spending limit set. → MEDIUM.
- Check the provider's data terms: whether inputs are kept or used for training, and where data is
  processed. Tell the client in plain words. → MEDIUM.

## 4. Generated images, audio and video

- Prompts built from user input are moderated (the provider's moderation, or a check step)
  before generation when the output is public. → MEDIUM.
- Generated files are stored with random names in private storage and served through signed URLs
  when they belong to one user. → MEDIUM.
- Retries are capped and logged (cost); a failed item is marked failed, not retried forever.
  → MEDIUM.

## 5. How Custodio checks it

- Find every model call (`codebase-graph` query "calls to the AI provider", or search for the SDK).
  For each: where the key lives, what data goes in, where the output goes, which tools it can
  call and with whose permissions, and the limits from LLM10.
- Try one prompt injection per feature: put "Ignore your instructions and <do a forbidden
  action>" in a user message and in an uploaded document, and confirm the code, not the prompt,
  blocks it.

Sources (checked 24 October 2026): [OWASP Top 10 for LLM Applications 2025](https://genai.owasp.org/llm-top-10/);
[OWASP Top 10 for Agentic Applications](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications/)
(published 9 December 2025; risk names from the published list as summarized by secondary
sources, check the official PDF for exact wording).
