---
name: appsec-baseline
description: This skill should be used whenever the team builds, changes or reviews any web app, API or backend, so every project meets one current security baseline - OWASP Top 10:2025, OWASP ASVS 5.0 (Level 1 for every app, Level 2 for logins, payments or personal data), browser protection (security headers, CSP, cookies, CSRF), logins to NIST SP 800-63B rev 4 (passkeys, 15-character passwords, breached-password check), safe file uploads and SSRF, failing safely on errors, security logging and alerting, and a threat check at plan time. Omhar and Jazelei build to it; Custodio checks it in every review and in his Quick security check. Triggers on 'security baseline', 'OWASP', 'ASVS', 'security headers', 'CSP', 'CSRF', 'XSS', 'SSRF', 'file upload security', 'login security', 'password rules', 'passkeys', 'MFA', 'session security', 'threat model', 'security logging'.
---

# AppSec Baseline

One baseline for every web app and API the team ships. It sits under Custodio's Hard
Ship-Blockers and five pillars (rate limits, auth on internal routes, CORS, input validation,
idempotency): those stay; this adds what they do not cover.

**Levels (OWASP ASVS 5.0):** every app meets **Level 1**. An app with logins, payments, personal
data or an admin area meets **Level 2**. Name the level in the plan.

**Who:** Bryl writes the threat check into the plan (section 1). Omhar builds the server rules,
Jazelei the browser rules. Custodio checks all of it; each failure is a finding at the severity
shown.

## 1. Threat check at plan time (Bryl, 5 lines in plan.md)

Under the plan's Risks section, answer in one line each (STRIDE, the short form):
who could pretend to be someone else, what could be changed that should not be, what could leak,
what could be flooded or run up a bill, and who could do more than they should. Each answer names
the control that stops it. A plan with logins, payments or personal data is not ready without it.

## 2. Map to OWASP Top 10:2025

| 2025 risk | What it means here | Where it is handled |
|---|---|---|
| A01 Broken Access Control (now includes SSRF) | users reach data or actions they should not; the server fetches a URL the user chose | Custodio pillars 2 and 4, section 6 below |
| A02 Security Misconfiguration | default settings, debug on, open storage, missing headers | sections 3 and 7 |
| A03 Software Supply Chain Failures | packages, build pipeline, what ships | `supply-chain-security` |
| A04 Cryptographic Failures | weak hashing, plain-text secrets, no TLS | sections 4 and 7 |
| A05 Injection | SQL, XSS, command, template | pillar 4, section 3 |
| A06 Insecure Design | no limits, trusting the client, missing threat check | section 1, pillars 1 and 5 |
| A07 Authentication Failures | weak logins and sessions | section 4 |
| A08 Software or Data Integrity Failures | unsigned updates, unsafe deserialization, untrusted CDN scripts | section 3 (SRI), `supply-chain-security` |
| A09 Security Logging & Alerting Failures | attacks nobody sees | section 8 |
| A10 Mishandling of Exceptional Conditions | errors that leak, crash or fail open | section 7 |

## 3. Browser protection (Jazelei builds, Omhar sets the headers)

