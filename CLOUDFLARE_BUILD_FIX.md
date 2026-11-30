# Fix the Cloudflare build — 2026-11-29

## Confirmed cause

The log shows successful pip installation, followed by `npm run build` failing because there is no package.json in the Python application root. This application is not a root-level Node project. Adding an empty package.json would hide the first error without deploying Django.

The current official Python Workers tool also rejects a root requirements.txt. It requires pyproject.toml. This package renames pip requirements to requirements-local.txt and supplies uv.lock and the generated Python-runtime pylock.toml.

## Use Workers Builds, not a static Pages build

Set these in the application's Cloudflare Worker build configuration:

| Setting | Value |
|---|---|
| Root directory | The directory containing pyproject.toml, wrangler.jsonc, manage.py and scripts/ |
| Build command | `python -m pip install uv && uv sync --locked && uv run python scripts/prepare_worker.py` |
| Deploy command | `uv run pywrangler deploy` |

This fix archive places the application files directly at its root. If you instead upload a parent decan/ directory to your repository, set the build root to that directory. Do not set a static build output directory for this Python Worker. If the dashboard only exposes static Pages output settings, create/configure a Worker deployment rather than deploying the Django server as static files.

Remove `npm run build` for this Python service. The separate gateway/ directory is a distinct TypeScript Worker with its own package.json and configuration; do not confuse its root with the Django service root.

The build script stages only owned application Python modules and HTML templates under worker_src/. Wrangler's build hook also invokes it so CLI deployment is consistent. Do not commit worker_src/, python_modules/ or virtual environments. pywrangler manages Python runtime dependency packaging.

## Prerequisites after the build-command fix

1. Create/select the intended project-owned staging D1 database. Copy the REAL returned binding configuration into wrangler.jsonc with binding DB. Do not reuse or delete an unrelated database. No database ID is supplied in this package because the account has not been accessed.
2. Prepare, review and apply the schema through the supported django-cf/D1 migration workflow. Local SQLite migrations are not proof of remote D1 migration success.
3. Create DJANGO_SECRET_KEY as a Worker secret. Configure EDGE_SHARED_SECRET consistently if deploying the separate gateway. Runtime secrets and build-environment variables are distinct: configure them for the Worker, not only the build step.
4. Set Worker variable DECAN_ALLOWED_HOSTS to the exact staging hostname, without scheme/path. Set DECAN_CSRF_TRUSTED_ORIGINS to the corresponding HTTPS origin. Include api.decankonnect.co.ke only when ready to serve it. These are comma-separated lists.
5. Align the Cloudflare Worker name with wrangler.jsonc (currently decan-api-hub-staging) or deliberately update it to your chosen staging Worker. No production route is configured.
6. Deploy and test staging before any production domain cutover. Password hashing CPU usage, D1 transactions, static admin assets, service binding behavior and all runtime features still need verification.

## What was tested

- `uv lock`: passed.
- `uv run pywrangler deploy --dry-run`: passed with source staging enabled, approximately 24 MiB uncompressed / 5.2 MiB compressed, rather than bundling virtualenvs.
- Dry-run reports `No bindings found`: D1 is deliberately NOT fabricated/configured.
- This is packaging validation, not deployment or runtime validation. No account resources, secrets, domain records or production data were changed.

## Local development

`pip install -r requirements-local.txt` or `uv sync --locked`, then the README migration/start commands. Do not rename the file back to requirements.txt for this pywrangler version.

References:
- https://developers.cloudflare.com/workers/languages/python/
- https://developers.cloudflare.com/workers/languages/python/packages/django/

## Update 2026-11-30

A root package.json was added whose `build` script runs `scripts/prepare_worker.py`, so a default `npm run build` no longer fails. The Deploy command must still be `uv run pywrangler deploy` (not `npx wrangler deploy`), because Python dependencies are packaged by pywrangler. Preferred build command remains: `python -m pip install uv && uv sync --locked && uv run python scripts/prepare_worker.py`.
