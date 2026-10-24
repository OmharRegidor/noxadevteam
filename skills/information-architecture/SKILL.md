---
name: information-architecture
description: This skill should be used by Gemini (with Bryl and Manny at plan time) whenever a product has more than a couple of screens or pages, so users always know where they are, what is here and where to go next - the content inventory and site or app map, grouping and naming by the user's words (card sorting when unsure), navigation depth and patterns for web and mobile, page and screen hierarchy, search and filtering placement, breadcrumbs and back behaviour, URL structure, and onboarding and empty states that point to the next step. Triggers on 'information architecture', 'IA', 'sitemap', 'site structure', 'app structure', 'navigation', 'menu', 'nav bar', 'too many menu items', 'users get lost', 'where should this go', 'card sorting', 'user flow', 'breadcrumbs', 'URL structure', 'onboarding flow'.
---

# Information Architecture

People leave when they cannot find things, long before they notice how a page looks. Structure
first, then screens.

**Who:** Gemini drafts the structure in the UX Directive; Bryl's plan follows it (routes, User
Flow); Manny checks it covers the scope; Jazelei builds the navigation; Franco's simplicity walk
tests it. Severity: a main task that the target user cannot find within 3 taps or clicks, or a dead
end with no way back, is **P1**.

## 1. Inventory and map

- List every piece of content and every task the product supports (from `brief.md`, `prd.md`).
- Group them into a **site or app map**: the top-level sections, what sits under each, and the
  main tasks' paths. Draw it as a Mermaid flowchart in the UX Directive (`diagram`).
- **Names come from the user's words**, not the company's org chart or the database ("My
  bookings", not "Reservations module"). When the grouping or names are unclear, run a quick card
  sort (5 to 15 people group the items; an open sort for new products, a closed sort to test a
  draft), or a tree test of the draft structure.

## 2. Depth and breadth

- Main tasks within **3 taps or clicks** from the start.
- Top-level navigation: **3 to 5 items on phones** (bottom tab bar), up to about 7 on desktop;
  group the rest under a clear "More" or a secondary menu.
- Prefer a shallow, broad structure with clear labels over deep nesting.
- Every screen has one main purpose (`design-system-and-handoff` section 5).

## 3. Navigation patterns

| Product | Pattern |
|---|---|
| Marketing site | top bar with 4 to 7 links + one primary button; a footer with the full map |
| Content site, docs, shop | top bar, category pages, search, breadcrumbs, filters |
| Web app | sidebar (collapsible) or top bar for sections; tabs inside a section |
| Mobile app | bottom tab bar for 3 to 5 places; stack navigation inside each; sheets for quick tasks |
| Wizard or checkout | linear steps with a progress indicator (`ui-ux-psychology` goal gradient), back allowed |

Layouts per screen size: `responsive-layout-and-sizing` section 5.

## 4. Where am I, where can I go, how do I get back

- The current section is highlighted in the navigation; page titles match the link the user tapped.
- Breadcrumbs on content more than 2 levels deep (web).
- Back always works: the browser back button returns to the previous state (filters and scroll
  kept, `frontend-data-safety` URL state); mobile back gestures and buttons follow the platform.
- No dead ends: error, empty and success screens offer the next step.

## 5. Search and filters

- Search when there are more than about 50 items to find, or users know what they want by name.
- Filters for browsing by attributes; show the number of results and active filters; one tap to
  clear (`dashboards-and-data-display` for tables).
- Search results and filters live in the URL so they can be shared and survive reload.

## 6. URLs (web)

- Readable, stable, lowercase, hyphenated: `/services/deep-cleaning`, `/account/bookings/123`.
- One URL per page; redirects when a URL changes (`search-visibility`).
- The URL mirrors the structure, which also helps breadcrumbs and search engines.

## 7. First use and empty states

- **Onboarding:** get the user to the first useful result fast; ask only what is needed now
  (`ui-ux-psychology` smart defaults); skip tours that explain the obvious.
- **Empty states** explain what will appear here and offer the action that fills it ("No bookings
  yet. Book your first cleaning").

## 8. Check

- The site or app map is in the UX Directive and matches the plan's routes.
- Franco's simplicity walk times the main tasks from the start screen (taps and seconds).
- Report: `IA: <n> top-level sections · main tasks ≤ 3 taps ✓ · dead ends: 0 · search ✓/n/a ·
  breadcrumbs ✓/n/a · card sort or tree test: <done | not needed>`.

Sources (checked 24 October 2026): [NN/g: information architecture](https://www.nngroup.com/topic/information-architecture/);
[NN/g: card sorting](https://www.nngroup.com/articles/card-sorting-definition/) and
[tree testing](https://www.nngroup.com/articles/tree-testing/); [Material 3: navigation](https://m3.material.io/);
[Apple HIG: navigation](https://developer.apple.com/design/human-interface-guidelines/).