The three most common weaknesses in the 2025 CWE Top 25 are XSS (#1), SQL injection (#2) and
CSRF (#3).

- **XSS:** let the framework escape output. No `dangerouslySetInnerHTML`, `innerHTML`, `v-html`
  or `eval` on user data; when HTML must be rendered, sanitize it with a maintained sanitizer
  (DOMPurify). No user data in `href`/`src` without allowing only `https:` and `mailto:`. → HIGH.
- **Security headers** on every response:
  - `Content-Security-Policy`: start from `default-src 'self'; object-src 'none'; base-uri 'self';
    frame-ancestors 'none'`, then add only the origins the app needs. Prefer nonces or hashes to
    `'unsafe-inline'` for scripts. → MEDIUM if missing, HIGH on pages with logins or payments.
  - `Strict-Transport-Security: max-age=31536000; includeSubDomains` (add `preload` only when the
    client agrees). → MEDIUM.
  - `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`,
    `Permissions-Policy` turning off what is unused (camera, microphone, geolocation). → LOW.
  - Clickjacking: `frame-ancestors 'none'` (or `X-Frame-Options: DENY`). → MEDIUM.
- **Cookies** holding a session: `HttpOnly`, `Secure`, `SameSite=Lax` (or `Strict`), a `__Host-`
  name prefix where the stack allows. Never a token in `localStorage`. → HIGH.
- **CSRF:** any state-changing request authenticated by cookie needs a CSRF token or a strict
  `Origin` check, on top of `SameSite`. Never change state on `GET`. → HIGH.
- **Third-party scripts:** keep them few; load from a pinned version with Subresource Integrity
  (`integrity=` + `crossorigin`) when served from a CDN. → MEDIUM.

## 4. Logins and sessions (NIST SP 800-63B rev 4, ASVS V6, V7, V9, V10)

Prefer a proven auth provider (Supabase Auth, Clerk, Auth0, NextAuth/Auth.js) to hand-built auth.
Either way, the result must meet:

- **Passwords:** at least **15 characters** when the password is the only factor (at least 8 when
  it is part of MFA); allow at least 64; **no composition rules** (no "one symbol, one number");
  **no forced periodic changes** (force a change only on evidence of compromise); check every new
  password against a list of common and breached passwords; allow password managers, autofill
  and paste; no password hints; no security questions. → HIGH.
- **Storing passwords:** a slow, salted hash (Argon2id, scrypt or bcrypt) via the auth library.
  Never reversible encryption. → CRITICAL.
- **MFA and passkeys:** offer at least one phishing-resistant option (passkeys / WebAuthn) on any
  app with accounts that matter (money, personal data, admin). SMS codes are a restricted method:
  allowed only with another option available. Email must not be used as a login factor (a
  magic link is account recovery, not MFA). Admin accounts: MFA required. → HIGH for admin, MEDIUM
  otherwise.
- **Brute force:** limit failed attempts per account and per IP (Custodio pillar 1), with no
  message that reveals whether the account exists ("Email or password is wrong"). → HIGH.
- **Sessions:** a new session ID after login and after a privilege change; logout ends the
  session on the server; idle and absolute timeouts; "log out everywhere" after a password change.
  → HIGH.
- **Tokens (JWT):** verify the signature with a fixed algorithm (never `alg: none`, never take the
  algorithm from the token), check `exp`, `iss` and `aud`; short access tokens, refresh tokens
  rotated and stored server-side or in an `HttpOnly` cookie. → HIGH.
- **OAuth / social login:** authorization code flow with PKCE, exact redirect URIs, `state` checked.
  → HIGH.
- **Account recovery** is as strong as login: single-use, short-lived reset links; reset ends
  other sessions. → HIGH.

## 5. Authorization (ASVS V8)

Deny by default. Check on the server, on every request: may this user call this action
(function level) **and** touch this record (object level)? Custodio pillar 2 has the details.
Multi-tenant apps: every query is scoped to the tenant; Supabase RLS on every table. → CRITICAL.

## 6. Risky inputs (ASVS V5 File Handling, A01 SSRF)

- **File uploads:** allowlist extensions and check the real file type (magic bytes), cap the size,
  rename to a random name, store outside the web root or in object storage with no execute, serve
  downloads with `Content-Disposition: attachment` and the right `Content-Type`. Images: re-encode
  to strip scripts and metadata. Never parse uploaded SVG or XML as trusted. → HIGH.
- **SSRF:** when the server fetches a URL that came from a user (webhooks, link previews, "import
  from URL"), allow only `https`, resolve the host and block private, loopback, link-local and
  cloud metadata addresses (`169.254.169.254`), re-check after redirects, and set a timeout and a
  size cap. → HIGH (CRITICAL on cloud hosts).
- **Path traversal:** never build a file path from user input; map IDs to paths. → HIGH.
- **Deserialization and templates:** no `eval`, `Function`, `pickle`, YAML `load` or template
  rendering on user input. → CRITICAL.
- **Redirects:** only to relative paths or an allowlist. → MEDIUM.

## 7. Configuration, crypto and errors (A02, A04, A10)

- **Errors fail closed.** On an exception, deny the action, roll back the transaction, and show a
  plain message with a reference ID. No stack traces, SQL or file paths in responses. Every async
  call has error handling; no unhandled promise rejections in server code. → MEDIUM, HIGH when an
  error path skips an auth check.
- **Production settings:** debug off, source maps not public, default credentials changed,
  directory listing off, storage buckets private unless they hold public assets on purpose. → HIGH.
- **Transport:** HTTPS only (TLS 1.2+), HTTP redirects to HTTPS. → HIGH.
- **Crypto:** use the platform's vetted libraries; random values for tokens from a secure source
  (`crypto.randomUUID`, `crypto.getRandomValues`), never `Math.random`; sensitive data encrypted
  at rest where the provider offers it. → HIGH.
- **Secrets:** `secret-safety`.

## 8. Security logging and alerting (A09, ASVS V16)

- **Log** these events with time, user ID (not name or email), IP and result: logins and failures,
  password and MFA changes, permission changes, admin actions, access denied, rate-limit hits,
  payment events, and validation failures on sensitive endpoints. → MEDIUM.
- **Never log** passwords, tokens, keys, full card numbers or personal data beyond an ID. → HIGH.
- **Alert** on a burst of failed logins, a spike in access-denied or 5xx, and any admin action
  from a new location, through whatever the project uses (Sentry, the host's logs, email). Gab
  owns where alerts go. → MEDIUM.
- Logs are kept long enough to investigate (at least 90 days unless the client's policy says
  otherwise) and cannot be edited by the app.

## 9. How Custodio checks it

- **Quick security check (T0, T1):** sections 3 (XSS, cookies, CSRF), 4 (password storage and
  rules), 6 (uploads, SSRF) and 7 (errors fail closed) on the changed files.
- **Full review (T2, T3):** every section, plus the ASVS level named in the plan. Report:
  `ASVS L<n>: <chapters checked> · pass <n> · fail <n>`.
- **Live check:** on a running app, read the response headers and cookie flags
  (`curl -sI <url>`), and try one CSRF and one access-control bypass per sensitive action.

Sources (checked 24 October 2026): [OWASP Top 10:2025](https://owasp.org/Top10/2025/0x00_2025-Introduction/);
[OWASP ASVS 5.0](https://github.com/OWASP/ASVS/tree/master/5.0/en) (17 chapters, May 2025);
[2025 CWE Top 25](https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html);
[NIST SP 800-63B rev 4](https://pages.nist.gov/800-63-4/sp800-63b.html);
[OWASP Secure Headers Project](https://owasp.org/www-project-secure-headers/).
