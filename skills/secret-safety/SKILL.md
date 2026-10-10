---
name: secret-safety
description: This skill should be used whenever the team builds, reviews or verifies code that uses API keys, tokens or other secrets, and before every launch, so no secret reaches the browser or git. Custodio checks it, Omhar builds the server side (backend proxy, server-only env vars), Jazelei keeps secrets out of frontend code. Triggers on 'API key', 'secret', 'token', 'env var', '.env', 'NEXT_PUBLIC', 'VITE_', 'leaked key', 'expose', 'third-party API', 'OpenAI from the browser', 'localStorage token'.
---

# Secret Safety

Keep API keys and secrets on the server and out of git. Source: the user's
"Guidelines for Securing API Keys and Preventing Client-Side Exposure", plus the team's checks.

## Where keys leak

1. **Built JavaScript.** A key left in code during testing gets bundled and served to everyone.
2. **Public env-var prefixes.** These reach the browser: Next.js `NEXT_PUBLIC_*`, Vite `VITE_*`,
   Nuxt `runtimeConfig.public` (or the old `publicRuntimeConfig`), Create React App `REACT_APP_*`,
   Expo `EXPO_PUBLIC_*`. A secret must never carry one.
3. **Browser calling a paid or sensitive API directly** (OpenAI, Stripe secret key, AWS, Twilio,
   email services, a Supabase service key). Anyone can read the key in the Network tab.
4. **Tokens in `localStorage` or `sessionStorage`.** Any script on the page can read them (XSS).
5. **Git.** A committed `.env` stays in history even after it is deleted.

## How to build it (Omhar and Jazelei)

- **Backend proxy.** The browser calls your own endpoint (`POST /api/chat`); the server checks
  the user's session, reads the key from a server-only env var, calls the third party, and
  returns only the data the page needs. Add rate limiting to any proxy that spends money.
- **Server-only env vars:** secrets have no public prefix and are read only in server code
  (API routes, server actions, server components, edge functions).
- **Publishable keys only in the browser,** and only the kinds made for it: Stripe `pk_`,
  Supabase anon key with row-level security on, Google Maps keys restricted by domain.
- **Sessions in cookies** marked `HttpOnly`, `Secure` and `SameSite`, never in `localStorage`.
- **`.gitignore`** lists `.env`, `.env.local`, `.env.*.local`, `.env.production`; commit only a
  `.env.example` with empty values.

## How to check it (Custodio, before launch and in the verify loop)

1. Build the app, then scan the build output (`.next/static`, `dist`, `build`, `out`) and the
   source for key patterns:
   ```
   grep -rEn "AIza[0-9A-Za-z_-]{35}|sk_live_|rk_live_|sk-(proj-)?[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-|ghp_[A-Za-z0-9]{36}|-----BEGIN [A-Z ]*PRIVATE KEY|service_role|SUPABASE_SERVICE_ROLE" <build-folder> src
   ```
   Show only the file and line, never the key itself.
2. List every env var with a public prefix; each must be safe to publish.
3. Find browser code that calls a third-party API with an `Authorization` header or a key.
4. Find tokens written to `localStorage` or `sessionStorage`.
5. Check `.gitignore` covers `.env` files, and run `git log --all --oneline -- '*.env*'` for env
   files ever committed.
6. Source maps are not served in production unless the team chose to.

**Severity:** a secret in the browser bundle, a public-prefixed secret, or a committed secret is
**P0**. Fix: move it to the server, **and tell the user to rotate the key**, since an exposed key
must be treated as stolen. Never paste a found key into a report or the chat.

## After launch (tell the user)

Turn on GitHub secret scanning and push protection, or add a pre-commit scanner such as
gitleaks, so a key is blocked before it is pushed.
