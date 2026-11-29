# Security status — development only

No production security certification or completed audit is claimed.

Implemented: Django password/session/CSRF handling; owner checks; staff-only publication; API key hash-only storage; revocation/expiry and read-only scope; optional origin/IP restrictions; sanitized Markdown and escaped templates; ORM queries; bounded JSON memory setting; pinned public-only allowlisted HTTPS webhook transport with TLS hostname verification, no redirects or arbitrary user headers; metadata-only usage records; no saved credentials; no-store private pages and API responses; request IDs; local public/auth throttling.

Remaining: atomic per-account local quotas, production brute-force controls/Turnstile/WAF evaluation, Cloudflare gateway runtime and bypass testing, D1 compatibility, strict CSP without inline scripts, HSTS rollout after TLS verification, email verification/recovery, account erasure and reviewed legal policies. XSS hardening must include reviewing all future rendered content; Markdown sanitizer currently strips unsupported tags and unsafe protocols.

Local quota counters for public/auth requests use atomic conditional updates, failing closed on SQLite contention. Authenticated rolling-minute quotas still count request logs before recording and can overshoot under concurrency. Gateway quotas use DO transactions but have only type/bundle validation, not runtime/load verification. Gateway windows are minute/hour/day/30 days, not calendar-month billing.

Only a configured EDGE_SHARED_SECRET allows the app to trust CF-Connecting-IP forwarding. Configure the same strong secret in the gateway and Python Worker. Keep the Python service off public routes/Workers.dev in production; otherwise gateway enforcement can be bypassed. /internal/identity requires that secret and is blocked by the public gateway.

Webhook DNS is revalidated at each attempt and the TLS socket connects to a validated public IP while verifying the original hostname. Exact hostname allowlist is controlled by the operator; developers cannot add hosts. Mocked transport tests do not establish successful internet delivery. Run one delivery job runner; no concurrent delivery leasing is implemented. SECRET_KEY rotation invalidates derived webhook signing secrets, so coordinate consumer updates. The socket transport is not a Cloudflare Python runtime implementation.

run_jobs deletes usage/audit data older than 30 days when actually scheduled. Monitoring records, incidents, deliveries and quota metadata need a complete production retention policy. Staff may edit/manage data through Django admin; use separate privileged accounts and optional Cloudflare Access. No shared admin credentials exist. Backups contain sensitive personal data and must be access-controlled.
