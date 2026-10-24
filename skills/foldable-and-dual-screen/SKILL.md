---
name: foldable-and-dual-screen
description: "This skill should be used by Gemini when designing, by Android and Jazelei when building, and by Franco when testing any app or site that runs on phones, so it works on foldables as well as other phones - Apple's iPhone Duo (outer and inner display, poses, reserved regions, side toolbars, ArrangementView), book-style Android foldables (Galaxy Z Fold, Pixel Fold) and flip phones with a cover screen (Galaxy Z Flip, Motorola Razr), and the web on folding screens (viewport segments). One adaptive layout sized by the window, never by device name; nothing important in the fold; the same functions in every pose; state kept when the phone folds or unfolds; native system components first; tested on a real foldable before release. Triggers on 'iPhone Duo', 'foldable', 'fold', 'flip phone', 'Galaxy Z Flip', 'Galaxy Z Fold', 'Pixel Fold', 'Razr', 'cover screen', 'Flex Window', 'outer display', 'inner display', 'hinge', 'tabletop mode', 'book mode', 'dual screen', 'reserved region', 'ArrangementView', 'viewport segments'."
---

# Foldable and Dual-Screen

A foldable is still a phone. Build one layout that grows and shrinks with the space it gets, keep
everything off the fold, and prove it on a real device.

**Who:** Gemini designs every pose in the mockup; Android builds native and React Native apps;
Jazelei builds web apps and PWAs; Franco tests every pose. Bryl lists foldables in the plan's
supported devices when the app runs on phones.

**Severity:** a control or text that sits in the fold, a function missing in one pose, or work
lost when the phone folds or unfolds is **P1**. A layout that jumps or rearranges a lot when the
phone folds, letterboxing, or a custom bar that ignores the system's side toolbar is P2.

## 1. The seven rules (from Apple's iPhone Duo workshop, applied to every foldable)

| # | Rule | Where it lives |
|---|---|---|
| 1 | Clear hierarchy: one most important thing per screen, the rest quieter | `responsive-layout-and-sizing`, `design-system-and-handoff` |
| 2 | Design for every size, orientation and pose; no hardcoded dimensions | sections 2 to 6 below |
| 3 | Native system components first; they adapt to the fold for free | section 3 |
| 4 | Simple, predictable navigation; the same places in every pose | `information-architecture`, section 3 |
| 5 | Design for how the device is held: thumb reach, side controls, tabletop | section 3 |
| 6 | Test on a real device, not only the simulator | section 7 |
| 7 | Follow the platform guidelines (Apple HIG, Android adaptive docs) | `tech-trial` section 1 |

## 2. The devices

| Device type | Closed | Open | Folded part-way |
|---|---|---|---|
| **iPhone Duo** (Apple) | Outer display: compact width, wider and shorter than other iPhones; toolbars and tab bars on the side | Inner display: regular width; side bars in landscape, normal top and bottom bars in portrait | Like a book (fold runs up and down) or a laptop (fold runs across). The fold is a reserved region |
| **Book-style Android** (Galaxy Z Fold, Pixel Fold) | Cover screen: a narrow phone, compact width | Inner screen: tablet-like, medium or expanded width | Book posture (vertical fold) or tabletop posture (horizontal fold) |
| **Flip phone** (Galaxy Z Flip, Motorola Razr) | Small cover screen, compact width (Android says flip cover screens are under 600 dp) | A normal tall phone | Tabletop posture (fold across the middle) |

Facts to remember:
- Both displays of iPhone Duo have a front camera. The outer camera always covers its corner; the
  inner camera is hidden and only takes space while it is on.
- On Android, the app is stopped and restarted when the phone folds or unfolds (a configuration
  change). Anything not saved is lost.
- Window size, not device size, decides the layout: split screen and multitasking can give any
  size on any device. Never branch on "is this a tablet", device model, `userInterfaceIdiom` or
  orientation.

## 3. Design rules (every platform)

1. **One adaptive layout, not one per pose.** Compact layout for the outer or cover screen,
   regular or expanded layout for the inner screen; the poses come from these two. Let the layout
   expand with the space instead of reinventing the app when it resizes.
2. **Show one more level on the big screen when it helps.** Mail closed shows the list or one
   email; open shows both side by side. Same functions and the same state on both screens.
3. **Nothing important in the fold.** No text, button, dialog, menu or face crosses the fold when
   the phone is part-way open. Grids use an even number of columns so they split cleanly.
4. **Small changes when folding.** Move only what must move to stay visible and easy to tap.
   Controls that vanish or jump are hard to find again.
5. **Same functions in every pose.** Controls may move into an overflow menu, but nothing becomes
   unreachable.
6. **Tabletop:** content (video, photo, call) on the top half, controls on the bottom half.
   **Book:** two related panes, one per side.
7. **Holding the phone:** frequent actions within thumb reach. On iPhone Duo the system puts bars
   on the side; keep Back or Close at the top of that side bar, then the main action (Done), then
   the rest in their groups. Flip cover screens are tiny: one task, large targets, no forms.
