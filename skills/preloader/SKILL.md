---
name: preloader
description: Zelix-only skill used by the /noxadevteam:zelix workflow for Zelix client builds; do not auto-apply to general noxadevteam /noxa-build or non-Zelix projects. Adds a branded preloader intro screen to HTML website builds. Use this skill when building any client website, landing page, or HTML page that would benefit from a loading intro screen. The preloader displays the company logo, a short emotive headline, and a slim progress bar animation before revealing the main site. Includes a 'Tap anywhere to skip' dismissal feature. Triggers on any mention of 'preloader', 'loading screen', 'intro screen', 'splash screen', 'page loader', or when building a new client website where a preloader would add polish. Use this skill in combination with the zeta-web-standards and frontend-design skills. This skill defines the mandatory structure, timing, copy rules, animation standards, and dismissal behaviour for all preloader screens.
---
 
# Preloader Intro Screen
 
A branded intro screen that plays for 4-5 seconds before the main website is revealed. It creates a polished first impression, gives the browser time to load assets, and sets the emotional tone of the brand before the visitor sees the main content.
 
Read this entire file before implementing a preloader.
 
## When to Use
 
Add a preloader to every client website build unless the client explicitly requests no preloader. It is standard for all Zeta/Zelix HTML website deliverables.
 
Do NOT add a preloader to:
- React artifacts or demo prototypes built within Claude
- Internal tools or dashboards
- Multi-page applications where the preloader would replay on every navigation
## Structure
 
The preloader is a full-viewport overlay with three elements, vertically centred:
 
1. **Company logo** (image or text fallback)
2. **Headline** (short, emotive, brand-aligned)
3. **Progress bar** (slim, animated, fills left to right)
Plus a dismiss prompt at the bottom of the screen.
 
```
┌─────────────────────────────┐
│                             │
│                             │
│          [LOGO]             │
│                             │
│    Short emotive headline   │
│                             │
│   ━━━━━━━━━━━━━━━░░░░░░░   │  ← progress bar
│                             │
│                             │
│                             │
│     Tap anywhere to skip    │  ← dismiss prompt
│                             │
└─────────────────────────────┘
```
 
### Visual hierarchy
- Logo: largest visual element, centred
- Headline: sits 16px-24px below the logo
- Progress bar: sits 24px-32px below the headline
- Dismiss prompt: pinned near the bottom of the viewport, 48px from bottom edge
## Logo
 
### If the client has a logo image
Reference it from the `/images/` folder per zeta-web-standards:
```html
<img src="images/logo.png" alt="[Business Name]" class="preloader-logo">
```
 
Logo sizing:
- Max width: 180px on mobile, 240px on desktop
- Max height: 80px on mobile, 100px on desktop
- Use `object-fit: contain` so aspect ratio is preserved
### If no logo image is available
Use a text-based logo as a fallback:
```html
<div class="preloader-logo-text">[BUSINESS NAME]</div>
```
 
Text logo sizing:
- Font size: 28px mobile, 36px desktop
- Font weight: 700 or 800
- Letter spacing: 0.05em-0.15em (adjust per brand)
- Text transform: uppercase
- Use the page's primary heading font
## Headline Copy
 
The headline sets the emotional tone. It is NOT a tagline, NOT a slogan, and NOT a description of the business. It is a short phrase that makes the visitor feel something before they see the page.
 
### Copy rules
 
- **Maximum 8 words.** If it is longer than 8 words, cut it.
- **Maximum 2 lines on mobile (375px).** If it wraps to 3 lines, it is too long.
- **No full sentences.** Fragments are better. No full stops at the end.
- **No em-dashes or en-dashes.** Per zeta-web-standards.
- **Lead with emotion or aspiration, not features.**
### Good examples by vertical
 
