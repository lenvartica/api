import type { ReactNode } from "react";
import { ShieldCheck, LockKeyhole, GlobeLock, FileWarning } from "lucide-react";

function SecurityItem({
  icon,
  title,
  text,
}: {
  icon: ReactNode;
  title: string;
  text: string;
}) {
  return (
    <div className="security-item">
      <div className="feature-icon">{icon}</div>
      <div>
        <h3>{title}</h3>
        <p>{text}</p>
      </div>
    </div>
  );
}

export default function Security() {
  return (
    <div className="page">
      <div className="container narrow">
        <div className="page-heading">
          <div>
            <div className="eyebrow">SECURITY</div>
            <h1>Security architecture</h1>
            <p>
              DECAN API HUB treats outbound request execution as an untrusted-input boundary.
            </p>
          </div>
        </div>

        <div className="security-list">
          <SecurityItem
            icon={<GlobeLock />}
            title="SSRF controls"
            text="HTTPS by default, private and loopback destination rejection, metadata endpoint protection, redirect revalidation and bounded execution."
          />
          <SecurityItem
            icon={<LockKeyhole />}
            title="Credential handling"
            text="Secrets are never hardcoded, logged or returned from the execution API. Production credential storage requires encryption and ownership controls."
          />
          <SecurityItem
            icon={<FileWarning />}
            title="Legal boundaries"
            text="Catalog visibility does not imply proxy, redistribution, caching or commercial rights. Provider terms remain authoritative."
          />
          <SecurityItem
            icon={<ShieldCheck />}
            title="Honest verification"
            text="Connectivity, endpoint verification and functional verification remain separate states. No synthetic uptime is generated."
          />
        </div>
      </div>
    </div>
  );
}
