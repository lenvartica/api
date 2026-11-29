# Implemented API

All API routes have no trailing slash and return JSON. Public GET routes: /v1/health, /v1/status, /v1/apis, /v1/apis/{slug}, /v1/docs. Private GET routes: /v1/account, /v1/usage.

Private routes accept `Authorization: Bearer YOUR_TEST_KEY` or a logged-in session. The development quota is 60 authenticated requests per rolling minute per account. 429 responses include Retry-After, RateLimit-Limit, RateLimit-Remaining and RateLimit-Reset. Quota checks are not distributed/atomic.

Website registration and session login are HTML forms at /register/ and /login/. Logout is POST /logout/. Key creation, revocation and rotation are session-protected POST actions at /dashboard/. There are no JSON /v1/auth or /v1/keys endpoints in this release.

The playground executes real same-origin GET requests. It does not support arbitrary outbound destinations, header editors or request bodies. Status pages explicitly identify administrator-controlled lifecycle labels, not measured uptime. The OpenAPI reference is preliminary and does not include complete response schemas.
