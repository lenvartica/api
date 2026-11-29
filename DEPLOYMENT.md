# Deployment and rollback

## Local

Follow README. Use the preview only with non-sensitive development data. The Django runserver is not a production server.

## Cloudflare staging — blocked / unverified

Official reference: https://developers.cloudflare.com/workers/languages/python/packages/django/

The included worker uses the official WSGI adapter pattern. Configuration has no invented account IDs and no production route. It is deliberately incomplete until account-owned resources are available.

1. Obtain existing repository/deployment configuration and inventory project-owned resources.
2. Verify source, database and configuration backups and rehearse restoring them. This project does not contain a backup of the existing production system.
3. Install uv and the official pywrangler tooling using current Cloudflare instructions. Resolve dependencies from pyproject.toml and pin the tested lockfile.
4. Create an isolated staging D1 database using official tooling. Add its returned DB binding to wrangler.jsonc; do not substitute guessed IDs.
5. Set DJANGO_SECRET_KEY using `uv run pywrangler secret put DJANGO_SECRET_KEY`. Never put it in source. Add staging hostname to the allowed-host and CSRF configuration.
6. Validate local Python Worker startup with `uv run pywrangler dev`. Test django-cf migrations and ORM operations on staging using the supported tooling for the installed django-cf release. No remote migration command is claimed as verified here.
7. Implement and test distributed gateway quotas, anonymous rate limiting, auth abuse controls, retention, observability, production logging, verification/reset recovery and production security settings. Supply reviewed policies before public registration.
8. Run Django tests, Worker runtime tests, dependency audits and `manage.py check --deploy` with production settings. Add HSTS only after HTTPS/routing is verified.
9. Deploy staging with `uv run pywrangler deploy` only after bindings, migrations and tests pass. No deploy has been run in this workspace.
10. Run staging smoke, browser, concurrency, auth, key lifecycle and restore tests before authorizing production.
11. Record old Worker version, domain route and bindings. Cut over only api.decankonnect.co.ke. Do not alter the main site or unrelated records.

## Rollback

Reassign the API custom domain to its recorded previous Worker deployment. Keep the previous service and compatible database available until validation is complete. If schema/data changes are incompatible, restore a verified database export into isolation and explicitly approve the recovery/cutover plan; never blindly reverse destructive migrations. Take a backup immediately before any local migration as well.

## Costs

No Cloudflare service is provisioned here. Workers/D1/DO quotas and any billable usage depend on account plan and current Cloudflare pricing. AI, R2, Queues and Vectorize are not required by this local release and must not be represented as free or enabled.

## v0.2 additions

The TypeScript gateway in gateway/ passes tsc and Wrangler deploy --dry-run (bundle only, not deployed). Configure identical EDGE_SHARED_SECRET Worker secrets for gateway and Python service. Binding APP targets decan-api-hub-staging; QUOTAS references its SQLite-backed Durable Object. Do not expose the Python backend on Workers.dev or a public route when enforcing gateway quotas. Initial configuration is a staging candidate, not an approved production topology.

Cloudflare native job scheduling and network delivery are not wired up. Local run_jobs uses an in-process client for handler checks and Python sockets for webhook delivery; do not deploy those socket operations to Python Workers. Implement a Workers fetch/Queues adapter and tested scheduled entrypoint before claiming Cloudflare background processing.

Local project backup before the v0.2 migration is in ../backups/decan-20261129-162105.zip plus a separate consistent SQLite backup and SHA-256 manifest. Archive CRC and SQLite integrity checks passed. These are backups of the workspace v0.1 application, not of the inaccessible live website. Roll back local code/data together with the server stopped, using the matched source and DB snapshots. Backup recovery has not been rehearsed against Cloudflare.

Local restore verification: the pre-change source and matched database were restored into an isolated directory. Restored Django system checks passed and SQLite integrity was OK. See docs/BACKUP_RESTORE_TEST.json. This validates the local backup only, not any remote production backup.

## Build configuration correction

See CLOUDFLARE_BUILD_FIX.md for exact Workers Builds settings. Root npm run build is not valid for the Django service. requirements-local.txt is for local pip installs; pyproject.toml/uv.lock drive Python Workers tooling. A staged worker_src/ directory prevents unrelated local virtual environments from being uploaded. Python Worker bundle dry-run now passes, but D1 bindings and runtime deployment remain unverified. Configure exact staging hosts using DECAN_ALLOWED_HOSTS and DECAN_CSRF_TRUSTED_ORIGINS Worker variables.
