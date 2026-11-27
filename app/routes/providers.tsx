import { Link } from "react-router";
import { providers, catalog } from "../lib/catalog";
export function meta(){return [{title:"API Providers — DECAN API HUB"}]}
export default function Providers(){return <div className="page"><div className="container"><div className="page-heading"><div><div className="eyebrow">ECOSYSTEM</div><h1>Providers</h1><p>Explore API publishers represented in the catalog.</p></div></div><div className="provider-grid">{providers.map(p=><Link to={`/providers/${p.toLowerCase().replace(/\s+/g,"-")}`} className="provider-card" key={p}><span className="api-logo">{p[0]}</span><div><strong>{p}</strong><span>{catalog.filter(x=>x.provider===p).length} API records</span></div></Link>)}</div></div></div>}