**Automotive:**
- "Your car, reborn"
- "Perfection takes patience"
- "Where detail meets obsession"
**Dental / Medical:**
- "Confidence starts here"
- "Your smile, elevated"
- "Care you can feel"
**Beauty / Aesthetics:**
- "Glow from within"
- "Beauty, refined"
- "Because you deserve this"
**Home Services:**
- "Spaces that feel like home"
- "Built to last"
- "Craftsmanship, delivered"
### Bad examples (do not use)
- "Welcome to [Business Name]" (generic, says nothing)
- "Singapore's Leading Provider of Professional Window Tinting Services" (too long, feature-led)
- "Loading..." (lazy, no brand value)
- "Please wait while we prepare your experience" (corporate filler)
### Headline styling
- Font size: 18px mobile, 22px desktop
- Font weight: 400 or 500 (lighter than the logo to create hierarchy)
- Colour: 60-70% opacity of the primary text colour (softer than the logo)
- Line height: 1.3-1.4
- `text-wrap: balance` applied
- Text align: centre
- Max width: 320px on mobile, 400px on desktop (prevents overly wide single lines)
## Progress Bar
 
A slim horizontal bar that fills from left to right over the preloader duration.
 
### Specifications
 
| Property | Value |
|---|---|
| Width | 120px mobile, 160px desktop |
| Height | 2px (never thicker than 3px) |
| Background (track) | 15-20% opacity of text colour |
| Background (fill) | Brand accent colour or primary text colour |
| Border radius | 1px |
| Animation duration | Matches preloader duration (4-5s) |
| Easing | `cubic-bezier(0.4, 0, 0.2, 1)` (starts fast, eases out) |
 
### CSS
 
```css
.preloader-bar {
  width: 120px;
  height: 2px;
  background: rgba(255, 255, 255, 0.15); /* adjust for light/dark themes */
  border-radius: 1px;
  margin: 24px auto 0;
  overflow: hidden;
}
 
.preloader-bar-fill {
  height: 100%;
  width: 0;
  background: var(--accent, #fff); /* brand accent or white */
  border-radius: 1px;
  animation: preloaderFill 4.5s cubic-bezier(0.4, 0, 0.2, 1) forwards;
}
 
@keyframes preloaderFill {
  0% { width: 0; }
  100% { width: 100%; }
}
 
@media (min-width: 768px) {
  .preloader-bar {
    width: 160px;
  }
}
```
 
**Do NOT** use a spinner, pulsing dots, or circular loader. The horizontal bar is the standard.
 
## Timing
 
### Default duration: 4.5 seconds
 
This is the total time from page load to the preloader fading out and revealing the main site. The breakdown:
 
| Phase | Duration | What happens |
|---|---|---|
| 0s-0.4s | 0.4s | Logo fades in (opacity 0 to 1) |
| 0.4s-0.8s | 0.4s | Headline fades in below logo |
| 0.5s-5.0s | 4.5s | Progress bar fills (starts slightly after headline) |
| 4.5s-5.0s | 0.5s | Entire preloader fades out, main site revealed |
 
### Timing rules
- Minimum total duration: 3.5 seconds (below this the preloader feels pointless)
- Maximum total duration: 5.5 seconds (above this it feels slow)
- Default for all builds: 4.5 seconds
- The progress bar animation should START at 0.5s (after the logo and headline have appeared) and complete at the same moment the preloader begins to fade out
## Tap to Dismiss
 
Every preloader must include a dismissal mechanism. The visitor can tap or click anywhere on the preloader overlay to immediately skip it and reveal the main site.
 
### Dismiss prompt text
Use exactly: **"Tap anywhere to skip"**
 
Do not use:
- "Click to skip" (not mobile-first)
- "Skip intro" (sounds like a video)
- "Press any key to continue" (not a game)
- "Loading, please wait" (not a dismiss prompt)
### Dismiss prompt styling
- Font size: 13px mobile, 14px desktop
- Font weight: 400
- Colour: 30-40% opacity of primary text colour (very subtle)
- Position: centred horizontally, 48px from the bottom of the viewport
- The prompt should fade in at 1.5s (after the main content has appeared, giving the visitor time to read before being told they can skip)
### Dismiss behaviour
 
When the visitor taps anywhere on the preloader overlay:
 