8. **Native components first.** System split views, tab bars, toolbars, sheets, alerts and menus
   already avoid the fold and cameras. A hand-built bar or overlay must handle the fold itself.
9. **Games and media:** fill the screen in every pose; change the aspect ratio instead of
   letterboxing; keep text and control sizes steady.

Gemini draws the outer/cover screen, the inner screen, and one part-way pose (book or tabletop)
for every main screen in the mockup, and marks the fold.

## 4. iPhone Duo in SwiftUI and UIKit

Apple's APIs (iOS 27.1, Xcode 27.1; check the exact names in Context7 or Apple's docs before use,
they are new):

| Need | SwiftUI | UIKit |
|---|---|---|
| Size-based layout | `horizontalSizeClass`, `verticalSizeClass`; layout margins and safe areas | Auto Layout, automatic trait tracking, `safeAreaInsets` |
| Two related views that follow the fold | `ArrangementView` with `.arrangementViewStyle(.split)` or `.overlay`, `.axes(...)` | `UIArrangementViewController`, `updateArrangement(_:)` |
| List and detail | `NavigationSplitView` | `UISplitViewController` |
| Keep custom views off the fold or cameras | `GeometryProxy.reservedRegions(kind:options:layoutDirectionBehavior:)`, kinds `.occlusion` and `.division` | `reservedRegions(kind:options:)` |
| Bars on the side | `toolbar(content:)` on a `NavigationStack` or `NavigationSplitView`; `toolbarVerticalEdge`; `toolbarVerticalBehavior(_:)` | Items on a view controller in a navigation controller; `verticalBarEdge` trait; `preferredVerticalBarBehavior` |
| Which items stay visible | `visibilityPriority(_:)`, `axisBehavior(_:)`, `ToolbarItemGroup`, `ToolbarOverflowMenu`, `topBarPinnedTrailing` | `visibilityPriority`, `axisBehavior`, `UIBarButtonItemGroup`, `additionalOverflowItems`, `pinnedTrailingGroup` |
| Hero image under a side bar | `backgroundExtensionEffect()` | `UIBackgroundExtensionView` |
| Camera follows the display | AVFoundation: choose the camera by the direction it faces | same |

Rules:
- Build with Xcode 27.1 or later; older builds do not use the space under the status bar and camera.
- Lay out from the scene or container bounds, never the screen size.
- Toolbar items get **both** a title and an SF Symbol (`Label`). Items with only text or a custom
  view do not show on the side bar.
- Do not build your own `UIToolbar`, `UINavigationBar` or `UITabBar`; the system bars move to the
  side, custom ones do not.
- Do not put an `ArrangementView` inside a scroll view, list, grid or navigation split view, and
  do not put navigation containers inside it.
- Read inactive reserved regions too (`.includeInactive`) and leave room, so the layout does not
  jump when the phone folds or the inner camera turns on.
- Lists and scroll views do not split around the fold by themselves; check them part-way open.
- Use the system overflow menu; keep the ellipsis symbol for overflow only.

## 5. Android (Jetpack Compose and Views)

| Need | API |
|---|---|
| Layout by window size | `currentWindowAdaptiveInfo().windowSizeClass` (Compose Material 3 Adaptive); width compact < 600 dp, medium 600 to 839, expanded 840 to 1199, large 1200 to 1599, extra-large 1600+; height compact < 480, medium 480 to 899, expanded 900+ |
| Fold and posture | Jetpack WindowManager: `WindowInfoTracker.windowLayoutInfo(...)` gives `FoldingFeature`; Compose: `collectFoldingFeaturesAsState()`, `currentWindowAdaptiveInfoV2().windowPosture.isTabletop` |
| `FoldingFeature` fields | `state` (`FLAT`, `HALF_OPENED`), `orientation` (`HORIZONTAL` = tabletop, `VERTICAL` = book), `occlusionType` (`NONE`, `FULL`), `isSeparating`, `bounds` |
| List and detail, navigation | Material 3 adaptive scaffolds: list-detail and supporting-pane layouts, navigation suite (bottom bar when compact, rail when wider) |

Rules:
- Keep state through fold and unfold: `rememberSaveable` and a `ViewModel` (with `SavedStateHandle`
  for anything that must survive the process). Test it mid-task (a half-filled form, a playing video).
- Use `bounds` of the `FoldingFeature` to keep content off the hinge; when `occlusionType` is
  `FULL`, nothing is visible there at all.
- The hinge angle is not exposed; do not build on angle thresholds.
- Do not lock orientation or declare a fixed size; Android 16 ignores those limits on large
  screens anyway. Support resizing and multi-window.
- Flip cover screens: the system and the maker decide which apps run there (on Samsung, the user
  turns it on). The compact layout must still work at that size, and a widget is often the better
  cover-screen experience.

## 6. React Native, Expo and the web

