---
name: cloud-and-privacy
description: This skill should be used whenever the team deploys, hosts or reviews where an app runs and what data it keeps - cloud accounts and access (Vercel, Supabase, AWS, GCP, Azure), infrastructure as code, containers and Kubernetes (OWASP Kubernetes Top 10, 2025), storage buckets, backups and recovery, monitoring, email domain records (SPF, DKIM, DMARC), and privacy and payment rules (GDPR, Singapore PDPA, Philippines Data Privacy Act, PCI DSS 4.0.1 for card payments). Gab builds and runs it; Custodio checks it; Omhar follows the data rules. Triggers on 'deploy', 'hosting', 'cloud security', 'IAM', 'Terraform', 'Docker', 'container security', 'Kubernetes', 'S3 bucket', 'backups', 'disaster recovery', 'SPF', 'DKIM', 'DMARC', 'email deliverability', 'GDPR', 'PDPA', 'Data Privacy Act', 'privacy policy', 'personal data', 'PCI', 'card payments', 'Stripe checkout'.
---

# Cloud and Privacy

Where the app runs, and what it keeps about people. Most breaches of small apps are a public
bucket, a leaked cloud key, or data kept that nobody needed.

**Who:** Gab owns sections 1 to 3 and 5; Omhar follows section 4 when designing data; Custodio
checks everything. Severity is shown on each rule.

## 1. Cloud accounts and access

- **Least privilege:** each person, service and CI job gets its own identity with only the access
  it needs. No shared root or owner logins for daily work; MFA on every human account, hardware
  keys or passkeys for owners. → CRITICAL for root use without MFA.
- **No long-lived keys** where the platform offers something better (OIDC from CI, workload
  identity, short-lived tokens). Keys that must exist are rotated and scoped. → HIGH.
- **Separate environments:** production data and keys never in development or preview builds;
  preview deployments protected when they reach real data. → HIGH.
- **Storage buckets private by default;** public only for public assets, on purpose. Signed URLs
  for user files. → CRITICAL for a public bucket with private data.
- **Databases** not reachable from the internet except through the app or the provider's secured
  endpoint; Supabase RLS on every table (Custodio Hard Ship-Blocker 1). → CRITICAL.
- **Infrastructure as code** (Terraform, Pulumi, CloudFormation) reviewed like code and scanned
  (`checkov` or `trivy config`) before apply. No secrets in IaC files or state committed to git.
  → HIGH.
- **Spending limits and budget alerts** on every paid service (also a defense against abuse).
  → MEDIUM.

## 2. Containers and Kubernetes

- **Images:** small base image (distroless, `-slim` or Alpine), pinned by digest for production,
  rebuilt for security updates, scanned (`trivy image`). Run as a non-root user, read-only root
  filesystem where possible, no secrets baked into layers. → HIGH.
- **Kubernetes** (OWASP Kubernetes Top 10, 2025), when the project uses it:

| Risk | The rule |
|---|---|
| K01 Insecure Workload Configurations | non-root, no privileged containers, drop capabilities, resource limits |
| K02 Overly Permissive Authorization Configurations | RBAC least privilege; no `cluster-admin` for apps |
| K03 Secrets Management Failures | an external secret store or encrypted secrets; never secrets in images or plain manifests |
| K04 Lack Of Cluster Level Policy Enforcement | admission policies (Pod Security Standards, Kyverno or OPA) |
| K05 Missing Network Segmentation Controls | network policies: deny by default between namespaces |
| K06 Overly Exposed Kubernetes Components | API server, dashboards and kubelets not public |
| K07 Misconfigured And Vulnerable Cluster Components | supported versions, patched nodes |
| K08 Cluster To Cloud Lateral Movement | pods cannot reach the cloud metadata endpoint or use node credentials |
| K09 Broken Authentication Mechanisms | SSO for humans, short-lived tokens, no shared kubeconfigs |
| K10 Inadequate Logging And Monitoring | audit logs on and kept |

  For a small client app, a managed platform (Vercel, Netlify, Cloud Run, Fly, Railway) is usually
  safer than running Kubernetes at all; say so at plan time.

## 3. Backups, recovery and monitoring

- **Backups** of every database and user-file store, automatic, kept off the primary account or
  region where possible, and **tested by restoring** at least once before launch. Write down how
  long a restore takes and how much data could be lost. → HIGH for apps holding client data.
