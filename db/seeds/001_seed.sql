INSERT OR IGNORE INTO roles (id, name) VALUES
('role_user', 'user'),
('role_admin', 'admin');

INSERT OR IGNORE INTO categories (id, name, slug) VALUES
('cat-ai','Artificial Intelligence','artificial-intelligence'),
('cat-dev','Developer Tools','developer-tools'),
('cat-weather','Weather','weather'),
('cat-geo','Geography','geography'),
('cat-space','Space','space'),
('cat-crypto','Cryptocurrency','cryptocurrency');

INSERT OR IGNORE INTO api_providers (id, name, slug, website_url, docs_url) VALUES
('prov-restcountries','REST Countries','rest-countries','https://restcountries.com/','https://restcountries.com/'),
('prov-typicode','Typicode','typicode','https://typicode.com/','https://jsonplaceholder.typicode.com/'),
('prov-openmeteo','Open-Meteo','open-meteo','https://open-meteo.com/','https://open-meteo.com/'),
('prov-github','GitHub','github','https://github.com/','https://docs.github.com/en/rest'),
('prov-nasa','NASA','nasa','https://www.nasa.gov/','https://api.nasa.gov/'),
('prov-coingecko','CoinGecko','coingecko','https://www.coingecko.com/','https://docs.coingecko.com/');

INSERT OR IGNORE INTO api_catalog
(id, slug, name, provider_id, description, category_id, base_url, official_url, docs_url, auth_type, pricing_model, status, verification_confidence)
VALUES
('api-restcountries','rest-countries','REST Countries','prov-restcountries','Country, capital, currency, language, flag and regional data.','cat-geo','https://restcountries.com/v3.1','https://restcountries.com/','https://restcountries.com/','none','free','operational','endpoint_verified'),
('api-jsonplaceholder','jsonplaceholder','JSONPlaceholder','prov-typicode','Free fake REST API for testing and prototyping HTTP clients.','cat-dev','https://jsonplaceholder.typicode.com','https://jsonplaceholder.typicode.com/','https://jsonplaceholder.typicode.com/','none','free','operational','endpoint_verified'),
('api-openmeteo','open-meteo','Open-Meteo','prov-openmeteo','Open-source weather API with forecast and historical weather data.','cat-weather','https://api.open-meteo.com/v1','https://open-meteo.com/','https://open-meteo.com/','none','free','untested','unverified'),
('api-github','github','GitHub REST API','prov-github','Programmatic access to repositories, users, issues, pull requests and more.','cat-dev','https://api.github.com','https://github.com/','https://docs.github.com/en/rest','bearer','free-tier','authentication-required','authentication-required'),
('api-nasa','nasa','NASA APIs','prov-nasa','Public space and science datasets including astronomy imagery.','cat-space','https://api.nasa.gov','https://www.nasa.gov/','https://api.nasa.gov/','api-key','free-tier','authentication-required','authentication-required'),
('api-coingecko','coingecko','CoinGecko API','prov-coingecko','Cryptocurrency market and asset data.','cat-crypto','https://api.coingecko.com/api/v3','https://www.coingecko.com/','https://docs.coingecko.com/','api-key','free-tier','authentication-required','authentication-required');
