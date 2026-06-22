---
name: dark-light-toggle
description: Zelix-only skill used by the /noxadevteam:zelix workflow for Zelix client builds; do not auto-apply to general noxadevteam /noxa-build or non-Zelix projects. "Implements a dark/light mode toggle system for single-file HTML websites and landing pages. Covers the complete system including flash-prevention script, toggle button UI, CSS architecture using class-based selectors, 3-tier surface depth system, designed dark palette, and theme persistence. Use this skill when building any client website or landing page that needs dark mode support, or when adding a dark/light toggle to an existing page. Also use when converting an existing prefers-color-scheme dark implementation to a toggleable system. Triggers on dark mode, light mode, theme toggle, dark/light switch, night mode, colour scheme toggle, add dark mode, or when building any client website where dark mode would enhance the experience. This skill works alongside zeta-web-standards, frontend-design, and design-system-selector."
---
 
# Dark/Light Mode Toggle — Designed, Not Inverted
 
A proper dark mode is not a colour inversion. It is a designed experience with its own surface system, depth hierarchy, and accent tuning. This skill implements a complete dark/light toggle for single-file HTML builds.
 
Read this entire file before implementing dark mode on any page.
 
---
 
## Architecture Overview
 
The system has 4 parts that must all be present:
 
| Part | Location | Purpose |
|---|---|---|
| Flash prevention script | `<head>`, inline, before any CSS | Applies `.dark` class before first paint |
| CSS variables + rules | `<style>`, using `html.dark` selectors | All dark mode styles, class-based |
| Toggle button | After `<body>`, fixed position | User control |
| Theme JS | `<script>`, after DOM | Toggle logic, persistence, system detection |
 
**Critical rule**: Never use `@media(prefers-color-scheme:dark)` for styling. All dark mode CSS must use the `html.dark` class selector. The JS handles system preference detection and applies the class. This is what makes the toggle work — media queries cannot be overridden by JavaScript.
 
---
 
## Part 1: Flash Prevention Script
 
Place this inline in `<head>` before any `<link>` or `<style>` tags:
 
```html
<script>
// Prevent flash: apply theme before first paint
(function(){
  var s=sessionStorage.getItem('theme');
  if(s==='dark'||(s!=='light'&&window.matchMedia('(prefers-color-scheme:dark)').matches))
    document.documentElement.classList.add('dark');
})();
</script>
```
 
**Why inline**: External scripts are render-blocking but still allow a flash. Inline scripts in `<head>` execute synchronously before the browser paints. This prevents the white flash on dark-mode-preferred devices.
 
**Why sessionStorage**: Persists within a browser session (tab lifetime) but clears on close. This means manual preference survives page refreshes and navigation, but does not permanently override the system setting. Use `localStorage` instead if you want permanent persistence.
 
---
 
## Part 2: CSS Architecture
 
### The 3-Tier Surface System
 
Dark mode uses depth to create hierarchy instead of borders:
 
| Level | Hex | Usage | Shadow |
|---|---|---|---|
| 0 — Base | `#09090B` | Page background (the void) | None |
| 1 — Card | `#131316` | Floating surfaces (cards, callouts, nav) | `0 1px 3px rgba(0,0,0,0.3), 0 0 0 1px rgba(255,255,255,0.03)` |
| 2 — Recessed | `#1A1A1F` | Input fields, result panels, selectors | `inset 0 1px 3px rgba(0,0,0,0.3)` |
 
