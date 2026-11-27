import { Link } from "react-router";
import { BookOpen, FileCode2 } from "lucide-react";
import { catalog } from "../lib/catalog";
export default function Documentation(){return <div className="page"><div className="container"><div className="page-heading"><div><div className="eyebrow">DOCUMENTATION</div><h1>API documentation</h1><p>Generated views will always distinguish inferred information from official provider documentation.</p></div></div><div className="doc-grid">{catalog.map(api=><Link to={`/documentation/${api.slug}`} className="doc-card" key={api.slug}><FileCode2 size={22}/><div><strong>{api.name}</strong><span>{api.provider} · {api.methods.join(", ")}</span></div><BookOpen size={16}/></Link>)}</div></div></div>}
