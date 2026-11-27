import type { LinksFunction, MetaFunction } from "react-router";
import { Links, Meta, Outlet, Scripts, ScrollRestoration } from "react-router";
import stylesheet from "./styles/global.css?url";
import { AppShell } from "./components/AppShell";

export const links: LinksFunction = () => [
  { rel: "stylesheet", href: stylesheet },
  { rel: "preconnect", href: "https://fonts.googleapis.com" },
  { rel: "preconnect", href: "https://fonts.gstatic.com", crossOrigin: "anonymous" },
  {
    rel: "stylesheet",
    href: "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap",
  },
];

export const meta: MetaFunction = () => [
  { title: "DECAN API HUB — Every API. One Developer Workspace." },
  {
    name: "description",
    content:
      "Discover APIs, test endpoints, explore documentation, monitor reliability, and build integrations in one developer workspace.",
  },
  { name: "theme-color", content: "#07111f" },
];

export default function App() {
  return (
    <html lang="en">
      <head>
        <Meta />
        <Links />
      </head>
      <body>
        <AppShell>
          <Outlet />
        </AppShell>
        <ScrollRestoration />
        <Scripts />
      </body>
    </html>
  );
}