**Level 0** is near-black, not grey. Grey backgrounds (#1a1a1a, #222) feel washed out.
 
**Level 1** cards float with a combo shadow: a real drop shadow + a 1px white outline at 3% opacity. This creates the illusion of physical elevation.
 
**Level 2** surfaces feel punched into the card using an inset shadow. Used for form inputs, sliders, and result displays.
 
### Dark Mode CSS Variables
 
```css
html.dark{
  --bg:#09090B;
  --ink:#EDEDF0;
  --ink-soft:#9898A3;
  --ink-muted:#5C5C6A;
  --accent:#6E9BFF;          /* Brighter than light mode — dark absorbs colour */
  --accent-light:rgba(110,155,255,0.10);
  --accent-dark:#93B4FF;
  --green:#3EE0A8;
  --green-light:rgba(62,224,168,0.08);
  --gold:#FCC737;
  --gold-light:rgba(252,199,55,0.08);
  --red:#FF7A7A;
  --red-light:rgba(255,122,122,0.06);
  --purple:#B49AFF;
  --purple-light:rgba(180,154,255,0.08);
  --teal:#36E0CC;
  --teal-light:rgba(54,224,204,0.06);
  --orange:#FF9F4A;
  --orange-light:rgba(255,159,74,0.06);
  --border:rgba(255,255,255,0.06);
  --card:#131316;
}
```
 
**Key principle**: Accent colours are shifted brighter and slightly more saturated compared to light mode. Dark backgrounds absorb colour, so the same blue that looks vibrant on white looks muted on black. Compensate.
 
### Selector Format
 
Every dark mode rule uses the `html.dark` prefix. Never nest selectors inside an `html.dark {}` block — CSS nesting has inconsistent browser support.
 
```css
/* CORRECT — flat selectors, works everywhere */
html.dark .card{background:var(--card);box-shadow:0 1px 3px rgba(0,0,0,0.3)}
html.dark .input{background:#1A1A1F;box-shadow:inset 0 1px 3px rgba(0,0,0,0.3)}
 
/* WRONG — nested selectors, breaks in older browsers */
html.dark {
  .card{background:var(--card)}
  .input{background:#1A1A1F}
}
```
 
### Common Dark Mode Patterns
 
**Cards and surfaces (Level 1)**:
```css
html.dark .card,
html.dark .callout,
html.dark .nav{
  background:var(--card);
  border-color:var(--border);
  box-shadow:0 1px 3px rgba(0,0,0,0.3), 0 0 0 1px rgba(255,255,255,0.03)
}
```
 
**Form inputs (Level 2 — recessed)**:
```css
html.dark input,
html.dark select,
html.dark textarea{
  background:#1A1A1F;
  border-color:rgba(255,255,255,0.08);
  color:var(--ink);
  box-shadow:inset 0 1px 3px rgba(0,0,0,0.3)
}
html.dark input:focus{
  border-color:var(--accent);
  box-shadow:inset 0 1px 3px rgba(0,0,0,0.3), 0 0 0 3px rgba(110,155,255,0.1)
}
```
 
**Featured/active states — glow instead of highlight**:
```css
html.dark .featured-card{
  border-color:var(--accent);
  box-shadow:0 0 24px rgba(110,155,255,0.08), 0 2px 8px rgba(0,0,0,0.4)
}
html.dark .active-option{
  background:var(--accent-light);
  border-color:var(--accent);
  box-shadow:0 0 12px rgba(110,155,255,0.1)
}
```
 
**Atmospheric cards — unique colour worlds**:
```css
/* Vision/success cards: emerald atmosphere */
html.dark .vision-card{
  background:linear-gradient(165deg,#080F0C,#0A1410,#081210);
  border-color:rgba(62,224,168,0.1);
  box-shadow:0 4px 24px rgba(0,0,0,0.5)
}
 
/* Deep-dive/proof cards: navy atmosphere */
html.dark .proof-card{
  background:linear-gradient(165deg,#06090F,#0A1018,#0F1520);
  box-shadow:0 4px 24px rgba(0,0,0,0.5)
}
```
 
**Section gradients — richer on dark**:
```css
/* Use slightly higher opacity on dark because the bg absorbs more */
html.dark .section-warm{
  background:linear-gradient(180deg,var(--bg) 0%,rgba(255,122,122,0.03) 50%,var(--bg) 100%)
}
html.dark .section-cool{
  background:linear-gradient(180deg,var(--bg) 0%,rgba(110,155,255,0.04) 50%,var(--bg) 100%)
}
```
 
**Images and logos**:
```css
/* Partner logos: slightly dim, not inverted */
html.dark .partner-img{filter:brightness(0.9) contrast(0.95)}
html.dark .partner-img:hover{filter:brightness(1.1)}
 
/* Client logos: brighten to compensate for dark bg */
html.dark .client-img{opacity:0.7;filter:brightness(1.2)}
html.dark .client-img:hover{opacity:1;filter:brightness(1.4)}
```
 
**Borders**: Use `rgba(255,255,255,0.06)` globally. Avoid solid colour borders (#333, #444) — they look harsh. The depth comes from shadows, not borders.
 
---
 
## Part 3: Toggle Button
 
Place immediately after `<body>`:
 
```html
<button class="theme-toggle" id="themeToggle" aria-label="Toggle dark mode">🌙</button>
```
 
### Toggle Button CSS
 
```css
.theme-toggle{
  position:fixed;
  top:16px;
  right:16px;
  z-index:9999;
  width:44px;
  height:44px;
  border-radius:50%;
  border:1.5px solid var(--border);
  background:var(--card);
  display:flex;
  align-items:center;
  justify-content:center;
  cursor:pointer;
  transition:all 0.3s;
  box-shadow:0 2px 8px rgba(0,0,0,0.08);
  font-size:20px;
  line-height:1
}
.theme-toggle:hover{
  border-color:var(--accent);
  box-shadow:0 4px 12px rgba(0,0,0,0.12);
  transform:scale(1.05)
}
html.dark .theme-toggle{
  background:var(--card);
  border-color:rgba(255,255,255,0.08);
  box-shadow:0 2px 8px rgba(0,0,0,0.4)
}
@media(max-width:768px){
  .theme-toggle{top:12px;right:12px;width:38px;height:38px;font-size:18px}
}
@media print{.theme-toggle{display:none !important}}
```
 
**Position**: Fixed top-right. Adjust if there is a sidebar nav or other fixed elements that would collide. For pages with a sidebar nav on desktop, the toggle may need to sit inside the sidebar or shift left.
 
**Icons**: 🌙 (moon) in light mode, ☀️ (sun) in dark mode. Emoji works across all browsers without loading icon fonts.
 
---
 
## Part 4: Theme JavaScript
 
Place in `<script>` block, before the main page JS:
 
```javascript
// Theme: auto-detect system preference, allow manual toggle, persist
(function(){
  const html = document.documentElement;
  const stored = sessionStorage.getItem('theme');
  if (stored === 'dark') html.classList.add('dark');
  else if (stored === 'light') html.classList.remove('dark');
  else if (window.matchMedia('(prefers-color-scheme:dark)').matches) html.classList.add('dark');
 
  const btn = document.getElementById('themeToggle');
  function updateIcon(){ btn.textContent = html.classList.contains('dark') ? '☀️' : '🌙' }
  updateIcon();
 
  btn.addEventListener('click', () => {
    html.classList.toggle('dark');
    sessionStorage.setItem('theme', html.classList.contains('dark') ? 'dark' : 'light');
    updateIcon();
  });
 
  // Listen for system changes (if no manual override)
  window.matchMedia('(prefers-color-scheme:dark)').addEventListener('change', e => {
    if (!sessionStorage.getItem('theme')){
      html.classList.toggle('dark', e.matches);
      updateIcon();
    }
  });
})();
```
 
### Behaviour logic:
 
1. **First visit**: No sessionStorage. Check system preference. Apply accordingly.
2. **Manual toggle**: User clicks button. Saves `'dark'` or `'light'` to sessionStorage. Overrides system preference.
3. **Page refresh**: sessionStorage persists. Manual preference restored instantly (via head script).
4. **System change mid-session**: If user has NOT manually toggled, system changes (e.g. sunset auto-dark) are respected. If user HAS toggled, their choice wins.
5. **New session (tab closed and reopened)**: sessionStorage cleared. Back to system preference.
---
 
## Conversion Checklist
 
When converting an existing `@media(prefers-color-scheme:dark)` implementation to this toggle system:
 
- [ ] Add flash prevention script to `<head>` (before CSS)
- [ ] Replace ALL `@media(prefers-color-scheme:dark){ ... }` blocks with flat `html.dark .selector{ ... }` rules
- [ ] Verify no nested selectors remain inside any `html.dark { }` block
- [ ] Upgrade the colour palette (brighter accents for dark)
- [ ] Replace flat border swaps with the 3-tier shadow system
- [ ] Add atmospheric gradients to hero/feature cards
- [ ] Switch form inputs to inset shadows (recessed)
- [ ] Add the toggle button HTML after `<body>`
- [ ] Add the toggle CSS
- [ ] Add the theme JS
- [ ] Test: clicking toggle switches all elements
- [ ] Test: page refresh preserves manual choice
- [ ] Test: closing tab and reopening reverts to system preference
- [ ] Test: no white flash on dark-preferred device
- [ ] Test: print styles hide toggle button
---
 
## Design Principles (Not Rules — Adapt These)
 
1. **Depth over borders.** On dark backgrounds, borders feel harsh. Use shadows to create hierarchy.
2. **Glow over highlight.** Featured states should glow (coloured box-shadow) not just change border colour.
3. **Atmosphere over inversion.** Special cards (vision, proof, case study) should have their own colour world — deep emerald, deep navy, deep purple — not just "dark grey."
4. **Brighter accents.** Dark backgrounds absorb colour. Shift accents 10-15% brighter and slightly more saturated.
5. **Recessed inputs.** Form fields should feel punched into the surface (inset shadow), not floating on top.
6. **Borders at 6% white opacity.** `rgba(255,255,255,0.06)` is the universal dark-mode border. It is barely visible. That is the point.
7. **Gradients richer, not brighter.** Section background gradients need slightly higher colour opacity on dark (0.03-0.04) because the dark base absorbs more.
8. **Images: dim, not invert.** Use `brightness()` and `contrast()` filters. Never use `invert()` — it destroys brand colours.
---
 
## Integration with Other Skills
 
- **zeta-web-standards**: Typography sizes and spacing are the same in dark and light. This skill only changes colours, surfaces, and shadows.
- **frontend-design**: The light mode design is done first. Dark mode is a companion layer applied on top.
- **design-system-selector**: The selected design pattern (A-E) determines the base palette. This skill provides the dark translation of that palette.
- **animated-components**: Animations work the same in both modes. No adjustment needed.
- **sticky-footer-bar**: The sticky CTA bar should get a subtle upward glow in dark mode (`box-shadow: 0 -2px 16px rgba(accent,0.15)`).
