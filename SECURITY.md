# Security Policy

## Supported versions

| Version | Supported |
|---------|-----------|
| `main` / `master` | ✅ Actively supported |
| Release branches | ✅ Until superseded |
| Older releases | ❌ No security updates |

## Reporting a vulnerability

**Do not file a public GitHub issue for security vulnerabilities.**

Report vulnerabilities by emailing **security@sportsos.app** with:

1. A description of the vulnerability and its potential impact.
2. Steps to reproduce (proof-of-concept, if available).
3. The affected component(s) and version(s).
4. Your contact information for follow-up.

You will receive an acknowledgment within **48 hours** and a full response within **7 days**.

## What to expect

- We will confirm the vulnerability and its severity.
- We will work to release a fix as quickly as the severity demands.
- We will credit you in the release notes (unless you prefer otherwise).
- We ask that you give us reasonable time to patch before public disclosure (coordinated disclosure).

## Scope

In scope for responsible disclosure:

- Authentication and authorization bypasses (RBAC, scope leakage)
- Payment / financial data exposure or manipulation
- Cross-tenant data access (scope isolation failures)
- SQL injection, XSS, CSRF, SSRF
- Secrets or credentials exposed in code or events
- AI/EOS bypassing domain invariants or RBAC
- Dependency vulnerabilities with exploitable impact

Out of scope:

- Denial-of-service attacks
- Vulnerabilities requiring physical access to a device
- Social engineering
- Issues in third-party services we integrate but do not control

## Our commitments

SportsOS follows OWASP secure-development guidelines. We:

- Never expose secrets in code, logs, or event payloads
- Validate and sanitize all input at system boundaries
- Enforce RBAC + scope isolation on every operation
- Rate-limit sensitive endpoints
- Sanitize uploaded files before storage
- Audit all sensitive actions
