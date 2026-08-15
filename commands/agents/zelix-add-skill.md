# Zelix Skill Catalog

This is the **registry** of every Zelix skill. The `/noxadevteam:zelix` command
reads this file, so the Zelix Design Lead always sees the full toolbox in one place
without you reorganizing anything.

Every Zelix skill is a real Claude Code skill at `skills/<name>/SKILL.md` (most with
a `references/` folder). Invoke any of them with the `Skill` tool.

> The authoritative trigger for each skill is its own `description` in
> `skills/<name>/SKILL.md`. The "Use it when" column below is a quick map; when in
> doubt, the skill's own frontmatter wins.

## Available Zelix skills

| Skill (invoke via the `Skill` tool) | Reference files | Use it when the task is about… |
|---|---|---|
| `whatsapp-playbook-generator` | 12 per-industry (automotive, dental, f&b, …) | WhatsApp broadcast playbooks — 12-month calendar, bilingual messages, ROI calculator, creative briefs |
| `ad-proposal-builder` | `components`, `interactive-components` | An ad proposal, campaign deck, or paid-media pitch |
| `design-system-selector` | 5 patterns (`a-clean-aura`, `b-dark-prestige`, `c-editorial-minimal`, `d-dynamic-pulse`, `e-cinematic-luxe`) | Choosing / applying the right design system or visual direction |
| `seo-aeo` | `aeo-content-patterns`, `og-social-meta`, `schema-templates` | SEO and Answer Engine Optimization (AEO) |
| `web-performance` | `font-loading`, `image-optimization`, `resource-hints` | Speed optimization, Core Web Vitals, performance budgets |
| `multi-language` | `language-switcher-ui`, `rtl-support` | i18n, multiple languages, RTL, localized content |
| `analytics-tracking` | `meta-pixel-events` | Analytics setup, event/conversion tracking, pixels |
| `respondio-agent-builder` | 12 per-vertical (automotive, dental, …) | Building a respond.io conversational / auto-reply agent |
| `animated-components` | 9 component patterns (counters, parallax, carousels, …) | Animated UI components, scroll/motion effects |
| `dark-light-toggle` | — | Adding a dark/light theme toggle |
| `geo` | — | Location / region-based behavior, geo-targeting or geo-detection |
| `preloader` | — | A page preloader / loading-screen animation |
| `sticky-footer-bar` | — | A sticky / persistent footer CTA bar |
| `zeta-web-standards` | `industry-copy` | Zelix's web build, typography, and quality standards (⭐ referenced by `whatsapp-playbook-generator`) |
| `ui-ux-psychology` | — | Whether the page converts: smart defaults, goal gradient, endowment/loss aversion, contrast/anchoring, plus the Truth Gate. Shared with the general noxadevteam pipeline, not Zelix-only. Apply on EVERY landing page and conversion surface, alongside `zeta-web-standards` |

## How the routing works

1. Read the task.
2. Match it to a skill in the table above.
3. **Invoke it via the `Skill` tool BEFORE writing any code.** The skill is the
   Zelix standard — don't reinvent it.
4. If a task spans several (e.g. "multi-language site with WhatsApp + analytics"),
   invoke each relevant skill and compose the outputs under the Zelix house style.
5. If no skill fits, say so, then fall back to house-style defaults — and consider
   whether this should become a new Zelix skill.

## How to ADD a new Zelix skill

1. Create `skills/<new-name>/SKILL.md` with valid `--- name / description ---`
   frontmatter. (If it needs reference files, add `skills/<new-name>/references/*.md`.)
2. Add one row to the **Available Zelix skills** table above.
3. That's it — `/noxadevteam:zelix` reads this file on every run, so it picks up the
   new skill automatically.
