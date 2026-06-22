---
name: design-system-selector
description: Zelix-only skill used by the /noxadevteam:zelix workflow for Zelix client builds; do not auto-apply to general noxadevteam /noxa-build or non-Zelix projects. Selects and applies a design pattern before every website or landing page build. Use this skill BEFORE starting any client website, landing page, or HTML page build. It auto-recommends a design pattern based on the client's vertical and vibe, outputs the CSS/animation specs, and generates a starter HTML scaffold for that pattern. Triggers on any mention of 'design system', 'design pattern', 'site style', 'website build', 'landing page build', 'new client site', or when the builder is about to start a new page. Use this skill in combination with zeta-web-standards, frontend-design, preloader, and sticky-footer-bar skills. This skill must be read and a pattern selected BEFORE any HTML is written.
---

# Design System Selector

This skill selects and applies one of five distinct design patterns before every website or landing page build. It prevents the 'every site looks the same' problem by giving builders a clear, varied aesthetic direction for each project.

Read this entire file before starting any build. Then load the relevant pattern file from `references/` for the full CSS specs and starter scaffold.

## Workflow

1. Builder opens this skill before writing any code
2. Identify the client's **vertical** and **vibe** (from brief, or ask)
3. This skill auto-recommends a pattern
4. Builder confirms or overrides the recommendation
5. Builder reads the recommended pattern file from `references/`
6. Builder uses the starter scaffold and CSS specs from that file as the foundation
7. Build proceeds using zeta-web-standards, frontend-design, and other skills on top

## The Five Patterns

| Code | Name | Signature Look | Best For |
|---|---|---|---|
| A | Clean Aura | Smooth fade-ins, soft radius, light/airy, generous whitespace | Dental, medical, wellness, clinics |
| B | Dark Prestige | Dark backgrounds, subtle parallax, bold condensed type, metallic accents | Automotive, detailing, premium services, workshops |
| C | Editorial Minimal | Almost no animation, strong type hierarchy, asymmetric layouts, whitespace-driven | Professional services, consultancies, high-end beauty, medspas |
| D | Dynamic Pulse | Staggered grid animations, clip-path reveals, energetic colour pops | Fitness, F&B, lifestyle brands, events, youth-focused |
| E | Cinematic Luxe | Slow cinematic transitions, muted palettes, full-bleed imagery, serif accents | Private aviation, high-end real estate, premium clinics, luxury retail |

## Auto-Recommendation Matrix

When the builder specifies a vertical, recommend the primary pattern. If the client's vibe differs from the typical vertical feel, use the alternative.

| Vertical | Primary | Alternative | Notes |
|---|---|---|---|
| Dental / Orthodontics | A (Clean Aura) | E (Cinematic Luxe) | Use E for premium cosmetic dentistry |
| Medical / Plastic Surgery | A (Clean Aura) | E (Cinematic Luxe) | Use E for luxury aesthetic clinics |
| Beauty / Aesthetics | C (Editorial Minimal) | A (Clean Aura) | Use A for friendly neighbourhood salons |
| Medspas / Skin Clinics | C (Editorial Minimal) | E (Cinematic Luxe) | Use E for ultra-premium positioning |
| Automotive / Detailing | B (Dark Prestige) | D (Dynamic Pulse) | Use D for youthful car culture brands |
| Car Workshops / PPF / Tint | B (Dark Prestige) | B (Dark Prestige) | B is almost always right here |
| Home Services / Renovation | A (Clean Aura) | C (Editorial Minimal) | Use C for architect-led or luxury reno |
| Bathrooms / Kitchens | C (Editorial Minimal) | A (Clean Aura) | Use A for mass-market, C for high-end |
| F&B / Restaurants | D (Dynamic Pulse) | C (Editorial Minimal) | Use C for fine dining |
| Fitness / Gyms | D (Dynamic Pulse) | B (Dark Prestige) | Use B for premium PT studios |
| Private Aviation | E (Cinematic Luxe) | E (Cinematic Luxe) | Always E |
| Real Estate / Property | E (Cinematic Luxe) | C (Editorial Minimal) | Use C for boutique agencies |
| Education / Tuition | A (Clean Aura) | D (Dynamic Pulse) | Use D for enrichment/kids brands |
| Pet Care / Vet | A (Clean Aura) | D (Dynamic Pulse) | Use D for playful pet brands |
| E-commerce / Retail | D (Dynamic Pulse) | C (Editorial Minimal) | Use C for premium/curated shops |
| Professional Services | C (Editorial Minimal) | A (Clean Aura) | Consulting, legal, accounting |
| Events / Entertainment | D (Dynamic Pulse) | B (Dark Prestige) | Use B for nightlife/premium events |

### Override protocol

If the builder or client wants a different pattern from the auto-recommendation:
- Confirm the override verbally: 'Client wants Pattern B (Dark Prestige) instead of the recommended A'
- Load the overridden pattern file from `references/`
- Proceed as normal

If no vertical is specified, ask: 'What vertical is this client in, and what is the vibe: clean, dark/premium, minimal, energetic, or luxury?'

## Pattern Files

After selecting a pattern, read the corresponding reference file for full specs and the starter scaffold:

- **Pattern A**: `references/pattern-a-clean-aura.md`
- **Pattern B**: `references/pattern-b-dark-prestige.md`
- **Pattern C**: `references/pattern-c-editorial-minimal.md`
- **Pattern D**: `references/pattern-d-dynamic-pulse.md`
- **Pattern E**: `references/pattern-e-cinematic-luxe.md`

Each file contains:
1. Colour palette and CSS variables
2. Typography stack (display + body fonts)
3. Animation specs (keyframes, easing, triggers)
4. Layout patterns (grid, spacing, section structure)
5. A starter HTML scaffold ready to build on

## Integration with Other Skills

### zeta-web-standards
- All typography minimums still apply. The pattern sets the aesthetic, zeta-web-standards sets the floor.
- Section spacing, orphan rules, hero implementation, sticky bar rules: all still mandatory.
- The self-review pass and pre-delivery checklist still apply to every build regardless of pattern.

### frontend-design
- The pattern gives the builder a starting direction. The frontend-design skill encourages bold, distinctive choices.
- Builders should use the pattern as a foundation, then push further with unique details per client: custom colour accents, unexpected layout breaks, brand-specific micro-interactions.
- The pattern prevents sameness across builds. The frontend-design skill prevents blandness within a build.

### preloader
- The preloader must match the selected pattern's colour palette and typography.
- Dark patterns (B, E) get dark preloaders. Light patterns (A) get light preloaders. C and D adapt to the client's chosen palette.

### sticky-footer-bar
- All sticky bar rules apply regardless of pattern. The bar's colour scheme should complement the pattern's palette.

## Presentation Format

When recommending a pattern to the builder, use this format:

```
DESIGN SYSTEM: [Pattern Code] - [Pattern Name]
VERTICAL: [Client vertical]
REASON: [One sentence on why this pattern fits]
OVERRIDE: Reply with a different pattern code (A/B/C/D/E) to change, or confirm to proceed.

Loading pattern specs from references/pattern-[x]-[name].md...
```

Then immediately load and apply the reference file.
