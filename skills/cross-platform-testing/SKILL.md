---
name: cross-platform-testing
description: This skill should be used by Franco (and Android for mobile apps) whenever a build has screens, so it works for real users on their own browsers, devices and settings - end-to-end tests on Chromium, Firefox and WebKit (Safari's engine) plus phone sizes, screenshot comparisons that catch unwanted visual changes, real-device checks, slow and offline network, languages, long text, right-to-left scripts and time zones, and mobile app end-to-end tests with Maestro (default) or Detox (pure React Native). Triggers on 'cross-browser', 'Safari', 'Firefox', 'works on my machine', 'device testing', 'responsive testing', 'visual regression', 'screenshot test', 'mobile testing', 'Maestro', 'Detox', 'Appium', 'BrowserStack', 'offline', 'i18n testing', 'localization testing', 'time zone bug'.
---

# Cross-Platform Testing

Users do not all run Chrome on a laptop. Safari on iPhone, a mid-range Android phone, another
language, another time zone and a bad connection each break different things.

**Who:** Franco for web and PWAs; Android for mobile apps, with Franco checking the result.
Severity: broken on a browser or device in the plan's support list is **P1** (P0 on the main
journey); a visual difference nobody planned is P2.

## 1. Support list (in the plan)

Bryl's plan states what is supported. Default for a web app:
- Latest 2 versions of Chrome, Edge, Firefox and Safari (desktop), Safari on iOS and Chrome on
  Android.
- Widths 320, 390, 768, 1280 and 1440.
- Change the default only from the client's analytics or audience (`brief.md`).

## 2. Browsers with Playwright

In `playwright.config.ts`, run the end-to-end suite on all three engines and phone presets:

```ts
projects: [
  { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
  { name: 'firefox',  use: { ...devices['Desktop Firefox'] } },
  { name: 'webkit',   use: { ...devices['Desktop Safari'] } },
  { name: 'mobile-safari', use: { ...devices['iPhone 14'] } },
  { name: 'mobile-chrome', use: { ...devices['Pixel 7'] } },
],
```

- Every goal spec (`goal-check`) and the high-risk paths (`test-strategy`) run on every project;
  the rest at least on Chromium and WebKit.
- WebKit in Playwright is close to Safari but not identical: before launch, check the main
  journey once on a real iPhone (the user's own phone, or a device cloud such as BrowserStack
  when the project has one).
- Known trouble spots to look at on WebKit and iOS: date and time inputs, `100vh` with the
  address bar (use `svh`/`dvh`), sticky and fixed elements with the keyboard open, autoplay,
  `position: sticky` inside overflow containers, and clipboard and file APIs.

## 3. Screenshot comparisons (visual regression)

For screens the user approved (the mockup) or that must not drift:

```ts
await expect(page).toHaveScreenshot('booking-pick-time.png', { fullPage: true, maxDiffPixelRatio: 0.01 });
```

- Take the baseline screenshots once the screen is approved, commit them, and compare on every
  run. Hide or freeze what changes on its own (dates, animations, random data) with `mask` and
  `animations: 'disabled'`.
- Screenshots differ between operating systems: create and compare them in the same environment
  (CI, or a Docker image of Playwright), never one developer's laptop against CI.
- A difference is either a bug (finding) or an intended change (update the baseline with
  `--update-snapshots` and say so in the report).

## 4. Network, settings and locales

- **Slow and offline:** run the main journey on Slow 4G; then go offline mid-flow: the app shows
  a clear message, keeps what the user typed, and recovers when the connection returns. Double
  submits while slow do not create duplicates (Custodio pillar 5).
- **User settings:** dark mode, reduced motion, 200% zoom, a large system font
  (`accessibility-testing` covers these in depth).
- **Languages and text:** when the app has more than one language, test each: no missing
  translations, the longest language does not break buttons (German, Finnish), right-to-left
  layout (Arabic, Hebrew) mirrors correctly, dates, numbers and currencies formatted for the
  locale. Even single-language apps get one test with very long names and emoji.
- **Time zones:** run the date-related tests with two time zones (`TZ=Asia/Manila` and
  `TZ=America/Los_Angeles` in CI); bookings, deadlines and "today" behave the same; times are
  stored in UTC and shown in the user's zone.

## 5. Mobile app end-to-end tests

- **Maestro** by default (simple YAML flows, iOS and Android, works with React Native, Flutter and
  native, no app changes):

  ```yaml
  appId: com.client.app
  ---
  - launchApp
  - tapOn: "Book a cleaning"
  - tapOn: "Deep clean"
  - assertVisible: "Pick a time"
  ```

  Run with `maestro test .maestro/`.
- **Detox** when the app is pure React Native and the team wants tests that wait on the app's own
  activity (lowest flakiness for that case).
- **Appium** only when the client already runs it or needs a language other than JavaScript.
- Run on an iOS simulator and an Android emulator in CI; before a store release, run the main
  flows on at least one real mid-range Android phone and one real iPhone (own devices or a device
  cloud). Test: install fresh, upgrade from the last version, background and resume, rotation,
  permission denied, push notification tapped, deep link opened.
- **Foldables:** apps that run on phones also pass the pose matrix in `foldable-and-dual-screen`
  section 7 (closed, open, book, tabletop, fold mid-task), on emulators and one real foldable.

## 6. Report

```
Cross-platform: browsers chromium ✓ firefox ✓ webkit ✓ · phones iPhone ✓ Pixel ✓ · real iPhone ✓/not run
Visual: <n> screens compared, <n> differences (<n> bugs, <n> updated) · Offline ✓ · Locales <list> ✓ · TZ ✓
Mobile E2E (Maestro|Detox): iOS ✓ Android ✓ · real devices: <which or not run>
```

Sources (checked 24 October 2026): [Playwright projects and devices](https://playwright.dev/docs/test-projects);
[Playwright visual comparisons](https://playwright.dev/docs/test-snapshots);
[Maestro](https://maestro.dev) and [Maestro vs Appium vs Detox 2026](https://codersera.com/blog/maestro-vs-appium-vs-detox-2026/amp/)
(vendor comparisons; flakiness figures are the vendors' own claims).
