export type ApiRecord = {
  slug: string;
  name: string;
  provider: string;
  description: string;
  category: string;
  auth: string;
  pricing: string;
  verified: boolean;
  status: "Operational" | "Authentication Required" | "Untested";
  baseUrl: string;
  docs: string;
  tags: string[];
  methods: string[];
};

export const catalog: ApiRecord[] = [
  {
    slug: "rest-countries",
    name: "REST Countries",
    provider: "REST Countries",
    description: "Country, capital, currency, language, flag and regional data.",
    category: "Geography",
    auth: "None",
    pricing: "Free",
    verified: true,
    status: "Operational",
    baseUrl: "https://restcountries.com/v3.1",
    docs: "https://restcountries.com/",
    tags: ["countries", "geography", "open-data"],
    methods: ["GET"],
  },
  {
    slug: "jsonplaceholder",
    name: "JSONPlaceholder",
    provider: "Typicode",
    description: "Free fake REST API for testing and prototyping HTTP clients.",
    category: "Developer Tools",
    auth: "None",
    pricing: "Free",
    verified: true,
    status: "Operational",
    baseUrl: "https://jsonplaceholder.typicode.com",
    docs: "https://jsonplaceholder.typicode.com/",
    tags: ["testing", "rest", "json"],
    methods: ["GET", "POST", "PUT", "PATCH", "DELETE"],
  },
  {
    slug: "open-meteo",
    name: "Open-Meteo",
    provider: "Open-Meteo",
    description: "Open-source weather API with forecast and historical weather data.",
    category: "Weather",
    auth: "None",
    pricing: "Free",
    verified: false,
    status: "Untested",
    baseUrl: "https://api.open-meteo.com/v1",
    docs: "https://open-meteo.com/",
    tags: ["weather", "forecast", "climate"],
    methods: ["GET"],
  },
  {
    slug: "github",
    name: "GitHub REST API",
    provider: "GitHub",
    description: "Programmatic access to repositories, users, issues, pull requests and more.",
    category: "Developer Tools",
    auth: "Bearer token",
    pricing: "Free tier",
    verified: false,
    status: "Authentication Required",
    baseUrl: "https://api.github.com",
    docs: "https://docs.github.com/en/rest",
    tags: ["git", "repositories", "developer"],
    methods: ["GET", "POST", "PATCH", "DELETE"],
  },
  {
    slug: "nasa",
    name: "NASA APIs",
    provider: "NASA",
    description: "Public space and science datasets including astronomy imagery.",
    category: "Space",
    auth: "API key",
    pricing: "Free tier",
    verified: false,
    status: "Authentication Required",
    baseUrl: "https://api.nasa.gov",
    docs: "https://api.nasa.gov/",
    tags: ["space", "science", "astronomy"],
    methods: ["GET"],
  },
  {
    slug: "coingecko",
    name: "CoinGecko API",
    provider: "CoinGecko",
    description: "Cryptocurrency market and asset data.",
    category: "Cryptocurrency",
    auth: "API key",
    pricing: "Free tier",
    verified: false,
    status: "Authentication Required",
    baseUrl: "https://api.coingecko.com/api/v3",
    docs: "https://docs.coingecko.com/",
    tags: ["crypto", "markets", "coins"],
    methods: ["GET"],
  },
];

export const categories = [...new Set(catalog.map((x) => x.category))].sort();
export const providers = [...new Set(catalog.map((x) => x.provider))].sort();

export function findApi(slug: string) {
  return catalog.find((x) => x.slug === slug);
}
