# Security

## Reporting

Do not publish exploitable details or credentials in public issues. Responsible disclosure should include reproduction steps and impact.

## Platform principles

- Never trust user-supplied URLs.
- Never log API keys or authorization headers.
- Never treat HTTP 200 from a homepage as functional verification.
- Never expose cloud metadata or internal destinations through the playground.
- Never use provider credentials without authorization.
- Never claim legal permission from technical accessibility.

## Secrets

Use Cloudflare secrets for platform-level credentials.

User-managed credentials require authenticated ownership checks and encryption before production persistence is enabled.

## Current starter limitation

The initial outbound policy covers common IPv4 private ranges and internal hostnames. IPv6 private/reserved destination handling and DNS rebinding defenses must be completed before broad public proxy-style usage.
