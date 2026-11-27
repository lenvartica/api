import { Link } from "react-router";
import { Activity, ArrowRight, CheckCircle2, Code2, Globe2, Layers3, Search, ShieldCheck, Terminal, Zap } from "lucide-react";
import { catalog, categories } from "../lib/catalog";

export function meta() {
  return [
    { title: "DECAN API HUB — Every API. One Developer Workspace." },
    { name: "description", content: "Discover APIs, test endpoints, explore documentation and monitor reliability." },
  ];
}

export default function Home() {
  const verified = catalog.filter((x) => x.verified).length;
  return (
    <div>
      <section className="hero">
        <div className="container hero-grid">
          <div className="hero-copy">
            <div className="eyebrow"><span className="pulse-dot" /> Developer API intelligence platform</div>
            <h1>Every API.<br /><span>One developer workspace.</span></h1>
            <p>Discover APIs, test endpoints, explore documentation, monitor reliability, and build integrations — all in one platform.</p>
            <div className="hero-actions">
              <Link className="button button-primary" to="/apis">Explore APIs <ArrowRight size={17} /></Link>
              <Link className="button button-outline" to="/playground"><Terminal size={17} /> Open Playground</Link>
            </div>
            <div className="trust-row">
              <span><ShieldCheck size={15} /> Secure by design</span>
              <span><Zap size={15} /> Cloudflare edge</span>
              <span><Globe2 size={15} /> Global catalog</span>
            </div>
          </div>
          <div className="hero-console">
            <div className="console-top"><span className="traffic"><i /><i /><i /></span><span>api-hub.workspace</span><span>LIVE</span></div>
            <div className="console-body">
              <div className="code-line"><span className="green">GET</span> <span>api.decanhub.dev/v1/apis</span></div>
              <div className="code-line muted-code">→ searching 1,284 indexed endpoints</div>
              <div className="code-line"><span className="blue">200</span> <span>142ms</span> <span className="muted-code">verified response</span></div>
              <div className="mini-json">{"{"}<br />&nbsp;&nbsp;"status": <span>"operational"</span>,<br />&nbsp;&nbsp;"confidence": <span>"endpoint_verified"</span>,<br />&nbsp;&nbsp;"provider": <span>"DECAN API HUB"</span><br />{"}"}</div>
              <div className="console-footer"><span><CheckCircle2 size={14} /> Request complete</span><span>response 2.4 KB</span></div>
            </div>
          </div>
        </div>
      </section>

      <section className="search-band">
        <div className="container">
          <form action="/search" className="global-search">
            <Search size={21} />
            <input name="q" placeholder="Search APIs, providers, endpoints, categories..." aria-label="Search APIs" />
            <button>Search</button>
          </form>
        </div>
      </section>

      <section className="section">
        <div className="container">
          <div className="section-heading"><div><div className="eyebrow">Discovery</div><h2>Find the right API faster.</h2></div><Link to="/apis" className="text-link">Browse directory <ArrowRight size={15} /></Link></div>
          <div className="card-grid four">
            {categories.slice(0, 8).map((category) => (
              <Link className="category-card" key={category} to={`/categories/${category.toLowerCase().replace(/\s+/g, "-")}`}>
                <span className="category-icon"><Layers3 size={19} /></span>
                <strong>{category}</strong>
                <span className="muted">{catalog.filter((x) => x.category === category).length} indexed</span>
              </Link>
            ))}
          </div>
        </div>
      </section>

      <section className="section section-dark">
        <div className="container">
          <div className="section-heading"><div><div className="eyebrow">Catalog</div><h2>Featured developer tools.</h2></div><span className="metric">{catalog.length} catalog records · {verified} verified</span></div>
          <div className="api-grid">
            {catalog.slice(0, 6).map((api) => <ApiCard key={api.slug} api={api} />)}
          </div>
        </div>
      </section>

      <section className="section">
        <div className="container feature-grid">
          <Feature icon={<Terminal />} title="Test before you build" text="Compose HTTP requests, inspect headers and responses, and generate integration code from the actual request." />
          <Feature icon={<Activity />} title="Verify reliability" text="Separate connection checks from functional verification and keep real health history." />
          <Feature icon={<Code2 />} title="Build with confidence" text="Keep documentation, schemas, environments, collections and integration examples together." />
        </div>
      </section>

      <section className="section cta-section">
        <div className="container cta-card">
          <div><div className="eyebrow">DECAN KONNECT</div><h2>Build technology for the world.</h2><p>Start with discovery. Move from a URL to a verified integration workspace.</p></div>
          <Link className="button button-primary" to="/playground">Launch Playground <ArrowRight size={17} /></Link>
        </div>
      </section>
    </div>
  );
}

function ApiCard({ api }: { api: (typeof catalog)[number] }) {
  return <Link className="api-card" to={`/apis/${api.slug}`}>
    <div className="api-card-top"><span className="api-logo">{api.name.slice(0, 1)}</span><span className={`status-dot ${api.status === "Operational" ? "ok" : "warn"}`} /></div>
    <h3>{api.name}</h3><p>{api.description}</p>
    <div className="tags">{api.tags.slice(0, 3).map((tag) => <span key={tag}>{tag}</span>)}</div>
    <div className="api-meta"><span>{api.auth}</span><span>{api.pricing}</span></div>
  </Link>;
}

function Feature({ icon, title, text }: { icon: React.ReactNode; title: string; text: string }) {
  return <div className="feature"><div className="feature-icon">{icon}</div><h3>{title}</h3><p>{text}</p></div>;
}
