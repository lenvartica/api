# Security

Development only. No audit or production readiness certification is claimed.

Implemented: Django password hashing/validation; CSRF/session checks; user ownership on keys and saved requests; hashed cryptographically generated secrets; key revocation/expiry; no external proxy; template escaping; ORM parameterization; CSP, nosniff and referrer headers; no auth values or request bodies in usage records.

Not implemented: distributed atomic rate limiting, login/registration abuse throttles, Turnstile, WAF configuration, Cloudflare Access, email verification/reset, automated retention, account deletion, advanced audit access controls, input body caps at the gateway, comprehensive production dependency/runtime audits. The Django admin permits staff database edits and records its own change history, but is not the requested premium custom admin.

Local quota is a database count before request recording, so concurrent requests can exceed it. Do not use it as a production security boundary. Public routes are not locally throttled. Test keys currently have one fixed read-only scope. No live keys or granular permission registry exist.

Logs are stored until manually purged. Before production configure an approved retention period and scheduled deletion. Admin access is enforced by Django staff permissions, not a hidden URL. Create admins interactively; never share development passwords.
