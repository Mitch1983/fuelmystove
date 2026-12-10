# fuelmystove.co.uk

Static price comparison site for log burner and multi-fuel stove fuel.

- `public/index.html` – the site (no build step)
- `public/prices.json` – product prices, updated weekly by an automated price check
- `wrangler.jsonc` – tells Cloudflare Workers to serve the `public` folder as a static site

Deploy: Cloudflare Workers connected to this repo. Build command: none. Deploy command: `npx wrangler deploy`.
