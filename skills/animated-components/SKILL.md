---
name: animated-components
description: Zelix-only skill used by the /noxadevteam:zelix workflow for Zelix client builds; do not auto-apply to general noxadevteam /noxa-build or non-Zelix projects. Adds premium animated components (inspired by 21st.dev) to HTML landing page builds. Pure CSS/JS animations including hero reveals, scroll-triggered entrances, number counters, testimonial carousels, text animations, and hover micro-interactions. Use this skill when building any client landing page or website to check whether animated components would enhance the page. This skill auto-recommends which animations suit the selected design pattern (A-E) and the client's vertical. Use this skill in combination with design-system-selector, zeta-web-standards, frontend-design, preloader, and sticky-footer-bar skills. Triggers on any mention of 'animations', 'animated components', '21st.dev', 'make it pop', 'add motion', 'interactive elements', or when the builder wants to elevate a landing page with premium motion design.
---
 
# Animated Components
 
Premium, pure CSS/JS animated components inspired by 21st.dev's React library — translated for HTML landing page builds. These animations are designed to make pages feel alive and premium without requiring React, TypeScript, or Framer Motion.
 
Read this entire file before adding any animated components to a build.
 
## Golden Rule: The Suitability Gate
 
**Not every page needs every animation.** Before adding any animated component, pass it through the suitability gate:
 
1. **Does the animation serve the content?** If removing the animation would make the content harder to understand or less impactful, keep it. If the content works fine without it, question it.
2. **Does it match the pattern's personality?** Pattern C (Editorial Minimal) gets almost NO animated components. Pattern D (Dynamic Pulse) can use nearly all of them. Respect the pattern's DNA.
3. **Does it suit the vertical?** A dental clinic doesn't need a marquee scroller. A fitness brand doesn't need a Ken Burns slow zoom. Match energy to industry.
4. **Is the page already animated enough?** Three well-placed animations beat ten scattered ones. If the page already has hero reveals and scroll entrances, it probably doesn't need a counter AND a carousel AND a text scramble.
**When in doubt, leave it out.** One signature animation done well > five generic ones layered on.
 
## Pattern Compatibility Matrix
 
Each animated component is rated per design pattern. Use this to decide what to include.
 
| Component | A (Clean Aura) | B (Dark Prestige) | C (Editorial) | D (Dynamic Pulse) | E (Cinematic Luxe) |
|---|---|---|---|---|---|
| Hero text reveal | ✓ soft fade | ✓ mask wipe | ✗ skip | ✓ bouncy split | ✓ slow cinematic |
| Scroll section entrance | ✓ fade-up | ✓ clip reveal | ✗ skip | ✓ mixed directions | ✓ slow fade |
| Number counter | ✓ gentle | ✓ bold | ✗ skip | ✓ fast + bouncy | ✓ slow + elegant |
| Testimonial carousel | ✓ crossfade | ✓ slide dark | ○ static only | ✓ swipe + scale | ✓ cinematic fade |
| Text marquee | ✗ skip | ✓ fits well | ✗ skip | ✓ signature move | ○ slow only |
| Hover micro-interactions | ✓ subtle lift | ✓ glow + border | ○ opacity only | ✓ scale + rotate | ✓ subtle shift |
| Before/after slider | ✓ fits well | ✓ fits well | ✗ skip | ✓ fits well | ✓ fits well |
| Animated gradient BG | ○ very subtle | ✓ mesh dark | ✗ skip | ✓ vibrant | ✓ muted slow |
| Parallax depth layers | ✗ skip | ✓ subtle | ✗ skip | ✓ energetic | ✓ slow cinematic |
| Typewriter / text effect | ○ light use | ✓ terminal feel | ✗ skip | ✓ scramble/decode | ○ slow reveal |
 
✓ = recommended | ○ = use sparingly | ✗ = do not use
 
## Vertical Suitability Guide
 
Some verticals naturally suit more animation than others. Use this as a soft guide:
 
**High animation tolerance** (use 4-6 components freely):
Fitness, F&B, lifestyle brands, events, youth-focused, e-commerce, automotive detailing
 
**Medium animation tolerance** (use 2-4 components selectively):
Dental, medical, wellness, home services, pet care, education, real estate
 
**Low animation tolerance** (use 0-2 components, maximum restraint):
Professional services, consulting, legal, fine dining, luxury clinics, private aviation
 
Note: Low animation tolerance doesn't mean boring. Pattern E (Cinematic Luxe) achieves premium feel through slowness and restraint, not volume of animations.
 
## Component Reference Files
 
After selecting which components to include based on the matrix above, read the relevant reference file for the full CSS/JS code:
 
