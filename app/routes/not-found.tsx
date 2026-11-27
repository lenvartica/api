import { Link } from "react-router";
export default function NotFound(){return <div className="page"><div className="container"><div className="empty-state"><div className="eyebrow">404</div><h1>Nothing here.</h1><p>The requested resource does not exist.</p><Link className="button button-primary" to="/">Return home</Link></div></div></div>}
