/** Cloudflare gateway deployment candidate. Requires isolated runtime tests. */
import { DurableObject } from 'cloudflare:workers';
interface Env { APP: Fetcher; QUOTAS: DurableObjectNamespace; EDGE_SHARED_SECRET: string }
export class QuotaCoordinator extends DurableObject<Env> {
  async fetch(request: Request): Promise<Response> {
    if (request.method !== 'POST') return new Response(null, {status:405});
    const now = Math.floor(Date.now()/1000);
    const windows = [{seconds:60,limit:60},{seconds:3600,limit:2000},{seconds:86400,limit:10000},{seconds:2592000,limit:100000}];
    const result = await this.ctx.storage.transaction(async tx => {
      const records = await Promise.all(windows.map(async w => {
        const key = `quota:${w.seconds}`;
        const bucket = Math.floor(now/w.seconds);
        const prior = await tx.get<{bucket:number,count:number}>(key);
        return {...w,key,bucket,count:prior?.bucket===bucket ? prior.count : 0};
      }));
      const blocked = records.find(r=>r.count>=r.limit);
      if (blocked) return {ok:false,limit:blocked.limit,remaining:0,reset:(blocked.bucket+1)*blocked.seconds};
      for (const r of records) await tx.put(r.key,{bucket:r.bucket,count:r.count+1});
      const minute=records[0];
      return {ok:true,limit:minute.limit,remaining:minute.limit-minute.count-1,reset:(minute.bucket+1)*minute.seconds};
    });
    return Response.json(result);
  }
}
export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);
    if (url.pathname.startsWith('/internal/')) return new Response('Not found',{status:404});
    let quota: {ok:boolean,limit:number,remaining:number,reset:number}|undefined;
    if (url.pathname.startsWith('/v1/')) {
      // No user-supplied destination URL. Service binding is the only upstream.
      const auth=request.headers.get('Authorization');
      let identity='ip:'+request.headers.get('CF-Connecting-IP');
      if (auth || request.headers.get('Cookie')) {
        if (!env.EDGE_SHARED_SECRET) return Response.json({error:'Gateway identity binding is not configured'},{status:503});
        const identityHeaders = new Headers(request.headers);identityHeaders.set('X-Decan-Edge-Secret',env.EDGE_SHARED_SECRET);
        const check = await env.APP.fetch(new Request(new URL('/internal/identity',url),{headers:identityHeaders,method:'GET'}));
        if (check.ok) { const user=await check.json() as {username:string};identity='account:'+user.username; }
        else if (auth) return Response.json({error:'Invalid API key'},{status:401});
      }
      const id=env.QUOTAS.idFromName(identity);
      quota=await (await env.QUOTAS.get(id).fetch('https://quota.internal/consume',{method:'POST'})).json();
      if (!quota!.ok) return Response.json({error:'Rate limit exceeded'},{status:429,headers:{'Retry-After':String(Math.max(1,quota!.reset-Math.floor(Date.now()/1000))),'RateLimit-Limit':String(quota!.limit),'RateLimit-Remaining':'0','RateLimit-Reset':String(quota!.reset)}});
    }
    const upstreamHeaders=new Headers(request.headers);
    upstreamHeaders.delete('X-Decan-Edge-Secret');
    if(env.EDGE_SHARED_SECRET)upstreamHeaders.set('X-Decan-Edge-Secret',env.EDGE_SHARED_SECRET);
    const upstream = await env.APP.fetch(new Request(request,{headers:upstreamHeaders}));
    const response = new Response(upstream.body, upstream);
    response.headers.set('X-Request-ID',crypto.randomUUID());
    response.headers.set('X-Content-Type-Options','nosniff');
    if (quota) {
      response.headers.set('RateLimit-Limit',String(quota.limit));
      response.headers.set('RateLimit-Remaining',String(quota.remaining));
      response.headers.set('RateLimit-Reset',String(quota.reset));
    }
    return response;
  }
} satisfies ExportedHandler<Env>;
