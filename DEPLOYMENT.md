# Deployment

## 1. Authenticate

```bash
npx wrangler login
```

## 2. Create resources

```bash
npx wrangler d1 create decan_api_hub
npx wrangler kv namespace create CACHE
npx wrangler r2 bucket create decan-api-hub-assets
npx wrangler queues create decan-api-hub-verification
```

Put returned IDs into `wrangler.jsonc`.

## 3. Apply database

```bash
npm run db:migrate:remote
```

## 4. Validate

```bash
npm run typecheck
npm run build
```

## 5. Deploy

```bash
npm run deploy
```

## Custom domain

Attach the Worker to the intended Cloudflare zone after the first successful deployment. Do not claim the domain is live until DNS and Worker routing have been verified.