1. Immediately stop the progress bar animation
2. Fade out the entire preloader overlay (0.3s, faster than the natural exit)
3. Reveal the main site
4. The preloader element should be set to `display: none` or removed from the DOM after fade-out to prevent it blocking interactions
```javascript
const preloader = document.getElementById('preloader');
 
function dismissPreloader() {
  preloader.style.transition = 'opacity 0.3s ease-out';
  preloader.style.opacity = '0';
  preloader.style.pointerEvents = 'none';
  setTimeout(() => {
    preloader.style.display = 'none';
    document.body.classList.add('loaded');
  }, 300);
}
 
// Tap/click to dismiss
preloader.addEventListener('click', dismissPreloader);
 
// Natural timeout dismissal
setTimeout(() => {
  if (preloader.style.display !== 'none') {
    dismissPreloader();
  }
}, 4500);
```
 
### Keyboard accessibility
Also listen for any keypress to dismiss:
```javascript
document.addEventListener('keydown', function handler() {
  dismissPreloader();
  document.removeEventListener('keydown', handler);
});
```
 
## Full HTML Template
 
```html
<!-- Preloader overlay -->
<div id="preloader" class="preloader">
  <div class="preloader-content">
    <img src="images/logo.png" alt="[Business Name]" class="preloader-logo">
    <p class="preloader-headline">[Emotive headline here]</p>
    <div class="preloader-bar">
      <div class="preloader-bar-fill"></div>
    </div>
  </div>
  <p class="preloader-dismiss">Tap anywhere to skip</p>
</div>
```
 
## Full CSS Template
 
```css
/* ─── PRELOADER ─── */
.preloader {
  position: fixed;
  inset: 0;
  z-index: 9999;
  background: var(--bg, #0a0a0a); /* Match site background */
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  -webkit-tap-highlight-color: transparent;
}
 
.preloader-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 0 24px;
  width: 100%; /* Ensures centering is relative to full viewport, not flex content box */
}
 
/* Logo */
.preloader-logo {
  max-width: 180px;
  max-height: 80px;
  object-fit: contain;
  margin: 0 auto; /* Centers independently of flex quirks from asymmetric logo whitespace */
  opacity: 0;
  animation: preloaderFadeIn 0.6s ease-out 0.2s forwards;
}
 
/* Text logo fallback */
.preloader-logo-text {
  font-size: 28px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text, #fff);
  opacity: 0;
  animation: preloaderFadeIn 0.6s ease-out 0.2s forwards;
}
 
/* Headline */
.preloader-headline {
  font-size: 18px;
  font-weight: 400;
  color: rgba(255, 255, 255, 0.6); /* Adjust for light themes */
  line-height: 1.35;
  margin-top: 16px;
  max-width: 320px;
  text-wrap: balance;
  opacity: 0;
  animation: preloaderFadeIn 0.6s ease-out 0.5s forwards;
}
 
/* Progress bar */
.preloader-bar {
  width: 120px;
  height: 2px;
  background: rgba(255, 255, 255, 0.12);
  border-radius: 1px;
  margin: 28px auto 0; /* Use auto margins for centering, not just flex */
  overflow: hidden;
  opacity: 0;
  animation: preloaderFadeIn 0.4s ease-out 0.6s forwards;
}
 
.preloader-bar-fill {
  height: 100%;
  width: 0;
  background: var(--accent, #fff);
  border-radius: 1px;
  animation: preloaderBarFill 4.5s cubic-bezier(0.4, 0, 0.2, 1) 0.6s forwards;
}
 
/* Dismiss prompt
   ALIGNMENT NOTE: Never use left:50% + transform:translateX(-50%) here.
   The preloaderFadeIn animation sets transform in its 'to' state, which
   overwrites any existing transform (including translateX centering).
   This causes the text to visually jump sideways when the animation completes.
   Use left:0; right:0; text-align:center instead — it centers without transform. */
.preloader-dismiss {
  position: absolute;
  bottom: 48px;
  left: 0;
  right: 0;
  text-align: center;
  font-size: 13px;
  font-weight: 400;
  color: rgba(255, 255, 255, 0.25);
  opacity: 0;
  animation: preloaderFadeIn 0.5s ease-out 1.5s forwards;
}
 
/* Animations */
@keyframes preloaderFadeIn {
  from { opacity: 0; transform: translateY(6px); }
  to { opacity: 1; transform: translateY(0); }
}
 
@keyframes preloaderBarFill {
  0% { width: 0; }
  100% { width: 100%; }
}
 
/* Desktop adjustments */
@media (min-width: 768px) {
  .preloader-logo {
    max-width: 240px;
    max-height: 100px;
  }
  .preloader-logo-text {
    font-size: 36px;
  }
  .preloader-headline {
    font-size: 22px;
    max-width: 400px;
    margin-top: 20px;
  }
  .preloader-bar {
    width: 160px;
    margin: 32px auto 0;
  }
  .preloader-dismiss {
    font-size: 14px;
    bottom: 48px;
  }
}
 
/* Respect reduced motion */
@media (prefers-reduced-motion: reduce) {
  .preloader-logo,
  .preloader-logo-text,
  .preloader-headline,
  .preloader-bar,
  .preloader-dismiss {
    animation-duration: 0.01s !important;
  }
  .preloader-bar-fill {
    animation-duration: 0.01s !important;
    width: 100%;
  }
}
 
/* Hide main content until preloader is done */
body:not(.loaded) main,
body:not(.loaded) header,
body:not(.loaded) footer,
body:not(.loaded) .sticky-bar {
  opacity: 0;
}
 
body.loaded main,
body.loaded header,
body.loaded footer,
body.loaded .sticky-bar {
  opacity: 1;
  transition: opacity 0.5s ease-out;
}
```
 
