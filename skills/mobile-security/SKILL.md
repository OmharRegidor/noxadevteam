---
name: mobile-security
description: This skill should be used whenever the team builds or reviews a mobile app (React Native, Expo, Flutter, native iOS or Android) or a PWA, so it meets the OWASP Mobile Top 10 (2024) and the OWASP MASVS control groups (storage, crypto, auth, network, platform, code, resilience, privacy). Covers secrets that must never ship in the app, secure on-device storage (Keychain, Keystore, SecureStore), transport and certificate pinning decisions, deep links and WebViews, biometric login done on the server's terms, release builds, app-store privacy labels, and PWA service-worker and storage rules. Android builds and reviews to it; Custodio checks the server side and the shared rules. Triggers on 'mobile security', 'React Native security', 'Expo security', 'iOS security', 'Android security', 'MASVS', 'OWASP Mobile', 'certificate pinning', 'Keychain', 'Keystore', 'SecureStore', 'deep link', 'WebView', 'jailbreak', 'root detection', 'PWA security'.
---

# Mobile Security

**The one fact that shapes everything:** anyone can download the app and take it apart. Every
string, key and rule inside the app bundle is public, and any check the app does on the phone can
be skipped. Real security lives on the server (`appsec-baseline`); the app protects the user's
data on their own device and in transit.

**Who:** Android builds and reviews to this skill. Custodio checks the API the app talks to, and
the shared rules (sections 1 and 2). Severity is shown on each rule.

## 1. OWASP Mobile Top 10 (2024)

| Risk | The rule | Severity |
|---|---|---|
| M1 Improper Credential Usage | No API keys, secrets or service accounts in the app, its config or `EXPO_PUBLIC_*`/`.env` values bundled into it. Paid or private APIs are called through the team's server (`secret-safety`). | CRITICAL |
| M2 Inadequate Supply Chain Security | `supply-chain-security` for npm, CocoaPods, Gradle and pub packages; SDKs (analytics, ads, crash reporting) reviewed for what data they collect. | HIGH |
| M3 Insecure Authentication/Authorization | The server decides who may do what; the app only shows or hides screens. Biometrics unlock a token stored in secure storage; they never replace the server login. | CRITICAL when the app enforces access |
| M4 Insufficient Input/Output Validation | Validate on the server; on the device, treat deep-link parameters, push payloads, QR codes and clipboard data as untrusted. | HIGH |
| M5 Insecure Communication | HTTPS only: iOS App Transport Security on with no broad exceptions; Android `usesCleartextTraffic="false"` and a network security config. | HIGH |
| M6 Inadequate Privacy Controls | Collect only what the feature needs; ask for permissions at the moment they are used, with a reason; match the App Store privacy label and Google Play data safety form to reality. | MEDIUM, HIGH for undisclosed collection |
| M7 Insufficient Binary Protections | Release builds minified (Hermes bytecode or R8/ProGuard); no debug menus or dev servers in release; obfuscation and tamper checks only for apps with real money or IP at stake. | MEDIUM |
| M8 Security Misconfiguration | Release builds not debuggable (`android:debuggable` false), `allowBackup` off or limited for sensitive data, exported Android components reviewed, no test endpoints in release. | HIGH |
| M9 Insecure Data Storage | Tokens and secrets only in iOS Keychain / Android Keystore (`expo-secure-store`, `react-native-keychain`, `flutter_secure_storage`). Never `AsyncStorage`, `SharedPreferences`, `UserDefaults` or plain files for tokens or personal data. Nothing sensitive in logs, screenshots of sensitive screens hidden in the app switcher where the platform allows. | HIGH |
| M10 Insufficient Cryptography | Use the platform crypto APIs or a vetted library; no home-made encryption; no keys hardcoded in the app. | HIGH |

## 2. MASVS control groups (what to verify)

- **MASVS-STORAGE:** sensitive data stored only in secure storage, and not leaked to logs,
  backups, the clipboard, keyboard caches or notifications.
- **MASVS-CRYPTO:** platform crypto, keys in the Keystore/Keychain, secure random numbers.
- **MASVS-AUTH:** server-side auth with short-lived tokens and refresh; biometrics bound to a
  Keychain/Keystore item, not a yes/no check in JavaScript; step-up auth for sensitive actions.
- **MASVS-NETWORK:** TLS everywhere. **Certificate pinning** only when the app handles money or
  very sensitive data and the team can ship updates fast (a pinned certificate that expires breaks
  every installed app); pin the public key, keep a backup pin, and plan the rotation.
- **MASVS-PLATFORM:** deep links and universal/app links verified (Apple
  `apple-app-site-association`, Android `assetlinks.json`) so another app cannot catch them;
  every deep-link handler re-checks the user's session and permission. WebViews: JavaScript and
  file access off unless needed, only your own HTTPS origins, no `addJavascriptInterface` or
  bridge exposed to remote content.
- **MASVS-CODE:** a minimum OS version still getting security updates, dependencies up to date,
  forced-update path for critical fixes, all input from outside the app validated.
- **MASVS-RESILIENCE:** root/jailbreak detection, tamper and debugger checks: only for banking,
  payments, games with paid items or DRM, and always as a speed bump, never as the security.
- **MASVS-PRIVACY:** data minimization, clear consent, the user can see and delete their data
  (`cloud-and-privacy` section 4), third-party SDK data disclosed.

## 3. PWAs

- Served over HTTPS with the `appsec-baseline` headers; the service worker's scope as narrow as
  possible; never cache authenticated API responses or pages with personal data in the service
  worker cache unless they are cleared on logout.
- Tokens follow the web rules (`HttpOnly` cookies), not `localStorage`.
- Push notifications carry no sensitive content; the app fetches it after opening.

## 4. Release checklist (Android, before every store release)

- [ ] No secrets in the bundle: search the built app (`unzip` the APK/AAB or IPA and search the
      strings for key prefixes); `secret-safety` scan passes. → CRITICAL
- [ ] Release build: not debuggable, minified, no dev menu, no source maps uploaded publicly
      (upload them privately to the crash reporter only).
- [ ] Network: no cleartext, no broad ATS exceptions.
- [ ] Storage: tokens only in secure storage.
- [ ] Deep links verified and each handler checks auth.
- [ ] Permissions: only what is used; privacy label and data safety form match.
- [ ] Server side passed Custodio's review.

## 5. How the check runs

- **Android** runs sections 1 to 4 on mobile work and reports each finding in the normal table.
- **Custodio** checks M1, M3 and M4 from the server side and section 4's secret scan.
- When the team has no device lab, say which checks were done on the code only.

Sources (checked 24 October 2026): [OWASP Mobile Top 10 (2024)](https://owasp.org/www-project-mobile-top-10/);
[OWASP MASVS](https://mas.owasp.org/MASVS/) (control groups from the official site; see it for
the current version and each control's wording); [OWASP MASTG](https://mas.owasp.org/MASTG/) for
test steps.
