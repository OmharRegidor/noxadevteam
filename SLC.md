# SLC — Noxa's Dev Team Building Philosophy

> **Simple. Lovable. Complete.** Coined by Jason Cohen (WP Engine, Smart Bear) as a direct alternative to MVP. This is how Noxa's Dev Team builds and reviews every system and app.

## Why SLC, not MVP

MVP (Eric Ries) optimizes for "test the riskiest assumption with the least effort." In practice, that often ships rough, ugly, half-baked features that users tolerate but don't love.

SLC optimizes for **narrow scope, fully finished, delightful**. Users love it because, within its narrow scope, nothing is missing or ugly. We still validate ideas — we just don't sacrifice quality to get there.

## The Three Pillars

### Simple
Narrow the scope deliberately. Do *less*, not "everything minimally." Cut features, not quality. A simple product solves one problem completely instead of five problems halfway.

### Lovable
Users should feel delight, not tolerate roughness. Polish is non-negotiable: consistent spacing, intentional motion, considered copy, no generic AI-template aesthetics. A working-but-ugly feature fails this pillar.

### Complete
Within its narrow scope, the feature is *finished*. All states handled (ideal, empty, loading, error, overflow, permission-denied). No "we'll fix it later." If it's in scope, it's done.

## How We Apply SLC in Reviews

The existing P0–P3 severity framework stays unchanged for correctness, security, and performance. SLC adds a second pass on top.

**The SLC pass:**
1. After the domain review (correctness, security, perf, etc.), each pillar owner asks: *"Does this violate Simple, Lovable, or Complete for its declared scope?"*
2. Gaps that would normally be P2 or P3 (cosmetic, "later") **escalate to P1 (fix before ship)** when they violate a pillar.
3. SLC never demotes findings — it only escalates polish and completeness gaps that were previously dismissed.
4. Bryl synthesizes Manny's and Gemini's per-pillar verdicts plus his own Simple judgment into a single SLC Verdict table at the top of the unified review.

## Pillar Ownership

| Pillar     | Primary Owner | Backed By         | Why                                                                    |
|------------|---------------|-------------------|------------------------------------------------------------------------|
| Simple     | Bryl          | —                 | Bryl owns scope and the ship/no-ship call; "Simple" is a scope decision |
| Lovable    | Gemini        | Jazelei           | Gemini owns visual/UX polish; Jazelei catches frontend polish gaps      |
| Complete   | Manny         | Franco            | Manny audits feature completeness; Franco catches edge cases and states |

The other four agents (Omhar, Custodio, Gab, Android) apply SLC as a lens but do not emit a separate SLC verdict — they continue their domain review unchanged.

## Anti-Patterns We Reject

These phrases are red flags. If a reviewer (or anyone on the team) is tempted to say any of them, SLC is being violated:

- "Happy path works, we'll handle errors later."
- "It's just an MVP, polish can wait."
- "Let's ship it and iterate."
- "It does everything, but each thing is half-baked."
- "Functional but ugly is fine for v1."

Each of these trades quality for a perceived velocity win. SLC says: cut scope instead.

## SLC Verdict Format (used in Bryl's unified review)

```
## SLC Verdict

| Pillar    | Status | Owner   | Notes                                   |
|-----------|--------|---------|-----------------------------------------|
| Simple    | ✅/⚠️/❌ | Bryl    | Scope discipline, no creep              |
| Lovable   | ✅/⚠️/❌ | Gemini  | Polish, delight, consistency            |
| Complete  | ✅/⚠️/❌ | Manny   | All states, no half-baked flows         |

**SLC Gate:** PASS / FAIL — [one-line rationale]
```

The SLC Gate sits at the top of every team review, before P0–P3 findings, so the SLC stance is the first thing the reader sees.