## Full JavaScript Template
 
```javascript
document.addEventListener('DOMContentLoaded', function() {
  const preloader = document.getElementById('preloader');
  if (!preloader) return;
 
  let dismissed = false;
 
  function dismissPreloader() {
    if (dismissed) return;
    dismissed = true;
    preloader.style.transition = 'opacity 0.3s ease-out';
    preloader.style.opacity = '0';
    preloader.style.pointerEvents = 'none';
    setTimeout(function() {
      preloader.style.display = 'none';
      document.body.classList.add('loaded');
    }, 300);
  }
 
  // Tap/click anywhere to dismiss
  preloader.addEventListener('click', dismissPreloader);
 
  // Keyboard dismiss
  document.addEventListener('keydown', function handler() {
    dismissPreloader();
    document.removeEventListener('keydown', handler);
  });
 
  // Natural timeout: dismiss after preloader completes
  setTimeout(function() {
    dismissPreloader();
  }, 5000); // 4.5s bar + 0.5s buffer
});
```
 
## Theme Adaptation
 
The preloader background must match the main site background exactly. If the site has a dark theme, the preloader is dark. If the site is light, the preloader is light.
 
### Dark themes (default)
```css
.preloader { background: var(--bg, #0a0a0a); }
.preloader-headline { color: rgba(255, 255, 255, 0.6); }
.preloader-bar { background: rgba(255, 255, 255, 0.12); }
.preloader-dismiss { color: rgba(255, 255, 255, 0.25); }
```
 
### Light themes
```css
.preloader { background: var(--bg, #ffffff); }
.preloader-logo-text { color: var(--text, #111); }
.preloader-headline { color: rgba(0, 0, 0, 0.5); }
.preloader-bar { background: rgba(0, 0, 0, 0.08); }
.preloader-bar-fill { background: var(--accent, #111); }
.preloader-dismiss { color: rgba(0, 0, 0, 0.2); }
```
 
## Integration with Other Skills
 
### zeta-web-standards
- Headline font sizes comply with minimum sizing rules (18px mobile, 22px desktop)
- Dismiss text at 13px mobile is at the minimum threshold
- `text-wrap: balance` applied to headline
- No em-dashes in any preloader copy
- `prefers-reduced-motion` respected
### sticky-footer-bar
- The sticky bar must be hidden during the preloader phase. The `body:not(.loaded)` selector handles this automatically.
- After dismissal, the sticky bar fades in with the rest of the page content.
### frontend-design
- The preloader should use the same font family, colour palette, and CSS variables as the main site.
- It is part of the page, not a separate component bolted on.
## In-App Loading States
 
