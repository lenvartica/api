import { Link } from "react-router";
import { Layers3 } from "lucide-react";
import { categories, catalog } from "../lib/catalog";
export function meta(){return [{title:"API Categories — DECAN API HUB"}]}
export default function Categories(){return <div className="page"><div className="container"><div className="page-heading"><div><div className="eyebrow">DISCOVERY</div><h1>Categories</h1><p>Browse APIs by capability and domain.</p></div></div><div className="card-grid four">{categories.map(c=><Link className="category-card" to={`/categories/${c.toLowerCase().replace(/\s+/g,"-")}`} key={c}><span className="category-icon"><Layers3 size={19}/></span><strong>{c}</strong><span className="muted">{catalog.filter(x=>x.category===c).length} APIs</span></Link>)}</div></div></div>}
