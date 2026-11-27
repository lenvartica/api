import { Link, NavLink } from "react-router";
import { Activity, ArrowRight, BookOpen, Boxes, Code2, Github, Menu, Search, ShieldCheck, Sparkles, X } from "lucide-react";
import { useState } from "react";

const nav = [
  ["/apis", "Explore APIs"],
  ["/playground", "Playground"],
  ["/documentation", "Docs"],
  ["/status", "Status"],
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="app">
      <div className="ambient ambient-a" />
      <div className="ambient ambient-b" />
      <header className="topbar">
        <div className="container nav-inner">
          <Link to="/" className="brand" aria-label="DECAN API HUB home">
            <span className="brand-mark">D</span>
            <span>
              <strong>DECAN</strong> API HUB
            </span>
          </Link>
          <nav className={`nav-links ${open ? "open" : ""}`} aria-label="Primary">
            {nav.map(([href, label]) => (
              <NavLink key={href} to={href} onClick={() => setOpen(false)}>
                {label}
              </NavLink>
            ))}
            <NavLink to="/dashboard" onClick={() => setOpen(false)}>Workspace</NavLink>
          </nav>
          <div className="nav-actions">
            <Link className="icon-button" to="/search" aria-label="Search"><Search size={18} /></Link>
            <Link className="button button-small button-outline" to="/login">Sign in</Link>
            <button className="icon-button mobile-menu" onClick={() => setOpen(!open)} aria-label="Toggle navigation">
              {open ? <X size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </div>
      </header>
      <main>{children}</main>
      <footer className="footer">
        <div className="container footer-grid">
          <div>
            <div className="brand footer-brand"><span className="brand-mark">D</span><span><strong>DECAN</strong> API HUB</span></div>
            <p className="muted footer-copy">The world's APIs. One developer workspace.</p>
            <p className="muted small">DECAN KONNECT — Building Technology for the World.</p>
          </div>
          <div>
            <h3>Platform</h3>
            <Link to="/apis">API Directory</Link>
            <Link to="/playground">Playground</Link>
            <Link to="/documentation">Documentation</Link>
            <Link to="/status">API Status</Link>
          </div>
          <div>
            <h3>Developers</h3>
            <Link to="/dashboard">Workspace</Link>
            <Link to="/collections">Collections</Link>
            <Link to="/projects">Projects</Link>
            <Link to="/security">Security</Link>
          </div>
          <div>
            <h3>Company</h3>
            <Link to="/about">About</Link>
            <Link to="/contact">Contact</Link>
            <Link to="/privacy">Privacy</Link>
            <Link to="/terms">Terms</Link>
          </div>
        </div>
        <div className="container footer-bottom">
          <span>© {new Date().getFullYear()} DECAN KONNECT. All rights reserved.</span>
          <span>Discover. Test. Integrate. Build.</span>
        </div>
      </footer>
    </div>
  );
}
