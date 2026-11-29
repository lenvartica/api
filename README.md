# DECAN KONNECT API HUB

Version 0.2.0 — working development application. Not the completed 30-phase production system.

## Start

```sh
python -m pip install -r requirements-local.txt
python manage.py migrate
python manage.py seed_catalog
python manage.py runserver 0.0.0.0:8000
```

Register at /register/. Dashboard: /dashboard/. Docs: /docs/. Playground: /playground/. `python manage.py createsuperuser` creates your administrator without default/shared credentials. Custom staff operations: /operations/. Django admin: /control/.

## Implemented and local-tested

- Responsive public portal; metadata/detail pages; category, name, version, authentication, status and free-access filters.
- Developer-owned private API submissions and endpoint definitions. Staff publication/unpublication and lifecycle controls. Developer edits unpublish a submission for re-review. This registers metadata, not hosted arbitrary application code.
- Escaped templates and sanitized Markdown documentation; OpenAPI route listing; integration examples in Python, JavaScript, TypeScript, cURL, PHP, Dart and Java (not executed in every language).
- Website and JSON registration/login/logout, session CSRF bootstrap, password changes and audit history.
- Hashed read-only test/live-labelled API keys, expiry, rotation, revocation and optional exact-origin/IP-network restrictions through JSON API. Labels do not isolate databases. Dashboard quick creation uses test keys.
- Actual usage metrics, filtered/date-based analytics, recent requests and CSV export. No synthetic traffic or user counts.
- Actual GET/POST/PUT/PATCH/DELETE/HEAD playground execution against predefined application routes, editable query/JSON/limited headers, status/headers/timing/body-size display, credential-free export, saved GET endpoints and private collections. No unrestricted outbound proxy.
- Local public/authentication throttles using atomic conditional database counters; per-account rolling-minute quotas (the latter remain count-based and non-atomic).
- Opted-in in-process checks, persisted results, staff check controls and incident notices. These are not external uptime measurements.
- Administrator-allowlisted HTTPS webhooks: DNS/public-address validation, pinned TLS connection, no redirects, HMAC signatures, one-time secret display/rotation, delivery logs, retries and exponential backoff.
- Single-runner job command for monitoring, deliveries and 30-day usage/audit retention. It is not automatically scheduled.
- Robots/sitemap, private page no-store/noindex headers and request IDs.

## Verification

36 Django tests pass. Browser smoke test passes registration, key creation, authenticated request execution, saved requests, POST echo, workspace pages, recorded dashboard usage, mobile overflow and JavaScript error checks. TypeScript gateway type-check and Wrangler bundle dry-run pass. None establish Cloudflare Python/D1 runtime compatibility or a production deployment.

```sh
python manage.py test
python manage.py check
# Optional browser tests with the local server running:
pip install playwright
python -m playwright install --with-deps chromium
python tests/browser_smoke.py
# Candidate Cloudflare gateway:
cd gateway && npm ci && npm run check
npx wrangler deploy --dry-run
```

## Jobs and webhooks

Set `WEBHOOK_ALLOWED_HOSTS` to exact administrator-approved public HTTPS destination hosts before starting the local app. No hosts are allowed by default. Run `python manage.py run_jobs` with one scheduler/runner; it performs actual network deliveries and deletes usage/audit records older than 30 days. HMAC signing and retry behavior were unit-tested with a mocked transport; no live third-party delivery has been tested. Socket-based delivery is local Python code and MUST NOT be assumed compatible with Python Workers; a Workers fetch/Queue delivery implementation remains required for production.

## Cloudflare status

`worker.py` and django-cf D1 settings are preliminary and not runtime-validated. `gateway/` contains a real TypeScript service-binding gateway and Durable Object quota coordinator, type-checked and bundled only. It enforces minute/hour/day/30-day fixed windows in source. Staging resource creation, account bindings/secrets, runtime/concurrency tests and deployment remain blocked by account access. No DNS, account resources or existing live application were changed.

## Layout

`hub/models.py`: storage. `hub/views.py`: initial portal/endpoints. `hub/workspace.py`: developer/staff workflows. `hub/api_management.py`: JSON account/key/tools APIs. `hub/services/`: quotas, client trust, pinned HTTP, signing and monitoring. `hub/schema.py`: route schema and crawlers. `hub/management/commands/`: jobs and catalog seed. `hub/templates/`: UI. `gateway/`: Cloudflare candidate. `docs/`: test artifacts and feature matrix.

## Not implemented

AI/provider integrations, billing/subscriptions, external API execution/proxying, external network uptime, email verification/reset, R2/KV/Queues/Vectorize integrations, automatic cloud scheduling, reviewed legal policies, full granular scopes, user/API-specific quota plans, arbitrary code hosting, complete response schemas, comprehensive accessibility/load/security audits, production deployment or migration of the existing system. See docs/FEATURE_MATRIX.md.

## Configuration, contributions and license

See DEVELOPMENT.md, DEPLOYMENT.md and SECURITY.md. No .env auto-loader is used. Never commit .env/.dev.vars, secrets, databases or node_modules. Work on a branch and include tests/migrations. No distribution license has been selected by the owner.
