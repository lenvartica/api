# Implemented HTTP API — v0.2.0

Use /v1/docs for the current OpenAPI route listing. Request/response property schemas remain preliminary.

| Path | Methods | Authentication |
|---|---|---|
| /v1/health | GET, HEAD | Public |
| /v1/apis, /v1/apis/{slug} | GET | Public |
| /v1/status, /v1/docs | GET | Public |
| /v1/account, /v1/usage | GET | Session or read-only bearer key |
| /v1/analytics, /v1/monitoring | GET | Session or read-only bearer key |
| /v1/auth/csrf | GET | Public session bootstrap |
| /v1/auth/register, /v1/auth/login | POST | CSRF token |
| /v1/auth/logout | POST | Session + CSRF |
| /v1/keys | GET, POST | Session; POST also CSRF |
| /v1/keys/{id} | DELETE | Owner session + CSRF |
| /v1/keys/{id}/rotate | POST | Owner session + CSRF |
| /v1/tools/uuid | GET | Public |
| /v1/tools/echo | GET, POST, PUT, PATCH, DELETE, HEAD | Public; mutations require CSRF |

## Session example

GET /v1/auth/csrf and retain the cookie. POST JSON login with username/password and X-CSRFToken from the bootstrap response. Django rotates the CSRF token on login: fetch /v1/auth/csrf again before subsequent mutations. Keys are explicitly forbidden from account/key-management operations. Registration JSON fields: username, password1, password2.

## Create key

POST /v1/keys JSON: {"name":"My app","environment":"test","expires_in_days":30,"allowed_origins":[],"allowed_ips":[]}. Environment may be test or live; both access the same current data/read-only scope. Successful creation/rotation returns a secret once with no-store. GET lists metadata without hashes/secrets. DELETE revokes rather than deleting audit references.

## Registry and analytics

Registry filters: q, category, status, version, auth=public|key, free=1, page (50 records/page). Analytics filters: from/to ISO date, path. Dashboard CSV export is /dashboard/?export=csv (unfiltered, latest 10,000 rows); workspace analytics displays filtered history separately.

## Rate limits and errors

Local authenticated read routes: 60/account/rolling minute, with RateLimit headers and Retry-After on rejection. Public routes: 300/IP/fixed minute. Authentication attempts: 20/IP/fixed minute. Public/auth IP identity is stored as a salted hash in quota buckets, not a raw IP. Authenticated quotas remain non-atomic. Cloudflare candidate adds account/IP fixed windows via Durable Objects; it is not live. Typical error codes: 400, 401, 403, 404, 405, 413, 429. Some Django-generated errors use HTML, not a normalized JSON envelope.

## Webhooks

Configure through /workspace/webhooks/. Delivery processing requires the jobs command. Verify X-Decan-Signature equals sha256=HMAC_SHA256(signing_secret, timestamp + '.' + raw_body). Reject stale timestamps, compare signatures constant-time and deduplicate X-Decan-Delivery. Retries reuse delivery identity and receive a new signing timestamp. Up to five attempts, delay 30*2^attempt seconds (max 3600). Secret is derived from protected application secret plus per-hook version; rotating either changes signatures. Do not treat delivery as exactly-once.
