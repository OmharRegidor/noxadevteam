# Team Architecture Roadmap — Contract-Driven, Wave-Based Delivery

**Status:** Design approved (decomposition + agent mapping locked). North-star doc.
**Date:** 2026-06-09
**Source:** Mentor architecture (senior software engineer) — *Plan → Contract → Parallel Execute*.

This is the north star for evolving Noxa's Dev Team from its current pipeline into a
full contract-driven, wave-based delivery team. It records the architecture, maps every
existing agent onto it, lists the gaps, and decomposes the work into four buildable phases.
Each phase gets its own spec → plan → implementation cycle. **Phase 1 (Diwa) is specced
separately and built first** (`2026-06-09-diwa-knowledge-keeper-design.md`).

---

## 1. The architecture

A feature request flows through eight stages. The load-bearing idea is the **contract**:
before any parallel work begins, the orchestrator assigns each agent a contract with
**exclusive file ownership** — no two agents ever touch the same file — plus a verifiable
DONE-WHEN, DO-NOT guardrails, and a structured REPORT. That discipline is what makes true
parallelism safe.

```
USER REQUEST
  → STEP 1  TRIAGE      — score + tier (T0 solo · T1 pair · T2 squad · T3 full)
  → STEP 2  CONTRACT    — per-agent exclusive ownership, DONE-WHEN, DO-NOT, REPORT
  → STEP 3  ORCHESTRATE — parallel waves:
       WAVE 0  research + specification (explore · architect · PRD · diagram · vault read)
       WAVE 1  build (api · ui · tests · docs · ci — exclusive owners)
               └─ 9-GATE QUALITY CHECK  (fmt · lint · tsc · unit · intg · build · e2e · security · review)
                  FAIL → orchestrator dispatches the owning agent to fix
       WAVE 2  independent review (parallel; security may VETO/KILL)
  → STEP 4  COMPLETION MANDATE (BLOCKING) — simplify · code-review · reuse-audit · dead-code · vault-learning
  → SHIP
  → PERSISTENCE — decisions→ADR · sessions→log · learnings→Obsidian(Diwa)
```

