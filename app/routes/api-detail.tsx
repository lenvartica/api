import { Link, useParams } from "react-router";
import { Activity, ArrowUpRight, BookOpen, CheckCircle2, Code2, ExternalLink, ShieldCheck, Terminal } from "lucide-react";
import { findApi } from "../lib/catalog";

export function meta({ params }: { params: { slug?: string } }) {
  const api = params.slug ? findApi(params.slug) : undefined;
  return [{ title: api ? `${api.name} — DECAN API HUB` : "API — DECAN API HUB" }, { name: "description", content: api?.description || "API details" }];
}

export default function ApiDetail() {
  const { slug = "" } = useParams();
  const api = findApi(slug);
  if (!api) return <div className="page"><div className="container"><div className="empty-state"><h1>API not found</h1><Link className="button button-primary" to="/apis">Back to directory</Link></div></div></div>;
  return <div className="page">
    <div className="container">
      <div className="breadcrumbs"><Link to="/apis">APIs</Link> / {api.name}</div>
      <div className="api-hero">
        <div><span className="api-logo large">{api.name[0]}</span></div>
        <div className="api-title"><div className="eyebrow">{api.category}</div><h1>{api.name}</h1><p>{api.description}</p><div className="tags">{api.tags.map((t) => <span key={t}>{t}</span>)}</div></div>
        <div className="api-actions"><Link className="button button-primary" to={`/playground?url=${encodeURIComponent(api.baseUrl)}`}><Terminal size={17}/> Test API</Link><a className="button button-outline" href={api.docs} target="_blank" rel="noreferrer">Official docs <ExternalLink size={15}/></a></div>
      </div>
      <div className="detail-layout">
        <section>
          <div className="panel"><div className="panel-heading"><h2>Overview</h2><span className={`status-pill ${api.status === "Operational" ? "success" : "neutral"}`}>{api.status}</span></div><p>{api.description}</p><div className="fact-grid"><Fact label="Provider" value={api.provider}/><Fact label="Authentication" value={api.auth}/><Fact label="Pricing" value={api.pricing}/><Fact label="Methods" value={api.methods.join(", ")}/><Fact label="Base URL" value={api.baseUrl}/><Fact label="Verification" value={api.verified ? "Functionally verified" : "Not verified"}/></div></div>
          <div className="panel"><div className="panel-heading"><h2>Verification</h2><ShieldCheck size={18}/></div><div className="verification"><div className="verification-item"><CheckCircle2 size={18}/><div><strong>Catalog metadata</strong><span>Record is normalized for discovery.</span></div></div><div className="verification-item"><Activity size={18}/><div><strong>{api.verified ? "Endpoint verified" : "Not yet verified"}</strong><span>{api.verified ? "A real verification result is represented in this starter dataset." : "No functional verification is claimed."}</span></div></div></div></div>
          <div className="panel"><div className="panel-heading"><h2>Integration</h2><Code2 size={18}/></div><pre className="code-block"><code>{`fetch("${api.baseUrl}")\n  .then(response => response.json())\n  .then(data => console.log(data));`}</code></pre><p className="muted small">Example only. Authentication, endpoint paths, parameters and provider terms must be checked against the official documentation.</p></div>
        </section>
        <aside className="sidebar-stack"><div className="side-card"><BookOpen size={19}/><strong>Documentation</strong><p>Use the official provider documentation as the source of truth.</p><a href={api.docs} target="_blank" rel="noreferrer">Open documentation <ArrowUpRight size={14}/></a></div><div className="side-card"><ShieldCheck size={19}/><strong>Legal status</strong><p>Public accessibility does not grant DECAN API HUB permission to proxy, cache, redistribute or commercially integrate this API.</p><Link to="/security">Read platform policy <ArrowUpRight size={14}/></Link></div></aside>
      </div>
    </div>
  </div>;
}
function Fact({label,value}:{label:string,value:string}) { return <div className="fact"><span>{label}</span><strong>{value}</strong></div>; }
