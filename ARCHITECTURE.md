# Architecture

## Request flow

Browser -> React Router/SSR -> Cloudflare Worker

API requests:
Browser -> `/api/v1/*` -> Hono -> validated service -> Cloudflare bindings

Playground:
Browser -> Hono execution endpoint -> URL policy -> outbound fetch -> bounded response -> sanitized JSON

## Data boundaries

D1 stores relational catalog and workspace metadata.

KV is reserved for cache/configuration.

R2 is reserved for documents, exports and assets.

Queues carry asynchronous verification work.

Cron schedules verification jobs.

## Security boundary

All user-controlled outbound destinations are untrusted.

The execution service must:
1. Parse URL.
2. Enforce allowed protocols.
3. Reject embedded credentials.
4. Reject private/internal destinations.
5. Apply quotas and timeouts.
6. Revalidate redirects.
7. Limit response size.
8. Redact sensitive headers.
9. Avoid logging credentials/body content.

Production hardening must include a conservative IPv6/private-address strategy and DNS rebinding protection appropriate to the Cloudflare runtime.