**Locked decisions**
- **Bryl keeps his name** and plays the orchestrator ("Marcus" in the mentor's diagram = Bryl).
  No second orchestrator persona is introduced.
- **Diwa** is the only new persona — the Obsidian knowledge keeper (the mentor's "Elena vault").
  Diwa has **two modes: `log` (write/append) and `recall` (read)**.
- Diwa write rule: **new topic → new note; topic already known → append to the related note**
  (no duplicates). Notes live in `Learnings/Dev/` vs `Learnings/Life/` + topic tags. Light polish.

---

## 2. How you use it — command surface

The architecture is the **engine inside the commands you already run** — not a new command to
learn. The four existing commands stay the same; their internals are upgraded. The only new
commands are Diwa's `/log` and `/recall`.

**Design decision:** keep the same four commands and upgrade their internals — **no new build
command**. (Alternative considered and rejected: a separate `/noxa-ship` for the formal
pipeline, which would fragment the command surface.)

Which stages each command runs:

| Stage | `/noxa-build` | `/noxa-extend` | `/noxa-verify` | `/noxadevteam` |
|---|:--:|:--:|:--:|:--:|
| 1 · Triage | ✅ | ✅ | light | — |
| 2 · Contract | ✅ | ✅ | fix-contracts | — |
| Wave 0 · Spec | ✅ | ✅ (map-first) | — | — |
| Wave 1 · Build | ✅ | ✅ (strict reuse) | — | — |
| 9-Gate | ✅ | ✅ | ✅ | — |
| Wave 2 · Review | ✅ | ✅ | ✅ | ✅ **(this command *is* Wave 2)** |
| 4 · Completion Mandate | ✅ | ✅ | ✅ | — |
| Persistence | ✅ | ✅ | optional | — |

In plain terms:
- **`/noxa-build "X"`** — full pipeline, greenfield.
- **`/noxa-extend "X"`** — full pipeline, brownfield (maps existing code first, strict reuse, regression sweep).
- **`/noxa-verify`** — back half only: 9-gate + Wave 2 review + mandate; no build.
- **`/noxadevteam`** — standalone **Wave 2** (parallel independent review), read-only.
- **`/bryl`, `/omhar`, …** — solo specialist commands, unchanged.
- **`/log`, `/recall`** — new (Diwa); Diwa also runs inside the pipeline (Wave 0 recall, mandate log).

**Triage right-sizes the team (T0–T3)** so one command scales to the work — the user never
picks the tier, Step 1 does:
- **T0 · solo** — copy tweak / single-prop change → one agent, no waves.
- **T1 · pair** — small feature → ~2 builders + gates.
- **T2 · squad** — real feature, or anything touching auth/payments/infra (Custodio's risk override forces T2+) → ~3 builders + review.
- **T3 · full** — big or cross-cutting → the full wave machine.

---

## 3. Agent mapping — View A (duty roster by stage)

| Stage | On duty | Post & skill |
|---|---|---|
| **1 · Triage** | **Bryl** (lead) · **Custodio** · **Diwa** | Bryl scores `files+domains+keywords+flags` → tier T0–T3. Custodio applies the **risk override** (auth/payments/infra → T2+). Diwa does the **vault read** (recall related past learnings). Skills: `predict-pressure-test`, new `triage-tiers` |
| **2 · Contract** | **Bryl** | One contract per agent: types/signatures, **exclusive file ownership**, DONE-WHEN, DO-NOT, REPORT fences. Skill: new `contract-authoring` |
| **Wave 0 · Spec** | **Manny** · **Omhar** · **Gemini** · **Diwa** · *(Bryl/Omhar explore)* | Manny → **PRD** (spec-driven). Omhar → **architecture + API design + system/flow diagram**. Gemini → **UX spec + UI-flow diagram**. Diwa → **vault recall** feeds the spec. "clean write" = `code-reuse-auditor` pre-plan. Skills: new `write-prd`, new `diagram`, `system-design-patterns` |
| **Wave 1 · Build** (exclusive owners) | **Omhar** · **Jazelei** · **Gemini** · **Franco** · **Gab** · **Android** · **Manny** | Omhar = API/backend/data · Jazelei = frontend/UI · Gemini = visual quality · **Franco = tests (every change tested)** · Gab = infra/cloud/CI · Android = mobile (if RN) · Manny = docs. Skills: `frontend-design`, `react-performance`, `playwright-e2e`, `code-reuse-auditor` |
| **9-Gate** | **Bryl** runs · **Franco** · **Gab** · **Custodio** | 1 fmt · 2 lint · 3 tsc · 4 unit · 5 intg · 6 build · **7 e2e** (Franco) · **8 security** (Custodio) · **9 review** + a **`/simplify` gate**. FAIL → Bryl dispatches the owner to fix. Skill: new `nine-gate-quality` (extends `verify-and-fix-loop`) |
| **Wave 2 · Review** (parallel, independent) | **Bryl** · **Omhar** · **Jazelei** · **Gemini** · **Franco** · **Custodio** · **Gab** | scope=Bryl · backend/API/architect=Omhar · frontend=Jazelei · UX/visual=Gemini · QA=Franco · **security=Custodio (VETO + KILL)** · infra=Gab. Veto → Bryl decides. |
| **4 · Completion Mandate** (BLOCKS "done") | **Bryl** owns · **Diwa** | 1 `/simplify` · 2 `/code-review` · 3 `code-reuse-auditor` · 4 `dead-code-detector` · 5 **Diwa vault-learning**. Runs down to single-file fix; team is **not done until the mandate finishes**. Skill: new `completion-mandate` |
| **Persistence** | **Bryl** · **Diwa** | decisions → **ADR** (`.noxa/memory/decisions.md` + Obsidian) · sessions → **session log** · learnings → **Diwa → Obsidian tags** |

## 4. Agent mapping — View B (depth chart by agent)

| Agent | Role(s) in the architecture | Skill-set (\* = new) |
|---|---|---|
| **Bryl** *(orchestrator)* | Triage+tiering → Contracts → dispatch → 9-gate FAIL routing → veto decision → Mandate owner → ship + ADR | `triage-tiers`\*, `contract-authoring`\*, `predict-pressure-test`, `system-design-patterns`, `noxa-memory`, `nine-gate-quality`\*, `completion-mandate`\* |
| **Manny** | Wave 0 **PRD author** · domains input to triage · Wave 1 **docs owner** · Wave 2 scope | `write-prd`\*, SLC-Complete |
| **Omhar** | Wave 0 **architecture + API design + diagram** · Wave 1 **API/backend/data owner** · Wave 2 backend/API/architect | `system-design-patterns`, `diagram`\*, `code-reuse-auditor`, `dead-code-detector`, `file-size-guard` |
| **Jazelei** | Wave 1 **frontend/UI owner** · Wave 2 frontend | `frontend-design`, `react-best-practices`, `react-performance`, `typescript-best-practices` |
| **Gemini** | Wave 0 **UX spec + UI-flow diagram** · Wave 1 visual quality · Wave 2 UX/visual + runtime visual (Playwright) | UX directive, `frontend-design` |
| **Franco** | Wave 1 **tests owner (every change tested)** · 9-gate unit/intg/**e2e** · Wave 2 QA + runtime functional | `playwright-e2e`, `verify-and-fix-loop` |
| **Custodio** | Triage **risk override** · 9-gate **gate 8 security** · Wave 2 **security with VETO+KILL** | OWASP security review |
| **Gab** | Wave 1 **infra/cloud/CI owner** · 9-gate build/CI · Wave 2 infra | CI/CD, Docker, deploy |
| **Android** | Wave 1 **mobile owner (RN/PWA)** — conditional · Wave 2 mobile | RN, PWA, mobile UX |
| **Diwa** *(new)* | Wave 0 **vault recall** · Mandate **vault-learning** · Persistence | `knowledge-vault`\* (modes: `log`, `recall`) |

---

## 5. Gaps (what does not exist yet)

- **New skills:** `triage-tiers`, `contract-authoring`, `write-prd`, `diagram`,
  `nine-gate-quality`, `completion-mandate`, and Diwa's `knowledge-vault` (log + recall).
- **New persona:** **Diwa** only. No "Marcus" (Bryl plays it). No AI-review specialist for now —
  the Wave 2 `[AI?]` slot is **deferred** until an AI feature exists.
- **Pipeline rewrite:** `/noxa-build` is restructured into
  Triage → Contract → Wave 0 → Wave 1 → 9-Gate → Wave 2 → Mandate → Persist. The heavy lift.
- **Reused as-is:** `/simplify`, `/code-review`, `code-reuse-auditor`, `dead-code-detector`,
  `file-size-guard`, `verify-and-fix-loop`, `predict-pressure-test`, `system-design-patterns`,
  `react-best-practices`, `react-performance`, `typescript-best-practices`, `playwright-e2e`,
  `noxa-memory`.

## 6. Persistence model

| What | Where | Owner |
|---|---|---|
| Architectural **decisions** | `.noxa/memory/decisions.md` (ADR-formatted), optionally mirrored to Obsidian `References/ADR/` | Bryl |
| **Session** summary (per run) | `.noxa/<slug>/session.md` (and/or Obsidian `Daily-Notes/`) | Bryl |
| **Learnings** | Obsidian `Learnings/{Dev,Life}/` with tags | Diwa |

---

## 7. Decomposition into phases

Built in order; each plugs into the previous. **Diwa is the dependency leaf** (Wave 0 recall
and the Completion Mandate both call it), so it ships first.

| Phase | Deliverable | Depends on | Size |
|---|---|---|---|
| **1 · Diwa** | `knowledge-vault` skill (log + recall), `/log` + `/recall`, `commands/agents/diwa.md`; validator/AGENTS/README wiring | — | S |
| **2 · Triage + Contracts** | Bryl gains `triage-tiers` (T0–T3) + `contract-authoring` (exclusive ownership, DONE-WHEN, DO-NOT, REPORT) | 1 | M |
| **3 · Waves 0/1/2** | `/noxa-build` restructured into the three waves; new `write-prd` (Manny) + `diagram` (Omhar/Gemini); exclusive-owner build; independent review wave | 2 | L |
| **4 · 9-Gate + Mandate + Persistence** | `nine-gate-quality` (formal blocking gates + `/simplify` gate), `completion-mandate` (blocking), ADR + session + Diwa persistence wired in | 1, 3 | M |

## 8. Deferred / open

- **AI-review specialist** (Wave 2 `[AI?]`) — add when an AI feature lands.
- Gate **7** is fixed as **e2e** (Playwright); coverage thresholds enforced inside unit/intg gates.
- Multi-vault selection, rich expansion, auto-moving daily-note keepers — out of scope for now.
- Whether ADRs mirror into Obsidian (vs. staying in `.noxa/memory/`) is decided in Phase 4.