- **Hero text reveals**: `references/hero-text-reveals.md`
- **Number counters**: `references/number-counters.md`
- **Testimonial carousels**: `references/testimonial-carousels.md`
- **Text marquee / scrolling text**: `references/text-marquee.md`
- **Before/after image sliders**: `references/before-after-slider.md`
- **Hover micro-interactions**: `references/hover-micro-interactions.md`
- **Animated gradient backgrounds**: `references/animated-gradients.md`
- **Text effects (typewriter, scramble, split)**: `references/text-effects.md`
- **Parallax depth layers**: `references/parallax-layers.md`
Each reference file contains:
1. The CSS/JS code ready to paste into an HTML build
2. Pattern-specific variants (timing, easing, intensity adjustments per pattern)
3. HTML markup structure
4. Accessibility notes (reduced-motion support)
## Integration with Existing Skills
 
### design-system-selector
- The design-system-selector sets the pattern. This skill adds animated components ON TOP of the pattern's existing animations.
- Never override the pattern's core reveal animations (those are defined in the pattern files). Instead, add NEW component types that the pattern files don't already include.
- The pattern's scroll reveal (`.reveal`, `.reveal-up`, `.reveal-clip` etc.) stays untouched. Animated components add their OWN classes and scripts.
### zeta-web-standards
- All animated components must still respect zeta-web-standards typography minimums, spacing rules, and mobile behaviour.
- Number counters must use font sizes that meet the minimum standards.
- Marquee text must be readable at zeta-web-standards body size minimums.
- All animated components must work correctly on mobile with touch interactions.
### frontend-design
- Animated components provide the mechanics (the CSS/JS). The frontend-design skill provides the aesthetic direction.
- Customise colours, fonts, and sizing of animated components to match the build's unique design.
- Don't use animated components as a substitute for good design. A beautifully designed static section beats a poorly designed animated one.
### preloader
- Animated components should NOT start their animations until after the preloader completes.
- Hero text reveals should use `animation-delay` values that account for the preloader duration (typically 2-3s).
- If the preloader is present, add approximately 2.5s to all hero animation delays to ensure the reveal happens AFTER the preloader fades.
### sticky-footer-bar
- No animated components should overlap or interfere with the sticky footer bar.
- Parallax layers should not extend into the sticky bar zone.
- Before/after sliders should account for bottom padding when the sticky bar is present.
## Workflow
 
1. Builder selects design pattern using design-system-selector (Pattern A-E)
2. Builder opens this skill and checks the Pattern Compatibility Matrix
3. Builder identifies which components suit the pattern AND the client's vertical
4. Builder reads the relevant reference files for chosen components
5. Builder pastes CSS/JS into the build, adjusting timing/colours to match the pattern
6. Builder tests with `prefers-reduced-motion` to confirm accessibility
7. Builder tests on mobile to confirm touch behaviour and performance
## Accessibility: Non-Negotiable
 
Every animated component MUST include a `prefers-reduced-motion` media query that disables or significantly reduces the animation. This is not optional.
 
```css
@media (prefers-reduced-motion: reduce) {
  /* All animated components must have a reduced-motion fallback */
  .animated-component {
    animation: none !important;
    transition: none !important;
    transform: none !important;
    opacity: 1 !important;
  }
}
```
 
Each reference file includes the specific reduced-motion CSS for that component. Always include it.
 
## Performance Rules
 
1. **No layout thrashing**: Animate only `transform` and `opacity` where possible. These are GPU-composited and won't cause repaints.
2. **Use `will-change` sparingly**: Only on elements that are about to animate, and remove it after animation completes if possible.
3. **Limit simultaneous animations**: No more than 6 elements animating at the same time on screen. Stagger them.
4. **Test on mobile**: Animations that are smooth on desktop can stutter on mobile. Reduce complexity for screens under 768px.
5. **Lazy-load heavy components**: Testimonial carousels and before/after sliders should only initialise when scrolled into view.
## Quick-Start: Recommended Combos Per Pattern
 
For builders who want a quick recommendation instead of reading every reference file:
 
### Pattern A (Clean Aura) — Dental, Medical, Wellness
Pick 2-3: soft hero fade-up (already in pattern) + number counter (gentle) + testimonial crossfade carousel
Read: `references/number-counters.md` + `references/testimonial-carousels.md`
 
### Pattern B (Dark Prestige) — Automotive, Detailing, Premium
Pick 3-4: mask-wipe hero (already in pattern) + text marquee + number counter (bold) + hover glow effects
Read: `references/text-marquee.md` + `references/number-counters.md` + `references/hover-micro-interactions.md`
 
### Pattern C (Editorial Minimal) — Professional, Consulting, High-end Beauty
Pick 0-1: The pattern's identity IS stillness. At most, add a single subtle hover interaction. Do not add animated components.
Read: `references/hover-micro-interactions.md` (opacity variant only)
 
### Pattern D (Dynamic Pulse) — Fitness, F&B, Lifestyle, Events
Pick 4-6: bouncy hero split text + text marquee + number counter (fast) + testimonial swipe carousel + hover scale effects + before/after slider
Read: All reference files are fair game. Go bold.
 
### Pattern E (Cinematic Luxe) — Private Aviation, Luxury Real Estate, Premium Clinics
Pick 2-3: cinematic slow hero reveal (already in pattern) + number counter (slow elegant) + parallax depth layer on hero image
Read: `references/number-counters.md` + `references/parallax-layers.md`
