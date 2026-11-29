# Development

See README for installation. Python 3.12+ recommended. SQLite is used without Cloudflare dependencies for local iteration. Use `python manage.py createsuperuser` to configure local administration. Run tests before changes and migrations before serving. Use only non-sensitive development data in the live preview.

Production mode is selected with DECAN_ENV=production and requires DJANGO_SECRET_KEY. Cloudflare additionally uses CLOUDFLARE_RUNTIME=1 and loads the secret from Workers bindings. No .env auto-loader is used. Configured preview hosts are development conveniences; tighten the allowlist for production. Tests use an isolated in-memory database and never modify the development database.

## v0.2 commands

Use `python manage.py seed_catalog` rather than reloading a fixture to add missing first-party APIs without overwriting changes. `python manage.py run_jobs` is a single-runner command: it sends real webhook network requests to approved hosts and applies retention. WEBHOOK_ALLOWED_HOSTS is empty by default. EDGE_SHARED_SECRET protects service-only identity forwarding in eventual edge deployment. Browser development tests require Playwright separately; gateway uses npm ci. These tools are not required to run the local portal.
