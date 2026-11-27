import { useMemo, useState } from "react";
import { Link } from "react-router";
import { Filter, Search, SlidersHorizontal } from "lucide-react";
import { catalog, categories, providers } from "../lib/catalog";

export function meta() { return [{ title: "API Directory — DECAN API HUB" }]; }

export default function Apis() {
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("All");
  const [auth, setAuth] = useState("All");
  const [verified, setVerified] = useState(false);
  const filtered = useMemo(() => catalog.filter((api) => {
    const hay = `${api.name} ${api.provider} ${api.description} ${api.tags.join(" ")}`.toLowerCase();
    return (!query || hay.includes(query.toLowerCase()))
      && (category === "All" || api.category === category)
      && (auth === "All" || api.auth === auth)
      && (!verified || api.verified);
  }), [query, category, auth, verified]);

  return <div className="page">
    <div className="container">
      <div className="page-heading"><div><div className="eyebrow">API DIRECTORY</div><h1>Explore APIs</h1><p>Search a growing catalog with provenance-aware metadata and verification states.</p></div></div>
      <div className="directory-toolbar">
        <div className="search-input"><Search size={18}/><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search name, provider, endpoint or tag..." /></div>
        <select value={category} onChange={(e) => setCategory(e.target.value)}><option>All</option>{categories.map((x) => <option key={x}>{x}</option>)}</select>
        <select value={auth} onChange={(e) => setAuth(e.target.value)}><option>All</option><option>None</option><option>API key</option><option>Bearer token</option></select>
        <label className="check"><input type="checkbox" checked={verified} onChange={(e) => setVerified(e.target.checked)} /> Verified only</label>
      </div>
      <div className="results-bar"><span>{filtered.length} results</span><span><Filter size={14}/> Real catalog records only</span></div>
      <div className="api-grid directory-grid">{filtered.map((api) => <Link className="api-card" key={api.slug} to={`/apis/${api.slug}`}><div className="api-card-top"><span className="api-logo">{api.name[0]}</span><span className={`status-pill ${api.status === "Operational" ? "success" : "neutral"}`}>{api.status}</span></div><h3>{api.name}</h3><div className="muted small">{api.provider} · {api.category}</div><p>{api.description}</p><div className="tags">{api.tags.map((tag) => <span key={tag}>{tag}</span>)}</div></Link>)}</div>
      {filtered.length === 0 && <div className="empty-state"><SlidersHorizontal size={28}/><h3>No matching APIs</h3><p>Try a different query or remove a filter.</p></div>}
      <div className="small muted provider-note">Providers in this starter catalog are examples of publicly documented APIs. Verification and commercial-use status must be established from current provider terms before production publishing or gateway proxying.</div>
    </div>
  </div>;
}