- **Monitoring and alerts:** uptime check, error tracking (Sentry or the host's), and the security
  alerts from `appsec-baseline` section 8, going to someone who will see them. → MEDIUM.
- **Incident plan, one page:** who to call, how to rotate every key, how to take the app offline,
  how to tell users and the regulator (section 4 deadlines). → MEDIUM.

## 4. Privacy (personal data)

Applies whenever the app stores anything about a person: name, email, phone, location, photos,
health, payment or usage tied to someone.

- **Collect only what the feature needs**, and say why in the privacy notice. → MEDIUM.
- **Know which law applies** (ask in the grill; it is a fact about the client, not a guess):
  - **EU or UK users:** GDPR. A lawful basis for each use; data-subject rights (access, correct,
    delete, export); a processing agreement with each provider; breach notice to the regulator
    within 72 hours.
  - **Singapore:** PDPA. Consent and purpose; a Data Protection Officer contact; breach notice
    to the PDPC within 3 calendar days once it is assessed as notifiable.
  - **Philippines:** Data Privacy Act of 2012 (RA 10173). Consent and proportionality; breach
    notice to the National Privacy Commission within 72 hours for qualifying breaches.
  - Other countries: name the law in the plan and check it; do not guess.
  Notice deadlines and details are summaries: confirm the current rule with the client's legal
  adviser before launch.
- **User rights built in:** a way to export and delete an account and its data (and delete it
  from backups on their normal schedule). → MEDIUM, HIGH under GDPR.
- **Retention:** each kind of data has a keep-for period; delete or anonymize after it. → LOW.
- **Encryption at rest** for personal data (the provider's default is usually enough; turn it on
  where it is optional). Sensitive data (health, IDs, financial) encrypted at the field level
  where practical. → HIGH for sensitive data.
- **Cookies and tracking:** consent before non-essential cookies where the law requires it
  (EU/UK always); the analytics setup matches the banner. → MEDIUM.

## 5. Card payments (PCI DSS 4.0.1)

- **Never let card numbers touch the client's servers.** Use the payment provider's hosted
  checkout (a full redirect, e.g. Stripe Checkout) or its embedded fields. That keeps the client
  on the shortest questionnaire (SAQ A).
- With a full redirect, the payment page belongs to the provider. With an embedded form (iframe),
  the January 2025 SAQ A requires the merchant to confirm the page is protected against malicious
  scripts: either apply the techniques of requirements 6.4.3 and 11.6.1 (an inventory of every
  script on the page, a strict CSP, and a way to detect changes), or get written confirmation
  from the PCI-compliant provider. Prefer the full redirect. → HIGH.
- Card data, CVV or full card numbers are never logged or stored. → CRITICAL.
- Webhooks from the provider are signature-checked and deduped (Custodio pillar 5). → CRITICAL.

## 6. Email domain records

For every domain the app sends email from (receipts, password resets, newsletters):

- **SPF** listing only the services that send for the domain.
- **DKIM** signing turned on at the email provider.
- **DMARC** published, starting at `p=none` with reports, moving to `quarantine` or `reject` once
  the reports are clean. Gmail and Yahoo require SPF, DKIM and DMARC from bulk senders (5,000+
  messages a day to their users); everyone should have them so nobody can send mail that looks
  like it came from the client. → MEDIUM, HIGH for apps that send password resets.
- Password-reset and login emails never contain the password, and their links expire.

## 7. How Custodio checks it

- **Before launch (every public app):** sections 1, 3, 5 (if payments) and 6, plus the privacy
  items in section 4 that apply. Report each as pass or fail with evidence (a screenshot of the
  setting, a DNS lookup, a command output).
- **Full review:** all sections that apply. Live checks: `dig TXT <domain>` and
  `dig TXT _dmarc.<domain>` for email, a request to every storage URL without credentials,
  `trivy image` on containers.

Sources (checked 24 October 2026): [OWASP Kubernetes Top 10 (2025)](https://kubernetes-top10.owasp.org/);
[PCI DSS 4.0.1 SAQ A changes, January 2025](https://blog.report-uri.com/pci-dss-4-0-1-saq-a-and-client-side-security-a-plain-english-faq/)
and [Adyen SAQ A eligibility](https://docs.adyen.com/development-resources/pci-dss-compliance-guide/saq-a-eligibility);
GDPR Article 33 (72-hour breach notice); Singapore PDPA (Part 6A, data breach notification);
Philippines RA 10173 and NPC Circular 16-03; [Google email sender guidelines](https://support.google.com/a/answer/81126).
