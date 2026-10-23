---
name: react-native-performance
description: This skill should be used by Android whenever the team builds or reviews a React Native or Expo app, so it starts fast, scrolls at 60 fps, animates smoothly and does not leak memory - the New Architecture (the default since React Native 0.76), Hermes, FlashList v2 for long lists, Reanimated for animations on the UI thread, keeping the JavaScript thread free, image caching, fast startup, memoization through the React Compiler, and profiling on a real mid-range Android phone. The data rules of frontend-data-safety apply too. Triggers on 'React Native performance', 'Expo performance', 'slow app', 'janky scroll', 'FlatList slow', 'FlashList', 'Reanimated', 'Hermes', 'New Architecture', 'app startup time', 'TTI mobile', 'memory leak mobile'.
---

# React Native Performance

A phone app has two threads that matter: the **UI thread** draws, the **JavaScript thread** runs
your code. When the JavaScript thread is busy, taps, scrolls driven by JavaScript and
JavaScript-driven animations stall.

**Who:** Android builds and fixes; Franco checks with `cross-platform-testing` and
`performance-testing`. Severity: dropped frames on the main list or a cold start over about 3 s on a
mid-range Android phone is **P1**; smaller jank is P2.

## 1. The platform

- **New Architecture** (Fabric, TurboModules, bridgeless) is the default since React Native 0.76;
  keep it on. Check every native library supports it before adding it.
- **Hermes** engine on (the default).
- **Expo:** stay on a current SDK; use development builds, not Expo Go, to measure.
- **React Compiler** works with React Native: on for new code (`react-performance`).

## 2. Lists

- **FlashList v2** (`@shopify/flash-list`) for any list that can grow or has rich rows. v2 requires
  the New Architecture (use v1 only on the old one) and needs no size estimates.
- `keyExtractor` with stable IDs; `getItemType` when rows have different layouts, so each type
  recycles its own views.
- Rows are light: no data fetching, no inline heavy computation, images sized and cached.
- Never a `ScrollView` with `.map()` over a long or unbounded list.

## 3. Animations and gestures

- **Reanimated** (with `react-native-gesture-handler`) so animations and gestures run on the UI
  thread in worklets; read and write shared values, not React state, while animating.
- Animate `transform` and `opacity`; avoid animating layout properties on large trees.
- On the New Architecture with Reanimated, React Native's built-in `LayoutAnimation` may do nothing:
  use Reanimated's layout animations instead.
- Respect the system's reduce-motion setting.

## 4. Keep the JavaScript thread free

- No heavy work during a gesture or on a screen transition: wait for the transition to end
  (`InteractionManager.runAfterInteractions`, or the navigation library's transition-end event).
- Large JSON parsing, sorting or filtering: do it on the server, paginate, or split the work.
- Avoid re-render storms (`react-performance`); keep global state stores split so one change does
  not re-render every screen.
- Remove `console.log` from release builds (a Babel plugin), since logging is slow and can leak data.

## 5. Images and network

- An image library with caching and memory limits (`expo-image`), right-sized images from the
  server (not full-size photos scaled down on the phone).
- `frontend-data-safety` applies: one server-data cache (TanStack Query works in React Native),
  no double submits, retries with backoff, reconnects on network change.

## 6. Startup and size

- Measure cold start on a real mid-range Android phone in a release build.
- Load only what the first screen needs; lazy-load the rest of the screens and large libraries.
- Keep the splash screen up only until the first screen can draw.
- Watch the app size: remove unused libraries and assets; ship images in modern formats.

## 7. Memory

- Clean up listeners, timers, subscriptions and sockets on unmount.
- Navigate back and forth through the main screens 10 times; memory should return to its level
  (Android Studio's Memory profiler, Xcode Instruments).

## 8. Profiling and report

- React Native DevTools for JavaScript and React renders; the Performance Monitor for JS and UI
  frame rates; Android Studio profiler and Xcode Instruments for native work. Always on a release
  build and a real device; a simulator on a fast laptop hides problems.

```
RN performance (<device>, release): cold start <s> · main list <fps> · animations UI thread ✓
New Architecture ✓ · Hermes ✓ · FlashList v2 ✓/n/a · memory stable ✓
```

Sources (checked 24 October 2026): [FlashList v2 (Shopify Engineering)](https://shopify.engineering/flashlist-v2);
[FlashList](https://github.com/shopify/flash-list); React Native New Architecture default since
0.76 ([reactnative.dev](https://reactnative.dev/blog)); [React Compiler](https://react.dev/learn/react-compiler/introduction)
(supports React Native); [Reanimated](https://docs.swmansion.com/react-native-reanimated/).
