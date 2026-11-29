# Development

See README for installation. Python 3.12+ recommended. SQLite is used without Cloudflare dependencies for local iteration. Use `python manage.py createsuperuser` to configure local administration. Run tests before changes and migrations before serving. Use only non-sensitive development data in the live preview.

Production mode is selected with DECAN_ENV=production and requires DJANGO_SECRET_KEY. Cloudflare additionally uses CLOUDFLARE_RUNTIME=1 and loads the secret from Workers bindings. No .env auto-loader is used. Configured preview hosts are development conveniences; tighten the allowlist for production. Tests use an isolated in-memory database and never modify the development database.
