---
name: sticky-footer-bar
description: Zelix-only skill used by the /noxadevteam:zelix workflow for Zelix client builds; do not auto-apply to general noxadevteam /noxa-build or non-Zelix projects. Implements a fixed bottom CTA bar (WhatsApp, call-to-action, booking, etc.) that works correctly on iOS Safari, Chrome Android, and all mobile browsers. Use this skill when building any fixed/sticky bottom bar, floating footer CTA, WhatsApp chat button bar, or bottom navigation bar. This skill solves the iOS safe area / home indicator gap problem and Android gesture navigation bar issues that cause visual bugs on mobile. Use this whenever the user asks for a "sticky bar", "fixed footer", "bottom CTA", "WhatsApp bar", "floating action bar", or any element pinned to the bottom of the viewport. This skill prevents the common env(safe-area-inset-bottom) bugs that cause bars to appear too tall or float above the bottom edge on iPhones.
---
 
# Sticky Footer Bar
 
A battle-tested pattern for fixed bottom CTA bars that render correctly across iOS Safari, Chrome Android, Samsung Internet, and all modern mobile browsers.
 
Read this entire file before implementing any fixed bottom bar.
 
## The Problem This Solves
 
iPhones with the home indicator (iPhone X and later) have a "safe area" at the bottom of the screen. Android phones with gesture navigation have a similar region. Naively implementing a fixed bottom bar creates one of these bugs:
 
1. **Green gap below text**: Using `padding-bottom: calc(14px + env(safe-area-inset-bottom))` adds ~34px of extra background colour below the bar content, making the bar look droopy and oversized
2. **Floating bar**: Using `bottom: env(safe-area-inset-bottom)` pushes the bar up, leaving a visible gap between the bar and the screen edge
3. **Content hidden**: Not accounting for the bar height causes page footer content to sit behind the bar
All three were encountered and tested on real devices (iPhone 15 Pro, Safari and Chrome). The solution below is the only approach that passed both browsers.
 
## The Solution: Pin to Bottom, Bleed with ::after
 
The core principle: **pin the bar to `bottom: 0` with flat padding, then use a `::after` pseudo-element to bleed the background colour into the safe area below.**
 
This keeps the text vertically centred in a tight, consistent-height bar while painting background colour behind the home indicator on any device.
 
### What NOT to Do
 
These approaches were tested and failed on real devices:
 
```css
/* BAD: Makes bar too tall on iOS - adds ~34px of dead space below text */
padding-bottom: calc(14px + env(safe-area-inset-bottom, 0px));
 
/* BAD: Floats bar above bottom edge, visible gap on iPhone */
bottom: env(safe-area-inset-bottom, 0px);
 
/* BAD: Unreliable across Safari and Chrome, different behaviour */
bottom: env(safe-area-inset-bottom);
height: calc(48px + env(safe-area-inset-bottom));
```
 
**Never use `env(safe-area-inset-bottom)` in the bar's own `padding` or `bottom` properties.** It behaves inconsistently across iOS Safari and Chrome on Android, and the visual result is always worse than the ::after bleed technique.
 
## Required Implementation
 
### 1. Viewport Meta Tag
 
The `viewport-fit=cover` attribute is required for `env()` to return non-zero values on iOS. Without it, the safe area is handled by the browser and the bar won't extend into it.
 
```html
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
```
 
### 2. CSS Pattern
 
```css
.sticky-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 90;
  background: #25D366; /* or any brand colour */
  display: flex;
  align-items: center;
  justify-content: center;
  text-decoration: none;
  cursor: pointer;
  padding: 14px 24px; /* Flat padding. NO env() here. */
  /* GPU layer for smooth scroll performance */
  transform: translateZ(0);
  -webkit-transform: translateZ(0);
  will-change: transform, opacity;
}
 
/* Bleed background behind iOS home indicator / Android gesture bar.
   This pseudo-element extends the bar's background colour 50px below
   the bar itself. On devices with no safe area, it's invisible (hidden
   below the viewport). On devices with safe area, it fills the gap. */
.sticky-bar::after {
  content: '';
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  height: 50px;
  background: inherit;
  pointer-events: none;
}
```
 
**Why 50px?** The largest safe area inset on any current iOS device is ~34px (iPhone 15 Pro Max). 50px provides comfortable headroom for future devices. On devices with no safe area, this element is invisible below the fold.
 
**Why `background: inherit`?** So the bleed always matches the bar, even if the bar colour changes on hover or via JS.
 
### 3. Body Padding
 
