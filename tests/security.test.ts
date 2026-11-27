import { describe, expect, it } from "vitest";

function isPrivateHostname(hostname: string) {
  const h = hostname.toLowerCase();
  return h === "localhost" || h.endsWith(".localhost") || h.endsWith(".internal") || h === "metadata.google.internal";
}
function isPrivateIpv4(hostname: string) {
  const parts = hostname.split(".").map(Number);
  if (parts.length !== 4 || parts.some(Number.isNaN)) return false;
  const [a,b] = parts;
  return a === 10 || a === 127 || a === 0 || (a === 169 && b === 254) || (a === 172 && b >= 16 && b <= 31) || (a === 192 && b === 168);
}
function validate(raw: string) {
  const u = new URL(raw);
  if (!["https:","http:"].includes(u.protocol)) throw new Error("protocol");
  if (u.username || u.password) throw new Error("credentials");
  if (isPrivateHostname(u.hostname) || isPrivateIpv4(u.hostname)) throw new Error("private");
}
describe("outbound URL policy", () => {
  it("rejects localhost", () => expect(() => validate("http://localhost:8787")).toThrow());
  it("rejects RFC1918", () => expect(() => validate("http://192.168.1.1")).toThrow());
  it("rejects embedded credentials", () => expect(() => validate("https://user:pass@example.com")).toThrow());
  it("allows ordinary HTTPS", () => expect(() => validate("https://example.com")).not.toThrow());
});