**React Native / Expo (Android):**
- Size from `useWindowDimensions()`, never `Dimensions` read once at start; it updates on fold.
- Core React Native has no fold or posture API. If a screen needs the fold (tabletop video,
  book panes), use a native module that wraps WindowManager (Android) or `ReservedRegion`
  (iOS), chosen and trialled per `tech-trial`. Otherwise one size-based layout is enough.
- On iPhone Duo, only native UIKit bars move to the side. A tab bar drawn in JavaScript stays where
  it is; use a navigation library that renders native bars, or Gemini places the bar per the HIG.
- Keep state through the remount on fold (persisted store or saved navigation state).

**Web and PWA (Jazelei):**
- Layout from the viewport and container queries; never `screen.width` or user-agent sniffing.
- The Viewport Segments API is experimental and not in all browsers: CSS
  `@media (horizontal-viewport-segments: 2)` (book) and `(vertical-viewport-segments: 2)`
  (tabletop), with `env(viewport-segment-left 1 0)`, `env(viewport-segment-width 0 0)` and the
  other `viewport-segment-*` values; JavaScript `window.viewport.segments`. Use it only as an
  extra; the page must work without it.

```css
@media (horizontal-viewport-segments: 2) {
  .reader {
    display: grid;
    grid-template-columns:
      env(viewport-segment-width 0 0)
      calc(env(viewport-segment-left 1 0) - env(viewport-segment-right 0 0))
      env(viewport-segment-width 1 0);
  }
  .reader > .gap { grid-column: 2; }
}
```

## 7. Testing (Franco and Android)

Simulators first, a **real foldable before release**. The workshop's biggest lesson: apps that
looked fine in the simulator broke on the real iPhone Duo, mostly camera, device features and
layout changes.

- **Tools:** Xcode 27.1 simulator and Device Hub for iPhone Duo poses; Android Studio foldable
  emulators (Pixel Fold, flip) and the resizable emulator; Chrome DevTools device mode for folding
  screens on the web. Real devices: own devices or a device cloud (for example Samsung Remote Test
  Lab, Firebase Test Lab).
- **Matrix for every main screen:**

| Check | Pass when |
|---|---|
| Closed (outer or cover screen) | everything reachable, nothing cut off, targets full size |
| Open, portrait and landscape | uses the space (two panes where planned), no stretched single column |
| Part-way, book and tabletop | nothing in the fold; content top, controls bottom in tabletop |
| Fold and unfold in the middle of a task | same screen, same scroll position, form data and playback kept |
| Side bars (iPhone Duo) | Back or Close at the top, main action next, overflow has the rest |
| Cameras | the right camera after fold or rotate; no UI under the inner camera when it turns on |
| Split screen and multitasking | layout follows the window size, not the device |
| Right-to-left language | fold and camera spaces still avoided |

- Record each pose on video for the goal check (`goal-check`) when the goal involves a phone.
- Write the e2e flow once and run it at the cover, inner and part-way sizes (Maestro or Detox on
  emulators; Playwright viewport sizes for the web).

## 8. Report

```
Foldables: iPhone Duo closed ✓ open ✓ book ✓ tabletop ✓ · Android Fold ✓ · Flip cover ✓ inner ✓
Fold safety: nothing in the fold ✓ · state kept on fold/unfold ✓ · same functions every pose ✓
Native bars ✓ (side toolbar order ✓) · real device: <which, or "not run: reason">
```

Sources (checked 24 October 2026): [Apple HIG: Designing for iPhone Duo](https://developer.apple.com/design/human-interface-guidelines/designing-for-iphone-duo)
(new page, 9 September 2026); [Apple: Preparing your app for iPhone Duo](https://developer.apple.com/documentation/technologyoverviews/preparing-your-app-for-iphone-duo);
[SwiftUI ReservedRegion](https://developer.apple.com/documentation/swiftui/reservedregion);
[SwiftUI ArrangementView](https://developer.apple.com/documentation/swiftui/arrangementview);
[Apple: iPhone Duo developer page](https://developer.apple.com/iphone-duo/);
[Android: Learn about foldables](https://developer.android.com/develop/ui/compose/layouts/adaptive/foldables/learn-about-foldables);
[Android: Make your app fold aware](https://developer.android.com/develop/ui/compose/layouts/adaptive/foldables/make-your-app-fold-aware);
[Android: Use window size classes](https://developer.android.com/develop/ui/compose/layouts/adaptive/use-window-size-classes);
[Android Developers Blog: detecting a foldable](https://android-developers.googleblog.com/2023/06/detecting-if-device-is-foldable-tablet.html)
(flip cover screens under 600 dp); [MDN: Viewport Segments API](https://developer.mozilla.org/en-US/docs/Web/API/Viewport_segments_API)
and [`env()`](https://developer.mozilla.org/en-US/docs/Web/CSS/env). iPhone Duo APIs are new:
look up the current names in Context7 or Apple's docs before writing code. Not checked against a
primary source: the Android 16 orientation rule and the Samsung cover-screen app settings; confirm
on the live pages before relying on them.