For loading states within applications (not full-page preloaders), use these patterns:
 
### Shimmer skeletons
For content areas waiting for data:
```css
.shimmer {
  background: linear-gradient(90deg,
    rgba(255,255,255,0.04) 25%,
    rgba(255,255,255,0.08) 50%,
    rgba(255,255,255,0.04) 75%
  );
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px;
}
 
@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}
```
 
### Phased progress (AI processing screens)
For multi-step processes like website scanning or AI generation:
- Use a vertical step list with checkmarks, active indicators, and pending states
- Each step label should be 13-15px, left-aligned
- Active step gets a pulsing dot indicator
- Completed steps get a green checkmark and reduced opacity (0.5)
- Pending steps sit at 0.15 opacity
- Include a slim horizontal progress bar above the steps showing overall progress
### Spinner
Only use a spinner for very short waits (under 2 seconds) where a progress bar would be overkill:
```css
.spinner {
  width: 20px;
  height: 20px;
  border: 2px solid rgba(255, 255, 255, 0.1);
  border-top-color: var(--accent, #fff);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}
 
@keyframes spin {
  to { transform: rotate(360deg); }
}
```
 
## Common Alignment Pitfalls
 
These bugs have occurred across multiple projects. The CSS templates above already include the fixes, but if you are writing preloader CSS from scratch or modifying the templates, avoid these patterns:
 
### 1. Dismiss text using transform for centering
**Bad:** `left: 50%; transform: translateX(-50%)`
**Good:** `left: 0; right: 0; text-align: center`
 
The `preloaderFadeIn` keyframe animation sets `transform: translateY(0)` in its `to` state. CSS animations override inline and stylesheet transforms entirely. So when the animation completes, `translateX(-50%)` is removed, and the text jumps to the left edge. Using `left: 0; right: 0; text-align: center` avoids transform entirely.
 
### 2. Relying only on flex align-items for logo centering
**Bad:** Parent has `align-items: center` and nothing else
**Good:** Parent has `align-items: center` AND logo has `margin: 0 auto`
 
Logo images often have asymmetric internal whitespace (the visual mark is not centred within the image's pixel boundaries). Flexbox centers the bounding box, not the visual content. Adding `margin: 0 auto` provides a second centering mechanism that works more reliably for images with uneven padding.
 
### 3. Preloader content not spanning full width
**Bad:** `.preloader-content` without explicit width
**Good:** `.preloader-content { width: 100%; }`
 
Without `width: 100%`, the flex content block sizes to its children's intrinsic width. This means the centering reference frame is the content block, not the viewport. If one child is wider than another (e.g. the logo is wider than the progress bar), they center relative to different reference points, causing visible misalignment.
 
## Pre-Delivery Checklist
 
Before delivering any page with a preloader:
 
- [ ] Preloader background matches the main site background exactly
- [ ] Logo is correctly sized and centred (180px max mobile, 240px max desktop)
- [ ] Logo, headline, progress bar, and dismiss text are all visually aligned on the same vertical axis
- [ ] Dismiss text uses `left:0; right:0; text-align:center` (NOT `left:50%; transform:translateX(-50%)`)
- [ ] `.preloader-content` has `width: 100%`
- [ ] Headline is 8 words or fewer
- [ ] Headline does not wrap to 3+ lines at 375px
- [ ] No em-dashes or en-dashes in headline text
- [ ] Progress bar is 2px tall and 120px wide on mobile
- [ ] Progress bar fill uses brand accent colour
- [ ] 'Tap anywhere to skip' text is visible and correctly positioned
- [ ] Tapping the preloader immediately dismisses it
- [ ] Pressing any key dismisses the preloader
- [ ] Natural timeout dismisses at ~5 seconds
- [ ] Main site content is hidden during preloader (no flash of content)
- [ ] Main site content fades in smoothly after dismissal
- [ ] Sticky footer bar (if present) is hidden during preloader
- [ ] `prefers-reduced-motion` is respected
- [ ] Preloader z-index (9999) is above all other page elements
 
