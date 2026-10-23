---
name: supply-chain-security
description: This skill should be used whenever the team adds or updates a package, sets up or changes a build pipeline (GitHub Actions or another CI), or prepares a release, so what goes into the app and how it is built cannot be poisoned - OWASP Top 10:2025 A03 Software Supply Chain Failures and the OWASP Top 10 CI/CD Security Risks. Covers choosing packages safely (including names an AI suggested that may not exist), lockfiles and pinned versions, install scripts, dependency scanning, an SBOM, update bots, protected branches, least-privilege pipeline tokens, pinned actions, keyless deploys with OIDC, secret scanning, and checked build outputs. Custodio checks it; Gab builds the pipeline side; Omhar and Jazelei follow it when adding packages. Triggers on 'dependency', 'npm install', 'add a package', 'supply chain', 'SBOM', 'lockfile', 'dependabot', 'renovate', 'GitHub Actions', 'CI/CD security', 'pipeline security', 'secret scanning', 'typosquatting'.
---

# Supply Chain Security

Most of an app's code was written by someone else, and the pipeline that builds it can be
attacked like the app itself. OWASP moved this to #3 in the Top 10:2025 (A03 Software Supply
Chain Failures).

**Who:** anyone adding a package follows section 1. Gab owns sections 3 and 4. Custodio checks
all of it, at the severity shown.

## 1. Adding a package (every builder)

Before `npm install <pkg>` (or pip, cargo, gem):

1. **It must exist and be the right one.** Check the exact name on the registry: publisher,
   weekly downloads, age, repository link, last release. AI tools sometimes suggest package names
   that do not exist or look like popular ones; attackers register those names. A brand-new or
   rarely downloaded package with a name close to a popular one is a stop. → HIGH.
2. **Prefer what is already there**: the platform, the framework, or a package the project
   already uses (`code-reuse-auditor`). Every package added is code you now ship.
3. **Install scripts:** check whether it runs `preinstall`/`postinstall` scripts; a package that
   runs scripts for no clear reason is a stop. → HIGH.
4. **Licence** fits a commercial project (MIT, Apache-2.0, BSD, ISC). A copyleft licence (GPL,
   AGPL) needs the user's approval. → MEDIUM.
5. A new dependency is something the plan must approve (`hands-off-build`).

## 2. Keeping packages safe (every project)

- **Lockfile committed** (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `poetry.lock`) and
  CI installs from it exactly (`npm ci`, `pnpm install --frozen-lockfile`). → HIGH if missing.
- **No wildcard or `latest` versions** in `package.json`. → MEDIUM.
- **Scan for known vulnerabilities** on every build: `npm audit --omit=dev` (or
  `pnpm audit`, `pip-audit`, `osv-scanner`). Critical or high in a production dependency is a
  finding for its owner: update, replace, or record why it cannot be reached. → severity of the
  advisory.
- **Update bot** on (Dependabot or Renovate), grouped and weekly, so fixes arrive without a
  manual hunt. Gab sets it up. → LOW.
- **SBOM** for client deliveries and anything regulated: generate a CycloneDX or SPDX list of
  every component at release (`npx @cyclonedx/cyclonedx-npm --output-file sbom.json`, or the
  registry's own `npm sbom`). → LOW, MEDIUM when the client asks for one.
- **Remove what is unused** (`dead-code-detector` covers unused imports; check for unused
  dependencies with `npx depcheck` or `knip`).

## 3. The build pipeline (Gab) — OWASP Top 10 CI/CD Security Risks

| Risk | The rule | Severity |
|---|---|---|
| CICD-SEC-1 Insufficient Flow Control | `main` is protected: changes go through a pull request with at least one review and passing checks; no direct pushes, no force pushes | HIGH |
| CICD-SEC-2 Inadequate Identity and Access Management | each person and bot has its own account with the least access; remove people who left | HIGH |
| CICD-SEC-3 Dependency Chain Abuse | section 2; installs from the lockfile only; private package names reserved on the public registry when the project uses private packages | HIGH |
| CICD-SEC-4 Poisoned Pipeline Execution | workflows triggered by pull requests from forks never get secrets; never `pull_request_target` with a checkout of the fork's code; never run user-controlled text (titles, branch names) in a shell step without quoting it through an env var | CRITICAL |
| CICD-SEC-5 Insufficient Pipeline-Based Access Controls | `permissions:` set at the top of every workflow, defaulting to `contents: read`, widened per job only where needed | HIGH |
| CICD-SEC-6 Insufficient Credential Hygiene | deploy to cloud with OIDC instead of long-lived keys where the host supports it; secrets only in the CI's secret store, scoped to the environment; secret scanning on (GitHub push protection, or `gitleaks` in CI) | CRITICAL for a leaked key |
| CICD-SEC-7 Insecure System Configuration | self-hosted runners only for private repos and never shared with public ones; runner images kept updated | HIGH |
| CICD-SEC-8 Ungoverned Usage of 3rd Party Services | third-party actions pinned to a full commit SHA (not a tag), from trusted publishers; review app and integration permissions | HIGH |
| CICD-SEC-9 Improper Artifact Integrity Validation | build once, deploy that same artifact; record the commit it came from; sign or attest releases when the platform supports it (GitHub artifact attestations, npm provenance) | MEDIUM |
| CICD-SEC-10 Insufficient Logging and Visibility | keep CI and deploy logs; alert on failed deploys and on changes to branch protection or secrets | MEDIUM |

## 4. What ships (Gab, Custodio)

- The build output holds no secrets, `.env` files, source maps meant to be private, or test
  fixtures (`secret-safety` has the scan). → CRITICAL for secrets.
- Container images: see `cloud-and-privacy` section 2.
- Releases are reproducible from a tag: the same commit and lockfile give the same build.

## 5. How Custodio checks it

- **Quick security check:** section 1 for any package this run added, and `npm audit` (already
  his check 5).
- **Full review:** sections 1 to 4. For CI, read every workflow file: `permissions:`, triggers
  (`pull_request_target`, `workflow_run`), pinned actions, secret use, and shell steps that
  interpolate `${{ github.event.* }}` directly.

Sources (checked 24 October 2026): [OWASP Top 10:2025](https://owasp.org/Top10/2025/0x00_2025-Introduction/)
(A03); [OWASP Top 10 CI/CD Security Risks](https://owasp.org/www-project-top-10-ci-cd-security-risks/);
[GitHub Actions security hardening](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions).
