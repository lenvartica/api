import { createRequestHandler } from "react-router";
import { Hono } from "hono";
import { z } from "zod";
import { catalog } from "../app/lib/catalog";

export interface Env {
  DB: D1Database;
  CACHE: KVNamespace;
  ASSETS: R2Bucket;
  VERIFICATION_QUEUE: Queue;
  APP_NAME: string;
  APP_URL: string;
  SESSION_SECRET?: string;
  CREDENTIAL_ENCRYPTION_KEY?: string;
}

const requestHandler = createRequestHandler(
  () => import("virtual:react-router/server-build"),
  import.meta.env.MODE,
);

const api = new Hono<{ Bindings: Env }>();

api.get("/health", (c) => c.json({ ok: true, service: "decan-api-hub", timestamp: new Date().toISOString() }));

api.get("/v1/apis", (c) => {
  const q = (c.req.query("q") || "").trim().toLowerCase();
  const category = c.req.query("category");
  const verified = c.req.query("verified");
  const results = catalog.filter((item) => {
    const hay = `${item.name} ${item.provider} ${item.description} ${item.tags.join(" ")}`.toLowerCase();
    return (!q || hay.includes(q))
      && (!category || item.category === category)
      && (verified !== "true" || item.verified);
  });
  return c.json({ data: results, total: results.length });
});

const executeSchema = z.object({
  method: z.enum(["GET","POST","PUT","PATCH","DELETE","HEAD","OPTIONS"]),
  url: z.string().url().max(2048),
  headers: z.record(z.string(), z.string()).default({}),
  body: z.string().max(1_000_000).optional(),
});

function isPrivateHostname(hostname: string) {
  const h = hostname.toLowerCase();
  return h === "localhost"
    || h.endsWith(".localhost")
    || h.endsWith(".internal")
    || h === "metadata.google.internal"
    || h === "169.254.169.254";
}

function isPrivateIpv4(hostname: string) {
  const parts = hostname.split(".").map(Number);
  if (parts.length !== 4 || parts.some(Number.isNaN)) return false;
  const [a,b] = parts;
  return a === 10 || a === 127 || a === 0 || (a === 169 && b === 254) ||
    (a === 172 && b >= 16 && b <= 31) || (a === 192 && b === 168);
}

function validateOutboundUrl(raw: string) {
  const url = new URL(raw);
  if (url.protocol !== "https:" && url.protocol !== "http:") throw new Error("Only HTTP(S) URLs are allowed.");
  if (url.username || url.password) throw new Error("URLs containing embedded credentials are rejected.");
  if (isPrivateHostname(url.hostname) || isPrivateIpv4(url.hostname)) throw new Error("Private or internal destinations are not allowed.");
  return url;
}

api.post("/v1/playground/execute", async (c) => {
  const parsed = executeSchema.safeParse(await c.req.json().catch(() => null));
  if (!parsed.success) return c.json({ error: "Invalid request", details: parsed.error.flatten() }, 400);
  let target: URL;
  try { target = validateOutboundUrl(parsed.data.url); } catch (error) {
    return c.json({ error: error instanceof Error ? error.message : "Unsafe destination" }, 400);
  }

  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 10_000);
  try {
    const headers = new Headers(parsed.data.headers);
    headers.delete("host");
    headers.delete("content-length");
    const response = await fetch(target.toString(), {
      method: parsed.data.method,
      headers,
      body: ["GET","HEAD"].includes(parsed.data.method) ? undefined : parsed.data.body,
      redirect: "manual",
      signal: controller.signal,
    });

    if ([301,302,303,307,308].includes(response.status)) {
      const location = response.headers.get("location");
      if (!location) return c.json({ error: "Redirect without location header." }, 502);
      try { validateOutboundUrl(new URL(location, target).toString()); } catch {
        return c.json({ error: "Redirect target rejected by outbound security policy." }, 502);
      }
      return c.json({ error: "Redirects are not followed automatically. Re-run against the approved destination." }, 502);
    }

    const contentLength = Number(response.headers.get("content-length") || "0");
    if (contentLength > 2_000_000) return c.json({ error: "Response exceeds the 2 MB playground limit." }, 413);

    const text = await response.text();
    if (text.length > 2_000_000) return c.json({ error: "Response exceeds the 2 MB playground limit." }, 413);

    const responseHeaders: Record<string,string> = {};
    response.headers.forEach((value,key) => {
      if (!["set-cookie","authorization","proxy-authorization"].includes(key.toLowerCase())) responseHeaders[key] = value;
    });

    return c.json({
      status: response.status,
      headers: responseHeaders,
      body: text,
    });
  } catch (error) {
    return c.json({ error: error instanceof Error ? error.message : "Outbound request failed" }, 502);
  } finally {
    clearTimeout(timeout);
  }
});

export default {
  async fetch(request: Request, env: Env, ctx: ExecutionContext) {
    const url = new URL(request.url);
    if (url.pathname.startsWith("/api/")) return api.fetch(request, env, ctx);
    return requestHandler(request, { cloudflare: { env, ctx } });
  },
  async scheduled(_controller: ScheduledController, env: Env, ctx: ExecutionContext) {
    ctx.waitUntil(env.VERIFICATION_QUEUE.send({ type: "scheduled-verification", at: new Date().toISOString() }));
  },
} satisfies ExportedHandler<Env>;
