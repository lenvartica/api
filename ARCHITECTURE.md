# Architecture

## Running development topology

Browser → Django middleware → view → ORM → SQLite

Server-rendered templates use inline CSS and small progressive JavaScript for playground execution. The playground does not proxy arbitrary destinations; its selector contains predefined routes to this app. API keys grant read-only identity and usage access. Dashboard mutations require a logged-in session plus CSRF token.

## Request lifecycle

Request → security/session/CSRF/auth middleware → route → method check → key/session authorization when required → local quota check → handler → usage recording → security headers and request ID.

## Proposed Cloudflare topology (not provisioned)

Browser → Cloudflare edge/gateway → service binding → Python Worker WSGI → Django → django-cf → D1

A TypeScript gateway with Durable Objects should enforce consistent quotas and anonymous abuse controls. KV/R2/Queues/AI should only be added when an implemented feature needs them. Current code has no such bindings or services. Django D1 ORM compatibility and migrations must pass isolated staging tests before selection is final.

## v0.2 dependencies and execution

Templates → workspace/forms → models → SQLite. JSON routes → api_management → authorization → quota/ORM. Monitoring/jobs → in-process Django handlers → MonitorCheck; webhook jobs → HMAC signing → pinned public HTTPS transport → Delivery records. Markdown → Markdown renderer → Bleach sanitizer → template. Staff operations enforce staff status before publication or checks.

Cloudflare gateway candidate → secret-protected internal identity (service binding) → account/IP Durable Object quota → Django service. Python D1/WSGI and edge forwarding remain staging-validation gates. Local public/auth counters use conditional atomic updates; authenticated quotas remain count-before-record and non-atomic. No cloud services are represented as provisioned.