Prevent page content from being hidden behind the fixed bar:
 
```css
body {
  padding-bottom: 52px; /* Bar height (14px + 14px padding + ~24px content) */
}
```
 
Keep this simple. Do NOT use `calc(52px + env(safe-area-inset-bottom))` - it adds unnecessary extra space on iOS devices since the ::after technique already handles the safe area visually.
 
### 4. Scroll-Triggered Visibility (Optional)
 
If the bar should appear only after scrolling past the hero section:
 
```css
/* Hidden by default */
.sticky-bar {
  opacity: 0;
  pointer-events: none;
  transition: background 0.3s, opacity 0.4s, transform 0.4s;
  transform: translateY(100%) translateZ(0);
}
 
/* Visible state */
.sticky-bar.visible {
  opacity: 1;
  pointer-events: auto;
  transform: translateY(0) translateZ(0);
}
```
 
```javascript
const bar = document.getElementById('sticky-bar');
const showThreshold = window.innerHeight * 1.5; // 1.5 viewport heights
 
window.addEventListener('scroll', () => {
  bar.classList.toggle('visible', window.scrollY > showThreshold);
}, { passive: true });
```
 
**Threshold guidance:**
- `1.0` = appears as soon as hero is fully scrolled past
- `1.5` = appears when user is well into the content (recommended)
- `0.5` = appears halfway through the hero (aggressive)
### 5. HTML Structure
 
```html
<a href="https://wa.me/YOURNUMBER?text=URL_ENCODED_MESSAGE"
   class="sticky-bar" id="sticky-bar"
   target="_blank" rel="noopener"
   aria-label="Chat on WhatsApp">
  <div class="sticky-bar-inner">
    <!-- WhatsApp SVG icon -->
    <svg viewBox="0 0 24 24" fill="currentColor" width="18" height="18">
      <path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967..."/>
    </svg>
    <span class="sticky-bar-text">Where to next?</span>
    <span class="sticky-bar-arrow">&rsaquo;</span>
  </div>
</a>
```
 
**Inner container styles:**
 
```css
.sticky-bar-inner {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  max-width: 1200px;
  width: 100%;
}
 
.sticky-bar svg {
  width: 18px;
  height: 18px;
  color: #fff;
  flex-shrink: 0;
}
 
.sticky-bar-text {
  font-size: 15px;
  font-weight: 600;
  color: #fff;
  letter-spacing: 0.03em;
  white-space: nowrap;
}
 
.sticky-bar-arrow {
  font-size: 20px;
  font-weight: 300;
  color: rgba(255, 255, 255, 0.7);
  margin-left: 2px;
  transition: transform 0.3s;
  line-height: 1;
}
 
.sticky-bar:hover .sticky-bar-arrow {
  transform: translateX(3px);
}
```
 
## Variants
 
### Phone Call Bar
Same pattern, swap the link and icon:
```html
<a href="tel:+6512345678" class="sticky-bar" ...>
```
 
### Multi-Action Bar
For bars with two CTAs side by side, use the same outer container and split the inner:
```css
.sticky-bar-inner {
  justify-content: space-between; /* instead of center */
}
```
 
### Dark Background Bar
If the bar uses a dark colour (e.g. charcoal), ensure text contrast meets WCAG AA (4.5:1 ratio minimum).
 
## Testing Checklist
 
Before delivering any page with a sticky bottom bar:
 
- [ ] Bar text is vertically centred with no excess space below on iPhone (Safari)
- [ ] Bar text is vertically centred with no excess space below on iPhone (Chrome)
- [ ] No visible gap between bar bottom edge and screen edge on any device
- [ ] Bar background colour extends behind the home indicator
- [ ] Page footer content is fully visible above the bar (not hidden behind it)
- [ ] Scroll trigger works: bar appears at correct scroll position
- [ ] Slide-in animation is smooth (no jank)
- [ ] Bar is tappable and opens correct link
- [ ] `prefers-reduced-motion` is respected if animations are present
- [ ] Bar does not interfere with bottom-sheet modals or drawers
## Quick Reference
 
| Property | Value | Reason |
|---|---|---|
| `bottom` | `0` | Pin to viewport bottom, always |
| `padding` | `14px 24px` | Flat padding, no env() |
| `::after height` | `50px` | Bleeds behind safe area |
| `::after background` | `inherit` | Matches bar on hover too |
| `body padding-bottom` | `~52px` | Prevents content occlusion |
| `transform` | `translateZ(0)` | GPU compositing layer |
| `will-change` | `transform, opacity` | Smooth animation hint |
