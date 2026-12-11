# Franchise Map Malaysia: Tech Stack Options

> Status: **stack decided** · options written 2026-12-09, decisions recorded 2026-12-09 → 2026-12-11 (see **§9 Decisions**)
>
> **Chosen stack:** Next.js + TypeScript on **Vercel** · MapLibre (`react-map-gl`) + **OpenFreeMap** tiles · **Spring Boot** (Java) API on **Render** free (own workspace, kept awake by UptimeRobot) · **Neon PostgreSQL + PostGIS**, schema via **Flyway** · **Python** pipeline (uv, httpx, pydantic, psycopg; geo merge in PostGIS SQL) · **GitHub Actions** weekly in a public repo.
> Replaces the "first proposal" in `mvp-requirements.md` §5–§6 once decisions are recorded in §9 below.
> Already decided: **Python for the data pipeline**, English only, free tiers preferred, solo developer, **OpenFreeMap tiles**, **a real backend API + database from day one**.
> Purpose: **learning first** (not job-hunting). The user decides; this file explains each option well enough to decide without taking anyone's word for it.
>
> **How to read this file:** §0–§8b compare options layer by layer. **Part B** explains every term (SSR, hydration, JVM, cold start, CDN, PostGIS, …) and how the options really differ in performance. **Part C** is a way to decide by measuring instead of trusting a recommendation.

---

## 0. What the project actually needs (the constraints that decide the stack)

| Property | Value | Consequence |
|---|---|---|
| Data size | ~5k–15k outlets, ~50 brands | 1–3 MB of GeoJSON, ~200–500 KB gzipped. **Fits in the browser.** No server-side query is needed. |
| Change rate | Weekly batch refresh | The whole site can be **rebuilt from data**. No live writes. |
| Pages | ~50 brand pages, 16 state pages, ~160 district pages, map, compare table, about | ~250 pages known at build time → **static generation** works for every page. |
| SEO | Brand and area pages must be indexable | Pages must ship real HTML, not a blank SPA shell. |
| Interactivity | One heavy page (the map), one medium (sortable compare table), the rest is mostly reading | Most pages need little or no JavaScript. |
| Team | One person, part time | Fewer moving parts beats "proper" architecture. Two languages (Python + JS/TS) is already the budget. |
| Cost | RM0/month | Static hosting + free tile source + GitHub Actions. |
| Portfolio | Should show judgement and be recognisable to reviewers | Tension between "popular" (React/Next) and "well-fitted" (Astro, etc.). See §8. |

**Key insight:** this is a *static data site with one interactive map*, not a web app. That makes content-first frameworks a natural fit and makes a backend unnecessary for the MVP.

---

## 1. Frontend / site framework

| Option | How it would work here | Strengths for this project | Weaknesses for this project |
|---|---|---|---|
| **A. Astro** (+ TypeScript; map as an "island", optionally in Svelte/Preact/React) | Pages are generated from `brands.json` / `areas.json` at build time via `getStaticPaths`. Zero JS by default; the map component hydrates only on pages that need it. | Built for exactly this shape (content pages + a few interactive islands). Smallest JS bundles → best Lighthouse/SEO with no effort. Can use any UI library *inside* islands, so React skills still apply. Content collections give typed data (Zod schemas). Static output deploys anywhere. Pairs well with **Pagefind** for free static search. | Less familiar to recruiters than Next.js. Rich app-like state across pages (e.g. filters that persist between map and table) needs a small store (nanostores) or URL params. Smaller ecosystem than React. |
| **B. Next.js** (App Router, `output: 'export'` static) — the original draft | Static export of every brand/area page; `react-map-gl` for the map. | Most recognised name in job listings, especially in Malaysia/SEA. Huge ecosystem (shadcn/ui, TanStack Table). If you later want server features (accounts, API routes), they are one step away. | Heavier than needed: ships React on every page, even pure-text ones. App Router concepts (server vs client components, caching) are overhead for a static site. Static export drops some features (image optimisation, ISR). Best experience is tied to Vercel. Reads as "the default AI stack" — which is your concern. |
| **C. SvelteKit** (`adapter-static`, prerender everything) | Same prerendering model as Next, but Svelte components. `svelte-maplibre` for the map. | Less code than React for the same UI; reactive state is built in, which suits filters and the compare table. Small bundles. Well liked by developers; shows you can work outside React. | Smaller job market than React. Fewer ready-made UI kits (though shadcn-svelte and Bits UI exist). Svelte 5 "runes" changed the API in 2024, so older tutorials are outdated. |
| **D. Python-generated static site** (the pipeline renders HTML with **Jinja2**; plain TS/JS + MapLibre for the map; optional HTMX-style sprinkles not needed) | The export step writes `site/brands/tealive/index.html` etc. directly. A small Vite-bundled JS file powers the map and table. | **One main language.** No Node framework to learn or keep up to date. Pipeline and site share the same data models (pydantic). Very fast builds, nothing between data and HTML. Unusual and memorable for a portfolio if done cleanly. | You rebuild things frameworks give for free: layouts, asset hashing, sitemaps, image handling, dev server with hot reload. Interactive parts in plain JS get messy as they grow. Weaker signal for front-end roles. |
| *E. Server-rendered Python (Django / FastAPI + HTMX)* | A running Python server renders pages on request. | Fully Python; HTMX gives interactivity without a JS framework; natural path to accounts/forms later. | **Needs a always-on server**, which breaks the "free static hosting" model: free tiers sleep (Render free spins down after ~15 min idle → 30–60 s cold start, bad for SEO and first impressions). Nothing in the MVP needs a server. **Not recommended for MVP.** |
| *F. Observable Framework / Evidence* | Data-app site generators: Markdown pages + charts; Observable runs **Python data loaders** at build time; Evidence uses SQL over DuckDB. | Beautiful charts and data pages with little code; Python loaders fit your pipeline. Interesting for the area-statistics side. | Built for dashboards and reports, not a product-style site with a custom map UX. Less control over routing, SEO details and design. Worth a look for a later "data stories" section, not as the main framework. |

**Verdict for this project:** A (Astro) fits the shape best; B (Next.js) wins on recognisability; C (SvelteKit) is the "good taste" middle; D is the minimalist all-Python route.

---

## 2. Map rendering library

| Option | Strengths here | Weaknesses here |
|---|---|---|
| **MapLibre GL JS** | WebGL, vector tiles, handles 10k–100k points smoothly. **Built-in clustering** on GeoJSON sources, data-driven styling (colour by brand/category), filters on the GPU via `setFilter` (instant brand/category toggles). Open-source fork of Mapbox GL; no key needed. Wrappers: `react-map-gl`, `svelte-maplibre`, or plain JS (works fine in an Astro island). | Bundle is large (~250 KB gzip). Styling vector tiles has a learning curve. WebGL can be heavy on very old phones. |
| **Leaflet** (+ `Leaflet.markercluster` or `supercluster`) | Simplest API, huge plugin ecosystem, light (~40 KB). Easy to learn in a day. | DOM/canvas markers: 10k points work only with clustering and care; filtering re-builds layers. Raster tiles look less crisp; vector tiles need a plugin. Looks "older" in a portfolio. |
| **OpenLayers** | Most complete GIS toolkit (projections, WFS, editing, vector tiles). Very stable. | Verbose API, heavier learning curve, features you don't need. Common in government/GIS work, uncommon in product sites. |
| **deck.gl** (usually on top of MapLibre) | Best for big-data visuals: hexbin/heatmap "outlet density", arcs, 1M+ points. A density layer would look great on area pages. | Overkill for the core map; large bundle; adds a second rendering model. Best used as an **add-on later**, not the base. |

**Verdict:** MapLibre is the right base (not just the popular choice: clustering + GPU filtering are exactly what the filters need). Leaflet is the fallback if you want the gentlest learning curve. deck.gl is a possible v2 add-on for density heatmaps.

### 2b. Basemap tiles

| Option | Cost / limits | Notes |
|---|---|---|
| **OpenFreeMap** | Free, no key, no request limit stated; donation-funded | Vector tiles with OSM data, several styles (Liberty, Positron, Bright). Zero setup. Risk: a free community service with no SLA. |
| **MapTiler Cloud** (free plan) | Free tier with a monthly request cap; key required (can be domain-restricted); non-commercial on free plan | Polished styles, also offers geocoding. Hitting the cap stops the map. |
| **Protomaps / PMTiles, self-hosted** | Malaysia extract is a single static file (order of a few hundred MB); host on **Cloudflare R2** (10 GB free, no egress fees) | No third-party dependency at all; you control the style. Single file read with HTTP range requests, no tile server. Excellent portfolio talking point. Costs a little setup time and a yearly re-extract. |
| Carto / Stadia / Esri free basemaps | Free for low-traffic or non-commercial use, keys/terms vary | Fine fallbacks; check terms. |

**Verdict:** start with **OpenFreeMap** (zero setup); move to **self-hosted PMTiles on R2** if you want independence or as a portfolio upgrade. Keep the style URL in config so the switch is one line.

**Outlet points themselves:** with ~10k points, ship them as one GeoJSON (or per-brand files) and let MapLibre cluster in the browser. Converting points to PMTiles/vector tiles (via `tippecanoe`) only becomes worth it above ~100k points.

---

## 3. Data pipeline (Python)

### 3a. Structure / orchestration

| Option | Fits when | Trade-offs |
|---|---|---|
| **Plain scripts + a small CLI** (`typer` or `argparse`; steps: `fetch → normalise → diff → export`), run with `uv` | ~50 sources, weekly batch, one person | Least to learn and debug. You write your own retry/caching (`httpx` + `hishel` cache or a simple on-disk cache) and logging. Easy to run in GitHub Actions. **Best start.** |
| **Scrapy** for the fetchers (plain Python for the rest) | You write many store-locator spiders, or want to **contribute spiders to All the Places** (ATP is Scrapy-based) | Built-in throttling, retries, robots.txt, item pipelines. ATP compatibility is a real plus. Heavier framework, Twisted-based, overkill for JSON-API locators that are one `httpx.get` each. |
| **Prefect** (open-source, optional Prefect Cloud free tier) | You want a UI with run history, retries and alerts per brand | Nice observability; decorators on plain functions, so low lock-in. Another service and concept set for a weekly job. |
| **Dagster** | You want asset lineage ("outlets.geojson depends on these 50 brand assets") as a portfolio showcase for data-engineering roles | Strong data-engineering signal; steepest setup; needs somewhere to run the UI/daemon. Overkill for the MVP. |

**Verdict:** plain scripts now; write locator fetchers in a shape that can be ported into ATP-style Scrapy spiders later. Orchestrators only if the portfolio target is data engineering.

### 3b. Libraries

| Need | Recommended | Alternatives |
|---|---|---|
| HTTP | `httpx` (sync is fine), with polite rate limiting | `requests`; Scrapy if chosen above |
| Validation / models | `pydantic` v2 (one `Outlet` and `Brand` model shared by every step) | `msgspec` (faster), `attrs` |
| Point-in-polygon (state/district) | **`shapely` 2** with `STRtree` — tiny dependency, fast enough for 15k points | `geopandas.sjoin` (friendlier, but pulls in pandas + pyogrio); **DuckDB `spatial`** (`ST_Contains` in SQL) |
| Tabular transforms, diffs, aggregates (outlets per area, missing brands, per 100k) | **DuckDB** (SQL over CSV/JSON/Parquet, one pip install, no server) | `polars`, `pandas` |
| Geocoding | `geopy` Nominatim wrapper with 1 req/s + on-disk cache | Photon (Komoot) as fallback |
| Dedupe | Custom: same brand within ~30 m (haversine or DuckDB spatial) + name similarity (`rapidfuzz`) | — |
| Tooling | `uv` (env + lockfile), `ruff`, `pytest` | Poetry, pip-tools |

---

## 4. Storage

| Option | What it is here | Strengths | Weaknesses |
|---|---|---|---|
| **A. Files in git** (canonical data as sorted CSV/NDJSON; site files as JSON/GeoJSON) | The pipeline commits `data/outlets.csv` etc.; history = change log ("git scraping" pattern) | Free, transparent, diffs show openings/closings per week, no service to run. Site build just reads files. | Repo grows a little each week (compresses well; fine at this size). Querying history means walking git. One-line-per-outlet, sorted output is required for clean diffs. |
| **B. SQLite (or SpatiaLite) file** as pipeline state, exported to JSON for the site | One `franchise.db` holds outlets with `first_seen`/`last_seen` | Real queries and constraints; easy diffs in SQL. Can be browsed with **Datasette** (great portfolio extra: a public, queryable data explorer). | Binary file in git diffs poorly (store it as a release asset or regenerate it); Datasette needs a host to be public. |
| **C. DuckDB + Parquet/GeoParquet** | Pipeline works in DuckDB; snapshots saved as Parquet per run | Fast analytical SQL, columnar snapshots make history queries easy; GeoParquet is the modern geo exchange format. DuckDB-WASM could even query in the browser. | Parquet is binary (no readable git diffs). DuckDB-WASM in the browser is several MB — too heavy for the public site. |
| **D. Postgres + PostGIS (Supabase / Neon free tier)** | Hosted database; site reads from it or from exports | Proper spatial SQL; needed if you add accounts, submissions or server-side geo queries. Supabase adds auth and storage. | A service to manage; free projects **pause after inactivity** (Supabase: ~1 week) or have compute limits; the site would need an API layer or build-time export anyway. **Not needed for MVP.** |
| *E. PMTiles / FlatGeobuf for the points* | Serving format, not a database | Efficient for 100k+ points (only load what's in view) | Unnecessary at 10k points. |

**Verdict:** **A + C-lite**: canonical data as sorted CSV/NDJSON in git (readable diffs), DuckDB used *as a tool* inside the pipeline for joins and aggregates, JSON/GeoJSON exported for the site. Postgres only when a §7 trigger happens.

---

## 5. Scheduling (weekly refresh)

| Option | Cost | Notes |
|---|---|---|
| **GitHub Actions cron** | Free (public repo: unlimited minutes; private: 2,000 min/month) | Runs the pipeline, commits data, triggers deploy. Caveats: cron start can be delayed; scheduled workflows are auto-disabled after 60 days without repo activity (the weekly data commit normally prevents this); **some store locators block cloud/datacenter IPs** (GitHub runs on Azure) — those brands may need a local run. |
| **Local machine** (Windows Task Scheduler / cron) + `git push` | Free | Residential IP avoids bot blocks; but depends on your PC being on. Good fallback for blocked brands. |
| **Prefect Cloud / Dagster+** free tiers | Free tier, limits apply | Scheduler + UI, but they still need a worker/runner somewhere (often GitHub Actions or your PC anyway). |
| **Render / Railway / Fly.io cron** | Render cron jobs are not on the free plan; Railway/Fly have small trial credits | Only makes sense if you already have a server there. |
| **Cloudflare Workers Cron Triggers** | Free | JS only, short CPU time — not suited to a Python pipeline. |

**Verdict:** GitHub Actions cron + manual "Run workflow" button; local run as the fallback for brands whose locators block datacenter IPs.

---

## 6. Hosting

| Option | Free tier highlights | Caveats |
|---|---|---|
| **Cloudflare Pages** | Unlimited bandwidth and requests for static files, 500 builds/month, free custom domains, global CDN; **R2** next door for PMTiles; Workers if a tiny API is ever needed | 25 MB per-file limit (PMTiles must go to R2). Dashboard is less beginner-friendly than Vercel. |
| **Vercel** (Hobby) | Excellent DX, preview deployments, best Next.js support | Hobby plan is **non-commercial only** (ads/affiliate/sponsorship later would need Pro, ~US$20/month); bandwidth limits on Hobby. |
| **Netlify** (Free) | Good DX, forms built in (useful for "report a wrong location"), preview deploys | Free plan moved to a monthly credit system in 2025 — bandwidth/build overage pauses the site. |
| **GitHub Pages** | Simplest: deploy from Actions in the same repo | 1 GB site limit, ~100 GB/month soft bandwidth, no preview deploys, terms discourage commercial use. Fine for a portfolio. |
| *Render / Fly.io* | Only needed for a running server (Django/FastAPI/Datasette) | Render free web services sleep; Fly requires a card. Not needed for a static site. |

**Verdict:** **Cloudflare Pages** (no bandwidth worries, commercial-friendly, R2 for self-hosted tiles). Vercel is the natural pick only if you choose Next.js and keep the site non-commercial. GitHub Pages is the zero-account option.

### 6b. Hosting deep-dive (all aspects)

**Traffic estimate used below:** a portfolio/niche site, ~1k–10k visits/month. A map visit costs ~1 MB from *our* host (MapLibre JS + outlets GeoJSON gzipped + page); basemap tiles come from OpenFreeMap, not our host. So **~1–10 GB/month**. Every option below handles that for free; the differences are in everything else.

Options compared: **Cloudflare** (Pages, or Workers with static assets — Cloudflare now steers *new* projects to Workers static assets; Pages still works and is not sunset), **Vercel** Hobby, **Netlify** Free, **GitHub Pages**, **AWS S3 + CloudFront** (set up with Terraform), **AWS Amplify Hosting**, **Azure Static Web Apps** Free, **Firebase Hosting** (Spark).

| Aspect | Cloudflare | Vercel | Netlify | GitHub Pages | AWS S3 + CloudFront | AWS Amplify | Azure SWA | Firebase Hosting |
|---|---|---|---|---|---|---|---|---|
| **Free static bandwidth** | Unmetered | ~100 GB/mo | Credit-based (roughly 15–30 GB effective) | ~100 GB/mo soft | 1 TB/mo CloudFront always-free | Free only during AWS free plan, then pay-as-you-go (cents) | 100 GB/mo, no overage on Free | ~360 MB/day (~10 GB/mo) |
| **What happens over the limit** | Keeps serving | Asked to upgrade / paused | **Site paused** until next cycle | GitHub may contact you | You pay (cents/GB) | You pay | Blocked | Blocked until next day |
| **Commercial use on free tier** | Allowed | **Not allowed (Hobby)** | Allowed | Discouraged | Allowed (you pay usage) | Allowed | Hobby-intended, no SLA | Allowed |
| **Credit card required** | No | No | No | No | **Yes** | **Yes** | Yes (Azure account) | No (Spark) |
| **Malaysia/SEA latency** | PoP in Kuala Lumpur, excellent | Good (SG edge) | Good (SG) | OK (Fastly CDN) | Excellent (KL & SG edges) | Excellent (CloudFront) | Good (global CDN) | Good (Fastly/Google CDN) |
| **Preview deploys per PR** | Yes | Yes (best) | Yes | No | DIY | Yes | Yes (3 envs) | Yes (preview channels) |
| **Setup effort** | Low: connect repo or `wrangler deploy` from Actions | Lowest | Low | Lowest (Actions → Pages) | **High**: bucket, OAC, distribution, certificate, DNS, invalidation — best via Terraform | Medium | Medium | Low (CLI) |
| **Ongoing maintenance** | Very low; watch the Pages→Workers move | Very low | Low; watch credit usage | Very low | Medium: IAM keys/OIDC, cost alerts, Terraform state | Low–medium | Low–medium | Low |
| **Lock-in / portability** | Low for a static site (just files) | Low if static export; high if using Next server features | Low | None | Low (plain files) | Medium | Low–medium | Low |
| **Path to a backend later** | Workers (JS/TS; Python Workers in beta), D1 SQLite, R2 | Serverless functions (Node/Python) | Functions (Node/Go) | None | Lambda / ECS / App Runner — the "real" enterprise path | Lambda via Amplify Gen 2 | Azure Functions (C#, Python, JS) built in | Cloud Functions / Cloud Run |
| **Fit with each framework** | Any static output; Astro & SvelteKit first-class | Best for Next.js | Any | Any static | Any static | Any static; Next SSR supported | Any static; Next hybrid supported | Any static |
| **Enterprise / CV signal** | Medium (Cloudflare is widely used at the edge) | Medium (startups, product companies) | Low–medium | Low | **High** (AWS is the most-listed cloud in job ads; Terraform is a core skill) | Medium–high | **High in banks/government/MS shops** | Medium |
| **Extras** | R2 (PMTiles), Web Analytics free, KV, D1 | Analytics (limited free), OG image tooling | Built-in forms (good for "report a wrong location") | — | Everything AWS has | — | Built-in auth | Analytics via Google |

**Reading the table:**
- **Cheapest to run and forget:** Cloudflare or GitHub Pages.
- **Best developer experience:** Vercel (if Next.js and non-commercial), then Cloudflare/Netlify.
- **Best enterprise/CV signal:** AWS S3 + CloudFront provisioned with **Terraform** and deployed from GitHub Actions via **OIDC** (no stored keys). It costs a card on file, a cost alert, and a day of setup, but it is the setup enterprises actually run. Azure SWA is the equivalent for Microsoft-shop employers.
- **Avoid for this project:** Firebase (tight daily bandwidth), Netlify (site pauses on overage), Amplify (no advantage over S3+CloudFront for a static site).
- A static site is portable: moving hosts later is a few hours of work, so this choice is less permanent than the framework choice.

---

## 7. When would a backend server become necessary?

Not for the MVP. A server (or serverless functions) becomes necessary when **one of these** is true:

1. **User-generated writes:** accounts, saved favourites, reviews, franchisor self-submission, lead forms that store data. *(Workaround before then: "report a wrong location" opens a prefilled GitHub issue, or uses Netlify Forms / Tally / Formspree.)*
2. **Data too big for the browser:** roughly **>50k–100k outlets**, or many attributes per outlet, so you can't ship the full set. *(Middle step before a server: per-brand files, or PMTiles/FlatGeobuf for points — still static.)*
3. **Arbitrary server-side queries** that can't be precomputed: e.g. "all brands within 2 km of any address, ranked by competition", drive-time catchments, or joins across large datasets per request.
4. **Secrets at request time:** calling a paid API (geocoding, Places, LLM) whose key can't be exposed or domain-restricted in the browser.
5. **Freshness faster than a rebuild:** near-real-time data (minutes, not weeks).
6. **Per-user or per-request content for SEO** that can't be generated at build time (e.g. millions of address-based pages).

When it happens, the smallest step is **serverless functions** (Cloudflare Workers / Vercel Functions) reading from **Supabase/Neon Postgres + PostGIS**, keeping the rest of the site static.

---

## 8. Recommended combination and alternatives

### ★ Recommended: "Static Astro + Python data" (best fit)

| Layer | Choice |
|---|---|
| Site | **Astro + TypeScript**, Tailwind; interactive islands (map, compare table) in **Svelte** or **React** (your pick); Pagefind for search |
| Map | **MapLibre GL JS**, GeoJSON clustering + GPU filters |
| Tiles | **OpenFreeMap** now → self-hosted **Protomaps PMTiles on Cloudflare R2** later |
| Pipeline | **Python 3.12 plain scripts** (`uv`, `httpx`, `pydantic`, `shapely`, **DuckDB**, `geopy`), CLI with `fetch / normalise / diff / export` |
| Storage | Sorted **CSV/NDJSON in git** as source of truth; exported JSON/GeoJSON for the site |
| Scheduling | **GitHub Actions** weekly cron + manual trigger; local run fallback |
| Hosting | **Cloudflare Pages** (+ R2) |

*Why:* matches the "static data site + one map" shape exactly, smallest JS and best SEO by default, RM0 with no bandwidth worries, and the choices are explainable in an interview ("I picked Astro because 95% of pages are content…"), which is the opposite of a default stack.

### Alternative 1: "Mainstream React" (best recognisability)

Next.js (static export) + TypeScript + Tailwind/shadcn + `react-map-gl` (MapLibre) + OpenFreeMap; same Python pipeline and git storage; GitHub Actions; **Vercel** (or Cloudflare Pages). Choose this if the portfolio's main goal is front-end/React job applications in Malaysia/SEA, where Next.js is most often listed.

### Alternative 2: "All-Python, minimal JS" (fewest moving parts)

The pipeline also renders the site: **Jinja2 templates** → static HTML, one small **Vite + TypeScript** bundle for the MapLibre map and compare table; same storage/scheduling; **GitHub Pages** or Cloudflare Pages. Choose this if you want to live mostly in Python and position the project as data/geo engineering rather than front-end. (Optional extra: **Datasette** over the SQLite export for a public data explorer.)

### Comparison at a glance

| | Recommended (Astro) | Alt 1 (Next.js) | Alt 2 (All-Python) |
|---|---|---|---|
| Fit to "static site + one map" | ●●● | ●●○ | ●●● |
| Page speed / SEO by default | ●●● | ●●○ | ●●● |
| Learning load (beyond Python) | Medium | Medium–high | Low |
| Recruiter recognition | ●●○ | ●●● | ●○○ (front-end) / ●●○ (data) |
| Path to a backend later | Good (add functions/API) | Best (API routes) | Weaker (would add FastAPI) |
| Running cost | RM0 | RM0 (non-commercial on Vercel) | RM0 |

---

## 8b. Enterprise / job-market lens

The user wants the stack to help with job hunting and to reflect what enterprises use, not only what fits a static site best.

### What Malaysian employers list (2026 snapshot)

Recruiter guides (Randstad, Reeracoen) list React/Node.js, Python, Java and C#/.NET as the main developer skills; job boards show React with Node or .NET, **Angular with .NET or Java** (common in banks, insurers, GLCs, MNC shared-service centres), **Java Spring Boot** (banks, telcos, e-commerce), and AWS as the most common cloud, with Azure strong in Microsoft-shop enterprises and government. This is a snapshot of listings and recruiter guides, not a count of postings.

### The honest point

For a portfolio reviewer, the **framework of the front page is a small part of the signal**. What enterprise interviewers look for in a side project, and what this project can show without wasting effort:

| Signal | How this project can show it |
|---|---|
| TypeScript, typed data contracts | Shared schema for `brands.json`/`outlets` (Zod on the site, pydantic in Python) |
| A real API with a reason to exist | A read-only **outlets API** with spatial queries ("brands within 2 km", bbox, per-district stats) on Postgres + PostGIS — useful to other developers too |
| SQL + data modelling | PostGIS schema, migrations, indexes; `first_seen`/`last_seen` history |
| Containers | Dockerfile for the pipeline and the API |
| CI/CD | GitHub Actions: lint, test, build, deploy, scheduled pipeline |
| Infrastructure as code | **Terraform** for hosting, DNS, database |
| Cloud | AWS (most listed) or Azure |
| Testing | pytest for pipeline; Playwright for key pages |
| Observability | Pipeline run report, error alerts, uptime check |
| Written decisions | This file + short ADRs in `docs/` |

**Recommended framing:** keep the **public site static** (fast, SEO, RM0, works even if the API sleeps) and add an **optional API layer as a planned milestone** — so the backend exists for a real feature, not only for the CV.

### Enterprise-flavoured stack sets

| | **E1. React + Python API on AWS** | **E2. Angular + Spring Boot / .NET** | **E3. React + Python API, low-ops cloud** |
|---|---|---|---|
| Site | **Next.js + TypeScript** (static export for public pages) | **Angular** (built-in prerendering/SSG) | **Next.js + TypeScript** (static export) |
| Map | MapLibre via `react-map-gl` | MapLibre (plain, or `ngx-maplibre-gl`) | MapLibre via `react-map-gl` |
| API (milestone after MVP) | **FastAPI** (Python, shares pydantic models with pipeline), Docker | **Spring Boot** (Java) or **ASP.NET Core** (C#) | **FastAPI**, Docker |
| Database | Postgres + PostGIS (**Neon** free tier; RDS costs money) | Postgres + PostGIS (Neon) | Postgres + PostGIS (**Supabase** or Neon) |
| Pipeline | Python (decided) | Python (decided) | Python (decided) |
| API hosting | AWS Lambda (container image) or App Runner — low cost, card needed | Azure App Service F1 (limited) / Google Cloud Run (Java cold starts hurt unless native image) | **Google Cloud Run** free tier (scales to zero) or Render free (sleeps) |
| Static hosting | **S3 + CloudFront via Terraform** | Azure Static Web Apps or S3 + CloudFront | Cloudflare or Vercel |
| IaC / CI | Terraform + GitHub Actions (OIDC) | Terraform or Bicep + GitHub Actions | GitHub Actions (+ Terraform optional) |
| Best for job targets | Product companies, startups, data/platform roles; AWS listed in most ads | Banks, insurers, GLCs, MNC shared services | Same as E1 with less ops work |
| Cost | ~RM0–5/month (card on file, set a budget alert) | RM0 possible but fiddly | RM0 |
| Extra learning beyond Python | React/Next, Terraform, AWS IAM | Angular + Java or C# (**a third language**) | React/Next, Docker, Cloud Run |
| Risk for a solo part-time project | Medium (AWS setup time) | **High** (three languages, heavy frameworks for a small site) | Low–medium |

**How these compare with the earlier options:** the Astro recommendation (§8) is still the best *fit* for the product; E1/E3 trade some fit for stronger job signal; E2 matches a specific employer segment but roughly doubles the work.

---

# Part B: The concepts, explained in detail

Each subsection: what the thing is → how the options differ (including performance) → what matters for *this* project.

## B1. How a page gets to the browser (rendering models)

A web page is HTML (content), CSS (look) and JavaScript (behaviour). The big question is **where and when the HTML is produced**.

| Model | Where/when HTML is made | What the browser does | Good at | Bad at | Needs a running server? |
|---|---|---|---|---|---|
| **CSR** (client-side rendering, a "SPA") | Browser, after downloading JS | Gets an almost empty `<div id="root">`, downloads JS, JS fetches data and builds the page | App-like screens behind login (dashboards, admin panels) | First load is slow on phones; search engines see little until JS runs (Google can run JS, but later and less reliably; social previews can't) | No (static files) |
| **SSR** (server-side rendering) | Server, on **every request** | Gets full HTML immediately, then JS "hydrates" it | Pages that change per request or per user, always-fresh data | Server cost and latency per request; free hosts sleep → slow first hit | **Yes** |
| **SSG** (static site generation, "prerendering") | Build machine, **once per build** | Gets full HTML from a CDN instantly | Content that changes on a schedule (our brand/area pages change weekly) | Data is only as fresh as the last build; very large page counts make builds slow | No |
| **ISR** (incremental static regeneration, Next.js term) | Built once, then **re-generated in the background** after N seconds | Same as SSG | Big sites where most pages rarely change | Needs a host that supports it (Vercel, some others) → ties you to the host | Yes (serverless) |
| **Islands / partial hydration** (Astro's model) | Static HTML for the page; only marked components get JS | Most of the page has zero JS; the map "island" loads its JS alone | Content sites with a few interactive widgets — exactly our shape | Cross-island shared state needs extra care | No |

**Hydration** = the browser re-running the framework's components over server/build-made HTML so buttons and state work. It costs download + CPU time; that cost is what "ships less JS" frameworks try to avoid.

**What "performance" means for a site:** Google's **Core Web Vitals**: **LCP** (Largest Contentful Paint — when the main content appears; good < 2.5 s), **INP** (Interaction to Next Paint — how fast the page reacts to taps; good < 200 ms), **CLS** (layout jumps; good < 0.1). Measured with Lighthouse (Chrome DevTools) or PageSpeed Insights. These also feed search ranking.

**For this project:** brand and area pages → **SSG** (fresh weekly, SEO-perfect, free). Map page → mostly client-side (the map is inherently JS). With a backend from day one, SSG pages are built **by calling our own API at build time**, so the API is the single source of truth and the site still loads from a CDN even if the API is asleep.

## B2. Front-end frameworks compared

### What each one is

| Framework | What it is | How it updates the screen | Language |
|---|---|---|---|
| **React** | A UI *library* by Meta: you write components as functions returning JSX | **Virtual DOM**: re-runs components on state change, diffs a virtual tree, patches the real DOM. React 19 adds a compiler that auto-memoises | JS/TS |
| **Next.js** | A *framework* on top of React by Vercel: routing, SSR/SSG/ISR, server components, image optimisation | React's model + **React Server Components** (components that run only on the server/build and ship no JS) | TS |
| **Angular** | A full *platform* by Google: components, routing, forms, HTTP client, DI (dependency injection), testing — all built in, opinionated | Historically zone.js change detection; since v16+ **signals** (fine-grained reactivity) and now zoneless mode | TS (required) |
| **Vue / Nuxt** | Vue is a UI framework (single-file components); Nuxt is its Next.js-equivalent | Virtual DOM + reactive proxies (fine-grained tracking) | JS/TS |
| **Svelte / SvelteKit** | A *compiler*: turns components into small imperative JS at build time; SvelteKit adds routing/SSR/SSG | No virtual DOM; compiled direct DOM updates driven by **runes** (signals) | JS/TS |
| **Astro** | A content-site framework: pages render to HTML at build; interactive parts are islands written in React/Svelte/Vue/etc. | Zero JS by default; each island hydrates independently (`client:visible`, `client:idle`) | TS |

### How they compare (rough, for a small content page)

| | Next.js (React) | Angular | Nuxt (Vue) | SvelteKit | Astro |
|---|---|---|---|---|---|
| Baseline JS for a simple page (gzip, approx.) | ~90–110 KB (React + Next runtime) | ~60–110 KB depending on zoneless/standalone setup | ~50–70 KB | ~15–30 KB | **0 KB** (until an island) |
| Runtime update speed (js-framework-benchmark tier) | Good | Good (signals improved it) | Good | Very good | n/a (uses the island's framework) |
| SSG / prerender | Yes (`output: 'export'`) | Yes (built-in prerendering) | Yes | Yes | Yes (default) |
| Learning curve | Medium; App Router concepts (server vs client components, caching) are the hard part | **Steep**: RxJS, DI, modules/standalone, lots of conventions | Gentle | Gentle | Gentle (if you know any one UI framework) |
| Batteries included | Medium (bring your own forms/state/data libs) | **High** (forms, HTTP, router, i18n, testing) | Medium | Medium | Low–medium (content-focused) |
| Ecosystem size | **Largest** | Large, enterprise-heavy | Large | Medium | Medium, growing |
| Where you'll see it | Startups, product companies, agencies | Banks, insurers, enterprises, government | Asia/Europe product teams, agencies | Smaller product teams, media | Content/marketing sites, docs |
| What it teaches you | React patterns, server components, the most common front-end skills | Enterprise architecture, TypeScript discipline, RxJS | Reactivity, approachable full-stack | Compilers + signals, "less JS" thinking | Rendering strategy, performance-first thinking |

**Important nuance for this project:** on the **map page**, MapLibre (~250 KB gzip) + the outlets data dominate, so React vs Svelte vs Angular differs by maybe 10–30% of that page's JS. On **content pages** (brand, area, compare), the framework's baseline *is* the JS, so Astro/SvelteKit are noticeably lighter than Next/Angular. All of them can reach "good" Core Web Vitals with SSG; the lighter ones get there with less effort.

**Since you already know Next.js:** the learning options are (a) go deeper in Next.js (server components, caching, static export), (b) learn a *different model* — Astro (islands) or SvelteKit (compiler/signals) — or (c) learn Angular (enterprise conventions). (b) teaches the most new ideas per hour; (c) is the biggest investment.

## B2b. Shortlist deep-dive: Next.js vs Astro vs "plain" React

Shortlisted by the user on 2026-12-09 (Angular: learning payoff too small for this project; SvelteKit: rarely seen in job requirements). All three keep **React** as the component skill; they differ in *what surrounds React*.

**What "React without Next" means in 2026** — two different things:
- **R1. Vite + React SPA** (+ React Router in "library mode", TanStack Query for API calls): one `index.html` shell, everything rendered in the browser.
- **R2. React Router framework mode** (the successor of Remix; route modules with `loader` functions). With `ssr: false` + a `prerender` list it outputs static HTML per route, like SSG.

### The same brand page in each

| | Next.js (App Router, static export) | Astro + React islands | R1 Vite SPA | R2 React Router framework mode |
|---|---|---|---|---|
| File | `app/brands/[id]/page.tsx` | `src/pages/brands/[id].astro` | `src/routes/Brand.tsx` (client route) | `app/routes/brands.$id.tsx` |
| List of pages | `generateStaticParams()` calls API | `getStaticPaths()` calls API | none (one shell) | `prerender: async () => ids.map(…)` in `react-router.config.ts` |
| Data for the page | async **Server Component** fetches at build | frontmatter `await fetch()` at build | `useQuery()` in the browser on every visit | `loader()` runs at build for prerendered paths |
| Map | `'use client'` component with `react-map-gl` | `<OutletMap client:only="react" />` island | normal component | normal component (`clientLoader`/lazy for MapLibre) |
| HTML the crawler / WhatsApp preview sees | Full content + meta tags | Full content + meta tags | **Empty shell** (title/OG tags same for every page unless you add a prerender step) | Full content + meta tags |
| JS on a brand page | React + Next runtime (~90–110 KB) + page code | **Only the map island** (React ~45 KB + map) | Whole app bundle | React + router runtime (~70–90 KB) + page code |

### Head-to-head

| Aspect | Next.js | Astro + React | R1 Vite SPA | R2 React Router |
|---|---|---|---|---|
| Fit for "content pages + one map" | Good | **Best** | Poor for SEO pages | Good |
| SEO / social previews (important: links get shared on WhatsApp/Facebook) | ✅ | ✅ | ❌ without extra work | ✅ |
| Shared state across pages (filters map ↔ table) | Normal React state/context in one app | Islands are separate React roots → use URL params or `nanostores` | Easy (one app) | Easy (one app) |
| Feels like an "app" when navigating | Yes (client-side navigation) | Full page loads by default; View Transitions make it smooth | Yes | Yes |
| Talking to our backend API at runtime | `fetch` in client components / TanStack Query | Same, inside islands | TanStack Query | `clientLoader` / TanStack Query |
| Static-export limits | No ISR, middleware, route handlers or default image optimisation in `output: 'export'` | None for static; SSR adapters if needed later | n/a | No actions/headers when `ssr: false` |
| If you later want server rendering | Built in (best on Vercel; self-host with Node or OpenNext) | Adapters: Node, Cloudflare, Vercel, Netlify; "server islands" | Would need a rewrite | Built in (Node, Cloudflare, Vercel) |
| Host fit | Static export: any host. Server features: Vercel easiest | Any host; Cloudflare first-class (Cloudflare acquired the Astro team in Jan 2026; Astro stays MIT open source) | Any static host | Static: any host |
| Concepts to learn | Server vs client components, caching rules, App Router conventions | `.astro` syntax, islands & `client:*` directives, content collections | Routing, data fetching, state — all yourself | Loaders, route modules, nested routes |
| Hard part | Mental model of what runs where; frequent API changes between major versions | Sharing state between islands; map + table on one page = put both in **one** island | SEO and first-load speed | Smaller ecosystem/docs than Next; version churn (Remix → RR7 → RR8) |
| Job-market visibility (React is the skill in every case) | **High** (most-listed React framework) | Low–medium | High (“React” + Vite is very common in SPAs/dashboards) | Medium |
| What it teaches that you don't already have | Deeper Next (you know the basics) | A new rendering philosophy + performance thinking | Fundamentals without framework magic | Web-standards data loading (Request/Response, forms) |

### Typical shape per choice (for this project)

- **Next.js:** one app; `app/page.tsx` (map, client), `app/brands/[id]`, `app/areas/[state]/[district]`, `app/compare` (client table). Static export → any static host; switch to Vercel later if you want ISR.
- **Astro:** `.astro` pages for brand/area/about (zero JS); `MapExplorer.tsx` as one React island containing map **and** filters; `CompareTable.tsx` island (TanStack Table). Pagefind for search.
- **R1 SPA:** fine for an *internal dashboard*, but for this public, shareable site it needs a prerender plugin to fix SEO — at which point R2 or Next is simpler. **Not recommended as the main choice.**
- **R2 React Router:** one app like Next, but with explicit loaders and plain web APIs; prerender brand/area routes, SPA fallback for the rest.

---

## B3. Back-end frameworks compared

### What each one is and how it runs

| Framework | Language / runtime | How it executes | Concurrency model |
|---|---|---|---|
| **FastAPI** | Python, CPython interpreter, served by **Uvicorn** (ASGI server) | Interpreted bytecode (CPython 3.13+ has an experimental JIT) | **async/await** event loop; one process uses one CPU core (the GIL), so you run several worker processes |
| **Django** (+ Django REST Framework / Django Ninja) | Python | Same as above | Mostly sync (async views exist); batteries included: ORM, admin panel, auth, migrations. **GeoDjango** has first-class PostGIS support |
| **Spring Boot** | Java/Kotlin on the **JVM** | Bytecode, **JIT-compiled** to machine code while running (gets faster after warm-up) | Thread per request; Java 21 **virtual threads** make that cheap; or reactive WebFlux |
| **ASP.NET Core** | C# on the **.NET CLR** | JIT-compiled; optional **Native AOT** (compiled ahead of time → fast start, small memory) | async/await on a thread pool |
| **Node.js** (Express, Fastify, NestJS) | JavaScript/TypeScript on **V8** | JIT-compiled | Single-threaded event loop + async I/O; NestJS adds Angular-style structure |
| **Go** (net/http, Gin, Echo) | Go | **Compiled** to a single native binary | Goroutines (very cheap lightweight threads) |

### Performance, honestly

| | Raw throughput on simple JSON endpoints (TechEmpower-style benchmarks) | Start-up time | Idle memory (small API) | Cold start on scale-to-zero hosts |
|---|---|---|---|---|
| Go | Very high | ~instant | ~10–30 MB | Excellent |
| ASP.NET Core | **Very high** (often near the top of benchmarks) | ~0.5–1 s (AOT: ~0.1 s) | ~50–100 MB (AOT: ~20–40 MB) | Good (excellent with AOT) |
| Spring Boot | High (after JIT warm-up) | **~2–10 s** (GraalVM native image: ~0.1 s) | **~200–500 MB** | **Poor** unless native image or CRaC |
| Node (Fastify) | High | ~0.3 s | ~50–80 MB | Good |
| FastAPI | Medium (several times below Go/.NET in raw benchmarks) | ~0.5–1 s | ~50–100 MB | Good |
| Django | Lower–medium | ~1–2 s | ~80–150 MB | OK |

Figures are rough orders of magnitude to show the *shape* of the differences; they vary with versions and code.

**Why raw throughput barely matters here:** a typical request ("outlets within 2 km", "stats for Petaling district") is ~1–20 ms of PostGIS work with a spatial index, plus network. Even FastAPI on one small instance handles hundreds of such requests per second; this site will see a few per minute. **What does matter on free hosting:** memory limits (free containers are often 256–512 MB → the JVM is tight) and **cold starts** (free tiers scale to zero; Spring Boot's multi-second JVM start makes the first visitor wait unless you use GraalVM native image).

### Fit for this project

| | FastAPI | Django + GeoDjango | Spring Boot | ASP.NET Core | NestJS | Go |
|---|---|---|---|---|---|---|
| Shares code/models with the Python pipeline | **Yes (pydantic)** | Partly (Django models) | No | No | No | No |
| Geo support | GeoAlchemy2 / raw SQL + shapely | **Best built-in** (GeoDjango) | Hibernate Spatial / jOOQ | NetTopologySuite + EF Core / Npgsql | TypeORM/Prisma + raw SQL | pgx + raw SQL / orb |
| Auto API docs (OpenAPI) | **Built-in** | Via DRF/Ninja | springdoc | Built-in (Swashbuckle / .NET 9 OpenAPI) | Built-in | Libraries |
| Free-tier friendliness | Good | Good | Poor (memory/cold start) unless native image | Good | Good | **Best** |
| You already know it | Python yes | Python yes | **Yes** | No | Partly (TS) | No |
| New things it would teach you | async Python, typed APIs | ORM, admin, migrations, a "batteries" framework | Deeper Spring (Data JPA + spatial, native images) | C#/.NET ecosystem | Structured Node backends | A compiled language, simplicity |

**Learning-purpose framing:** FastAPI = least friction (one language with the pipeline). Django/GeoDjango = best geo tooling + free admin panel to edit brands/costs by hand. Spring Boot = deepen what you know, and fight its free-tier weaknesses (a real lesson in itself: GraalVM native images). ASP.NET Core or Go = learn something completely new.

## B3b. Back-end deep-dive: all five candidates

Compared on 2026-12-09 at the user's request: **FastAPI, Django (+GeoDjango), Spring Boot, NestJS, ASP.NET Core**.

### Architecture that holds for any choice

```
Python pipeline ──upsert──▶ Postgres + PostGIS ◀──read── API (chosen framework) ◀── Next.js (build time + browser)
```
- **The database is the contract** between the pipeline (always Python) and the API. Non-Python APIs are fine; they just don't share model code with the pipeline.
- **One owner for the schema/migrations.** Either the API's migration tool owns it (Alembic / Django migrations / Flyway / Drizzle-TypeORM migrations / EF Core migrations) and the pipeline only upserts, or plain SQL migration files are shared. Decide this once.
- **Types to the frontend:** every option can publish an **OpenAPI** spec; `openapi-typescript` turns it into TypeScript types for Next.js. NestJS can also share types directly in a monorepo.

### The same endpoint in each: `GET /outlets/near?lat=3.07&lng=101.6&radius_km=2`

Shared SQL (used by the "raw SQL" variants):
```sql
SELECT id, brand_id, name,
       ST_Y(geom::geometry) AS lat, ST_X(geom::geometry) AS lng,
       ST_Distance(geom, ST_MakePoint(:lng, :lat)::geography) AS dist_m
FROM outlets
WHERE ST_DWithin(geom, ST_MakePoint(:lng, :lat)::geography, :radius_m)   -- uses the GiST index
ORDER BY dist_m
LIMIT 200;
```

**FastAPI** (asyncpg, raw SQL; pydantic validates input and output)
```python
@app.get("/outlets/near", response_model=list[OutletNear])
async def near(lat: float = Query(ge=0.8, le=7.5), lng: float = Query(ge=99.5, le=119.5),
               radius_km: float = Query(2, gt=0, le=20), db = Depends(get_db)):
    rows = await db.fetch(NEAR_SQL, lng, lat, radius_km * 1000)
    return rows
```

**Django + GeoDjango** (ORM, no SQL; Django Ninja for the API layer)
```python
@api.get("/outlets/near", response=list[OutletNearOut])
def near(request, lat: float, lng: float, radius_km: float = 2):
    p = Point(lng, lat, srid=4326)
    return (Outlet.objects.filter(location__dwithin=(p, D(km=radius_km)))
            .annotate(dist=Distance("location", p)).order_by("dist")[:200])
```

**Spring Boot** (JdbcClient + Java record; Bean Validation for input)
```java
@GetMapping("/outlets/near")
List<OutletNear> near(@RequestParam @DecimalMin("0.8") @DecimalMax("7.5") double lat,
                      @RequestParam double lng, @RequestParam(defaultValue = "2") double radiusKm) {
  return jdbc.sql(NEAR_SQL).param("lat", lat).param("lng", lng).param("radius_m", radiusKm * 1000)
             .query(OutletNear.class).list();
}
record OutletNear(String id, String brandId, String name, double lat, double lng, double distM) {}
```

**NestJS** (controller + DTO validated by class-validator; raw SQL via `pg` or Drizzle)
```ts
@Controller('outlets')
export class OutletsController {
  constructor(private readonly db: DbService) {}
  @Get('near')
  near(@Query() q: NearQueryDto): Promise<OutletNear[]> {
    return this.db.query(NEAR_SQL, [q.lng, q.lat, q.radiusKm * 1000]);
  }
}
```

**ASP.NET Core** (minimal API + EF Core + NetTopologySuite → translated to `ST_DWithin`)
```csharp
app.MapGet("/outlets/near", async (double lat, double lng, double radiusKm, AppDb db) => {
    var p = new Point(lng, lat) { SRID = 4326 };
    return await db.Outlets.Where(o => o.Location.IsWithinDistance(p, radiusKm * 1000))
        .OrderBy(o => o.Location.Distance(p)).Take(200)
        .Select(o => new OutletNear(o.Id, o.BrandId, o.Name, o.Location.Y, o.Location.X, o.Location.Distance(p)))
        .ToListAsync();
});
```

### Comparison for this project

| Aspect | FastAPI | Django + GeoDjango | Spring Boot | NestJS | ASP.NET Core |
|---|---|---|---|---|---|
| Language / you know it | Python ✅ | Python ✅ | Java ✅ (you know Spring) | TypeScript ✅ (same as Next.js) | C# ❌ new |
| Style | Minimal, functions + type hints; you assemble the pieces | "Batteries included": ORM, admin, auth, migrations | Convention + annotations, DI container, huge ecosystem | Spring/Angular-like: modules, DI, decorators, on Node | Minimal APIs or controllers, DI built in, very cohesive tooling |
| DB access + migrations | SQLAlchemy 2 (or SQLModel / raw asyncpg) + **Alembic** | Django ORM + **built-in migrations** | Spring Data JPA / JdbcClient + **Flyway**/Liquibase | **Drizzle** (has PostGIS column types) or TypeORM; Prisma only via raw SQL for geo | **EF Core migrations** |
| PostGIS support | GeoAlchemy2 or raw SQL; shapely in Python | **Best**: spatial lookups (`dwithin`, `contains`), GIS admin map widget | Hibernate Spatial (JTS) or raw SQL | Raw SQL mostly; Drizzle/TypeORM geometry types | **Very good**: NetTopologySuite, LINQ → PostGIS functions |
| Input validation | pydantic (built in) | Ninja (pydantic) / DRF serializers | Bean Validation (`@Valid`) | class-validator or zod | DataAnnotations / FluentValidation |
| OpenAPI docs | **Automatic** (`/docs`) | Automatic with Ninja | springdoc-openapi | @nestjs/swagger | Built-in OpenAPI |
| Admin UI to edit brands & costs | No (use YAML in git or DB tool) | **Yes, free** (Django admin) | No | No | No |
| Shares code with the Python pipeline | **Yes** (pydantic models, one repo language) | Partly | No | No | No |
| Shares types with Next.js | Via OpenAPI → TS | Via OpenAPI → TS | Via OpenAPI → TS | **Directly** (monorepo) or OpenAPI | Via OpenAPI → TS |
| Testing | pytest + httpx | pytest-django | JUnit 5 + MockMvc + **Testcontainers** | Jest/Vitest + supertest | xUnit + WebApplicationFactory + Testcontainers |
| Idle memory (small API) | ~50–100 MB | ~80–150 MB | ~200–500 MB (native image ~50–100 MB) | ~50–100 MB | ~50–100 MB (AOT ~20–40 MB) |
| Start-up / cold start | ~1 s | ~1–2 s | **2–10 s** (native image ~0.1 s, but long builds and reflection config) | ~0.5 s | ~0.5–1 s (AOT ~0.1 s; EF Core has AOT limits) |
| Docker image (approx.) | ~150 MB (slim) | ~200 MB | ~200–300 MB (JRE); ~80–120 MB native | ~150–200 MB | ~100–200 MB; ~30–60 MB AOT |
| Raw throughput (TechEmpower tier) | Medium | Lower–medium | High | Medium–high | **Very high** |
| Free-tier fit (512 MB, scale to zero) | Good | Good | **Weak** unless native image | Good | Good |
| Malaysian job visibility | Growing (data/AI teams) | Medium | **High** (banks, telcos, enterprise) | Medium (product cos) | **High** (enterprise, banks, gov) |
| New things it teaches you | async Python, typed APIs, assembling your own stack | A full "batteries" framework + GIS ORM | Deeper Spring: Data JPA + spatial, Testcontainers, GraalVM native | Node backends with enterprise structure; one language front-to-back | A whole new ecosystem (C#, LINQ, EF Core) |
| Main risk here | Few: you make more choices yourself | Heavier than needed for a read-only API | Fighting free-tier limits | Node ecosystem churn; geo support is thinner | Biggest learning load (new language) |

**Why throughput doesn't decide it:** each query is a few ms of PostGIS work and traffic is tiny (see B3). The real differentiators for *this* project are: **learning goal**, **geo tooling**, **free-tier fit**, and **how much code you share** with the pipeline or the frontend.

## B3c. Final three in depth: FastAPI vs Django + GeoDjango vs ASP.NET Core

Shortlisted 2026-12-09 (Spring Boot and NestJS dropped by the user).

### The API this project needs (same for all three)

| Endpoint | Purpose | Used by |
|---|---|---|
| `GET /brands`, `GET /brands/{id}` | Brand list with costs and counts; one brand | Next.js build (brand pages, compare table) |
| `GET /outlets?brand=&state=&bbox=` | Outlets as GeoJSON, filterable | Map page |
| `GET /outlets/near?lat&lng&radius_km` | "What's near this spot" | Map page (live) |
| `GET /areas/{state}[/{district}]` | Counts, per-100k, missing brands | Next.js build (area pages) |
| `GET /meta` | Last refresh, sources | All pages |

Read-only, public, cacheable (`Cache-Control` + ETag; a CDN in front absorbs traffic). CORS allowing the site's domain. No auth in the MVP.

### Project layout

```
FastAPI                      Django + GeoDjango                ASP.NET Core
api/                         api/                              api/
  app/main.py                  config/settings.py, urls.py       Franchise.Api/Program.cs
  app/routers/brands.py        catalog/models.py  (Brand,…)      Franchise.Api/Endpoints/*.cs
  app/models.py  (SQLAlchemy)  catalog/admin.py   (free admin)   Franchise.Api/Data/AppDb.cs (EF Core)
  app/schemas.py (pydantic)    catalog/api.py     (Ninja)        Franchise.Api/Data/Migrations/
  alembic/versions/            catalog/migrations/               Franchise.Tests/ (xUnit)
  tests/                       catalog/management/commands/      Franchise.sln
pipeline/ (shares app/models)    refresh_outlets.py (pipeline can live here)
```

### A day-to-day change: "add `halal_certified` to outlets"

| Step | FastAPI | Django | ASP.NET Core |
|---|---|---|---|
| 1. Model | Add column to SQLAlchemy model **and** field to pydantic schema (or one class with SQLModel) | Add field to model | Add property to entity class |
| 2. Migration | `alembic revision --autogenerate -m "halal"` → review → `alembic upgrade head` | `makemigrations` → `migrate` | `dotnet ef migrations add Halal` → `dotnet ef database update` |
| 3. API output | Add to response schema | `ModelSchema` picks it up (or add to schema) | Add to DTO `record` |
| 4. Admin/editing | — | **Shows in admin automatically** (checkbox, filter) | — |
| 5. Test | pytest + httpx `TestClient` | pytest-django `client` | xUnit + `WebApplicationFactory` |

### The differences that matter most here

**1. Geo libraries and Windows (you develop on Windows).**
- **GeoDjango needs the native GDAL, GEOS and PROJ libraries.** On Windows these are the most common source of setup pain (OSGeo4W/conda installs, DLL path errors). Practical answer: develop inside **Docker or WSL2**, and the Docker image needs `gdal-bin`/`libgdal` (bigger image, slower builds). It also rules out most serverless hosts.
- **FastAPI** with raw SQL / GeoAlchemy2 + `shapely` needs **no system libraries** (shapely wheels are self-contained). Works natively on Windows.
- **ASP.NET Core**'s NetTopologySuite is **pure .NET**: no native libraries. Works natively on Windows (VS Code + C# Dev Kit, Visual Studio Community, or Rider free for non-commercial use).

**2. Where the pipeline lives.**
- **FastAPI:** pipeline and API are two Python packages in one repo sharing `models.py`/schemas. Clean separation, shared code.
- **Django:** the pipeline can become **management commands** (`python manage.py refresh_outlets`) using the ORM (`bulk_create(update_conflicts=True)` for upserts). One codebase, one model definition, but the pipeline is now tied to Django.
- **ASP.NET Core:** fully separate; the pipeline writes SQL directly; the API's EF Core migrations own the schema.

**3. Editing curated data (brands, costs, sources).**
- The MVP plan keeps curation in `brands.yaml` in git (reviewable history, no UI to build). With that, an admin UI is nice-to-have, not needed.
- **Django** gives a full admin (login, list filters, a map widget for fixing outlet positions) for free; then the DB becomes the source of truth for brands, and git history of edits is lost unless you export.
- FastAPI / .NET: keep YAML in git, or add a third-party admin (SQLAdmin for FastAPI) later.

**4. Async and concurrency.**
- FastAPI: async-first (asyncpg). .NET: async throughout, very efficient thread pool. Django: sync by default (async views and ORM methods exist, partly thread-backed). **At this traffic level none of this is noticeable**; it's a learning topic, not a performance decision.

**5. How much you assemble yourself.**
- FastAPI: you choose ORM, migrations, settings, project layout. More decisions, more understanding of each piece. Official template: `full-stack-fastapi-template`.
- Django: decided for you (ORM, migrations, settings, admin, test client). Less to decide, more "the Django way".
- ASP.NET Core: decided for you but lighter than Django (DI, config, logging, OpenAPI, EF Core all first-party). Very cohesive tooling (`dotnet` CLI).

**6. Hosting the API.**

| | FastAPI | Django + GeoDjango | ASP.NET Core |
|---|---|---|---|
| Container hosts (Cloud Run, Render, Koyeb) | ✅ small image | ✅ larger image (GDAL) | ✅ small image (AOT optional) |
| Vercel Python functions (same platform as Next.js) | ✅ FastAPI supported | ⚠️ GDAL makes it impractical | ❌ no .NET runtime |
| Azure App Service free F1 | ✅ (Linux Python) | ⚠️ GDAL setup | ✅ **native home** |
| AWS Lambda | ✅ (Mangum / Lambda Web Adapter) | ⚠️ needs GDAL layer | ✅ |

**7. Learning path and resources.**
- FastAPI: official tutorial (one of the best docs anywhere), SQLAlchemy 2.0 tutorial, Alembic docs. ~1–2 weekends to be productive (you know Python).
- Django: official "polls" tutorial + GeoDjango tutorial (it uses world borders — close to our area pages). ~2–3 weekends.
- ASP.NET Core: Microsoft Learn paths (free, structured), "minimal APIs" + EF Core tutorials. C# feels close to Java, so your Spring background transfers (DI, annotations ≈ attributes, records). ~3–4 weekends.

### Summary

| | FastAPI | Django + GeoDjango | ASP.NET Core |
|---|---|---|---|
| Best reason to pick | One language with the pipeline; simplest path to a working API | Best geo ORM + free admin; pipeline can live inside it | New language and ecosystem; enterprise-relevant; very fast; pure-.NET geo |
| Biggest cost | You assemble pieces yourself | GDAL on Windows / heavier deploys | New language; separate from the Python pipeline |
| Fit for a read-only geo API | Very good | Very good (a bit heavy) | Very good |
| Learning novelty for you | Low–medium | Medium | **High** (but Java/Spring experience transfers) |
| Job visibility in Malaysia | Growing | Medium | High |

---

## B3d. Back-end re-evaluated on "best fit", not "what I want to learn" (2026-12-10)

The user reopened the backend decision: choose what suits the project best. Judged on the project's real needs (weekly data, ~15k points, read-only, SEO pages, solo, RM0), the question is first **what shape** of backend, then which framework.

| | **A. No runtime backend** | **B. Next.js is the backend** | **C. Separate FastAPI API** | **D. Separate ASP.NET Core API** |
|---|---|---|---|---|
| How it works | Pipeline writes static JSON/GeoJSON (§5 of requirements); Next.js static export reads it at build; "near me" computed in the browser over 15k points (instant with turf.js / simple maths) | Pipeline writes to Neon; Next.js **Server Components and Route Handlers query Neon directly** (Drizzle or `postgres` + raw PostGIS SQL); ISR/revalidate after each run | Pipeline writes to Neon; FastAPI serves JSON; Next.js static (or ISR) calls it | Same as C with ASP.NET Core |
| Languages in project | Python + TS | Python + TS | Python + TS | **Python + TS + C#** |
| Things to deploy and keep alive | 1 (static site) | 1 (Next.js app) + DB | 2 (site + API) + DB | 2 (site + API) + DB |
| Code shared | Pipeline ↔ data files | Frontend ↔ API (same app, same types) | **Pipeline ↔ API (pydantic models)**; OpenAPI → TS | OpenAPI → TS only |
| Live spatial queries in SQL | No (precomputed + browser) | Yes | Yes | Yes |
| Public API for others | Static JSON files are a (read-only) API | Route Handlers | Yes, with auto docs | Yes, with auto docs |
| Card needed / sleep risk | No / none | Depends on host (Vercel Hobby: no card) / Neon wakes in <1 s | API host usually needs card, or Render sleeps 30–60 s | Same as C |
| Failure modes | Almost none | DB or functions down → server-rendered pages fail (ISR cache softens it) | API down → live features fail; static pages OK | Same as C |
| Ready for future features (accounts, submissions) | Needs a backend later | **Good** (add auth + tables) | Good | Good |
| Effort to MVP | **Lowest** | Low–medium | Medium | Highest |

**Honest assessment:**
- **Best fit for the MVP as specified is A.** Nothing in the MVP needs a server (see §7); every extra moving part is cost without user benefit.
- **If a live database is wanted from day one, B is the best fit:** one deployable, one language on the web side, Neon's serverless driver is designed for exactly this, and it uses the Next.js knowledge already chosen.
- **C is the best fit if a separate, documented public API is a goal** (e.g. other developers use the data): Python everywhere data is touched, pydantic shared with the pipeline.
- **D fits only if learning C#/.NET is itself a goal**; for this project it adds a third language with no product benefit.

## B3e. Re-evaluation with a Java/SQL learning goal (2026-12-10)

New goal from the user: build more hands-on **Java and SQL** experience. The question is now "most fitted stack given *project fit* **and** this skills goal".

**Product fit alone** still favours FastAPI (one language with the pipeline). **With the Java goal weighted in, Spring Boot is justified**: the skills benefit is concrete, and its weaknesses here (memory, cold start on free hosts) have known fixes. Neon stays: PostgreSQL is standard SQL, and PostGIS gives plenty of serious SQL to show.

### Two Java shapes

| | **J1. Spring Boot API + Python pipeline** | **J2. All-Java backend: Spring Boot API + Java pipeline (Spring Batch or scheduled jobs)** |
|---|---|---|
| Languages | Java + Python + TypeScript | **Java + TypeScript** |
| Java skills shown | REST API, Spring Data JPA, Flyway, Testcontainers | All of J1 **plus ETL in Java**: HTTP clients, JSON parsing (Jackson), batch upserts, scheduling, retries |
| SQL skills shown | API queries, migrations | API queries, migrations **plus transform steps written in SQL**: spatial joins (`ST_Contains` for state/district), dedupe (`ST_DWithin` + window functions), diffs (`first_seen`/`last_seen` via `INSERT … ON CONFLICT`), area statistics with CTEs |
| Scraping / data sources | Python's ecosystem (httpx, Scrapy, All the Places tooling) | Java `HttpClient` + Jackson (store locators are mostly JSON APIs), Jsoup for HTML; ATP data is just GeoJSON to download |
| Geo processing | shapely / geopandas | **In PostGIS SQL** (or JTS in Java) |
| Code shared | None between API and pipeline | One codebase, one set of entities |
| Cost to change | Keeps the decided Python pipeline | Reverses the "Python pipeline" decision |

### What makes the Java version strong for a Java/SQL role

- Spring Boot 3.x/4.x on **Java 21/25 (LTS)**, records, virtual threads.
- **Flyway** migrations as plain SQL files (schema, GiST indexes, constraints) — shows SQL directly.
- **Spring Data JPA + Hibernate Spatial** for simple reads; **native PostGIS queries** / `JdbcClient` for spatial ones; `EXPLAIN ANALYZE` notes in the README.
- **Testcontainers** (real PostGIS in tests), JUnit 5, MockMvc.
- **springdoc-openapi** → TypeScript types for Next.js.
- Docker, GitHub Actions CI.

### Fixing Spring Boot's free-hosting weaknesses

| Problem | Fix |
|---|---|
| Memory (~200–500 MB) vs 512 MB free instances | Tune the JVM (`-Xmx256m`, `-XX:+UseSerialGC`, `-XX:MaxRAMPercentage`), avoid heavy starters; or GraalVM native image (~50–100 MB) |
| Cold start 2–10 s | **Render free + a pinger** (UptimeRobot / cron-job.org every 5–10 min) keeps one service awake within the 750 free hours, so cold start rarely happens; or on scale-to-zero hosts use GraalVM native image / Spring AOT + CDS / Java AOT cache to cut start-up |

---

## B4. Databases and spatial data

**Spatial basics:** a point is `(longitude, latitude)` in **SRID 4326** (WGS 84, what GPS uses). A **spatial index** (PostGIS uses **GiST**, an R-tree-like structure) lets "points inside this polygon / within 2 km" skip almost all rows. **geometry** type = flat maths (fast, degrees); **geography** type = earth-curved maths (accurate metres, slower). Typical pattern: store `geography(Point, 4326)` for distances, or `geometry` + transform.

| Option | What it is | Spatial power | Free hosting | Fit |
|---|---|---|---|---|
| **PostgreSQL + PostGIS** | The standard open-source relational DB + the most complete spatial extension anywhere | **Best**: thousands of spatial functions, GiST indexes, `ST_DWithin`, `ST_Contains`, clustering (`ST_ClusterDBSCAN`), vector tiles (`ST_AsMVT`) | **Neon** (serverless Postgres, ~0.5 GB free, scales to zero, PostGIS available), **Supabase** (~500 MB, pauses after ~1 week idle, adds auth/storage), Aiven free tier | **Best fit** |
| MySQL 8 spatial | Spatial types + R-tree indexes | Decent but far fewer functions | Some free tiers (Aiven, TiDB Serverless) | Weaker for geo |
| MongoDB (Atlas) | Document DB with `2dsphere` geo indexes | Good for "near me" queries, weak for polygon analytics/joins | Atlas M0 free (512 MB) | Possible, but the data here is relational (brands ↔ outlets ↔ areas) |
| SQLite + SpatiaLite | A database in one file + spatial extension | Good | Ships with the app (e.g. read-only DB inside the API container) | Great for read-only/small; no concurrent writers |
| DuckDB + spatial | In-process analytical DB | Good for analysis | n/a (embedded) | Best inside the **pipeline**, not as the API's DB |

**Data size check:** 15k outlets × ~0.5 KB ≈ 7.5 MB, plus weekly history and district polygons → well under 100 MB. Any free tier fits.

## B5. Hosting, explained

### Terms

| Term | Meaning |
|---|---|
| **Static hosting** | The host stores files (HTML/CSS/JS/JSON) and returns them as-is. No code runs per request. Cheapest, fastest, can't break at runtime. |
| **CDN** (content delivery network) | Copies of your files on servers around the world. A visitor in KL gets them from a nearby **PoP** (point of presence) instead of the US → lower latency. |
| **Edge** | Code or caches running at the CDN PoPs (e.g. Cloudflare Workers, Vercel Edge Functions). |
| **Serverless functions** | Your code runs only when a request arrives; billed per request; **scale to zero** when idle. (AWS Lambda, Vercel/Netlify Functions, Cloudflare Workers.) |
| **Container PaaS** | You give a Docker image; the platform runs it (Google Cloud Run, Render, Koyeb, Fly.io, Azure Container Apps, AWS App Runner). Some scale to zero, some keep it running. |
| **VM / IaaS** | A virtual machine you manage yourself (OS updates, Nginx, Docker, firewall). Most control, most maintenance. (Oracle Cloud Always Free, AWS EC2, DigitalOcean.) |
| **Cold start** | Delay when a scaled-to-zero service receives its first request and must boot (ms for Workers; ~1 s for Python; several seconds for a JVM). Free-tier "sleep" (e.g. Render after 15 min idle) causes 30–60 s waits. |
| **Egress / bandwidth** | Data sent out to visitors; the main thing free tiers cap. |
| **IaC** (infrastructure as code) | Describing cloud resources in files (Terraform, Pulumi, AWS CDK, Bicep) so they are versioned and reproducible instead of click-made. |
| **OIDC deploys** | GitHub Actions proves its identity to AWS/Azure/GCP with a short-lived token → no long-lived secret keys stored in GitHub. |
| **Preview deploys** | Each pull request gets its own temporary URL. |

### Where each part of *our* system can live (backend from day one)

| Part | Kind of hosting needed | Free candidates |
|---|---|---|
| Website (SSG output) | Static + CDN | Cloudflare, Vercel, Netlify, GitHub Pages, S3 + CloudFront, Azure Static Web Apps (compared in §6b) |
| API | Container PaaS / serverless / VM | **Google Cloud Run** (generous always-free requests and CPU-seconds, scales to zero; billing account needed), **Render** free (512 MB, sleeps after 15 min), **Koyeb** (small free instance), **AWS Lambda** (1M requests/month always free; API via a Lambda adapter), **Azure App Service F1** (60 CPU-minutes/day), **Oracle Cloud Always Free** (ARM VM, lots of RAM; you manage the server), Fly.io (pay-as-you-go now, small bills) |
| Database | Managed Postgres | **Neon**, **Supabase**, Aiven (see B4) |
| Pipeline | Scheduled job runner | GitHub Actions cron (see §5) |

**Design rule that keeps it free and robust:** the public pages are static and built from the API at build time; only "live" features (search near an address, custom filters, the data API for others) call the API directly. If the free API is asleep, the site still loads instantly.

## B5b. Hosting for the chosen stack (Next.js + FastAPI + Neon)

> Written when ASP.NET Core was chosen; with **FastAPI** the container options below apply unchanged (Python image instead of .NET; cold start ~1 s), and one more option opens: **Vercel Python Functions** run FastAPI with zero config, so site and API can live on one platform with no card (Hobby: non-commercial).

Two hosting decisions remain: **where the Next.js site runs** (and in which mode) and **where the ASP.NET Core API container runs**. Neon (database) is already decided; pick its **AWS Singapore** region and keep the API near it.

### Decision 1: Next.js mode

| Mode | What happens | Data freshness | Hosts | Learning |
|---|---|---|---|---|
| **Static export** (`output: 'export'`) | `next build` calls the API, writes HTML for every brand/area page | Rebuilt after each weekly pipeline run (pipeline triggers a deploy) | **Any** static host | Simplest; site works even if API is down |
| **Server mode with ISR / on-demand revalidation** | Pages rendered on the server and cached; pipeline calls a revalidate endpoint after each run | Updated without a full rebuild | Vercel (native); Cloudflare via the OpenNext adapter; Netlify (adapter); a Node container anywhere | Teaches Next's caching model, server components at request time; ties the site to a host that runs Node/edge code |

### Decision 2: API host (Docker container with ASP.NET Core)

| Host | Free allowance (verify at signup) | Card needed | Idle behaviour / cold start | Region near MY | Notes |
|---|---|---|---|---|---|
| **Azure Container Apps** (Consumption) | 180,000 vCPU-s, 360,000 GiB-s, 2M requests / month per subscription | Yes (Azure account) | Scales to zero; cold start a few seconds for .NET (less with Native AOT) | Southeast Asia (Singapore), Malaysia West | .NET's "home" cloud; pull the image from GitHub Container Registry (free) rather than Azure Container Registry (paid) |
| **Google Cloud Run** | ~240,000 vCPU-s, 450,000 GiB-s, 2M requests / month per billing account (us-central1 pricing basis; older pages say 180k/360k) | Yes (billing account) | Scales to zero; similar cold start | asia-southeast1 (Singapore) — confirm free-tier coverage there | Simplest container PaaS; very good docs |
| **AWS Lambda** (.NET runtime) | 1M requests + 400,000 GB-s / month always free | Yes | Per-request cold start (~0.5–1 s, less with AOT/SnapStart) | ap-southeast-1 (Singapore), ap-southeast-5 (Malaysia) | Function model, not a long-running container; API via Function URL |
| **Azure App Service F1** | 60 CPU-minutes/day, 1 GB RAM | Yes (Azure account) | Unloads when idle | Southeast Asia | **No custom domain**, "not for production" — fine for learning only |
| **Render** (free web service) | 750 instance-hours / month | **No** | **Sleeps after ~15 min idle; first request waits ~30–60 s** | Singapore region available on paid plans (check free) | Easiest, no card, but the wake-up delay is visible to users |

*Budget check:* a container at 0.25 vCPU / 0.5 GiB uses 180,000 vCPU-s in ~200 active hours. With scale-to-zero it only runs while handling requests (plus a short cool-down), so a low-traffic API stays well inside the grant.

### Pairings to choose from

| | **P1. "Microsoft stack"** | **P2. "Cloudflare + Google"** | **P3. "No card at all"** | **P4. "Vercel + container"** |
|---|---|---|---|---|
| Site | **Azure Static Web Apps** (Free) — static export | **Cloudflare** (Workers static assets) — static export (or OpenNext later) | Cloudflare or GitHub Pages — static export | **Vercel** — server mode/ISR possible |
| API | **Azure Container Apps** | **Google Cloud Run** | **Render** free | Cloud Run or Azure Container Apps |
| What you learn | Azure portal, resource groups, Container Apps, managed identity, IaC (Bicep or Terraform) — the cloud most .NET employers use | Two widely used platforms; edge CDN + serverless containers | Least setup | Next.js server features (you know Vercel already) |
| Cost risk | Low (card on file; set a budget alert) | Low (card on file; budget alert) | None | Low |
| Main drawback | Azure portal complexity; SWA free bandwidth 100 GB/mo | Two vendors' dashboards | 30–60 s API wake-ups | Nothing new on the site side; Hobby plan non-commercial |

### Keeping a free API awake (researched 2026-12-10)

- **Render free:** spins down after **15 min with no inbound traffic**; spin-up takes **up to ~1 min**. Each workspace gets **750 free instance hours/month**; spun-down time doesn't count. Keeping **one** service awake 24/7 uses 720–744 h, so it fits. **Two** always-awake services exceed it, and when the hours run out **all** free services in the workspace are suspended until next month. (Render docs: render.com/docs/free.)
- **Pinging to stay awake:** any pinger every ≤14 min works. **UptimeRobot** free: 50 monitors, 5-min interval; reports conflict on whether its free plan allows commercial use (a May 2026 terms update reportedly allows it) — irrelevant for a personal project. Alternatives: **cron-job.org** (free, intervals down to 1 min); GitHub Actions cron is unsuitable (runs can be delayed by many minutes). Render's docs don't describe pinging as forbidden, but it is a workaround, not a feature.
- **Truly always-on for RM0** barely exists any more: paid "no sleep" tiers start around US$7/month; Railway/Koyeb no longer offer a sleep-free free tier. The remaining route is an **Oracle Cloud Always Free VM** (always on, card for verification, you run the server yourself; Oracle reclaims *idle* Always Free instances and reportedly cut the Arm allowance in 2026).
- **Reframe:** the goal is "the first visitor doesn't wait", not "always on". Scale-to-zero hosts with **~1–3 s** FastAPI cold starts (Google Cloud Run, Azure Container Apps, Vercel Python Functions) meet that for free, and the site's pages are static anyway, so only live map queries ever wait.

**User's constraint (2026-12-11):** another project already runs on the same Render account, kept awake with UptimeRobot. Two always-awake free services need ~1,440–1,488 h/month against the 750 h workspace allowance → hours run out around day 15, and **both** projects' free services are suspended until the 1st. UptimeRobot itself is not the bottleneck (50 monitors on free). Ways out: ping each service only part of the day via a scheduled pinger (e.g. cron-job.org; two services × 12 h/day ≈ 744 h fits, tight), don't ping this API and accept ~1 min JVM wake-ups, use a separate Render workspace (check Render's terms first), or host this API elsewhere (Cloud Run / Azure Container Apps with a card, Oracle Always Free VM).

## B6. Maps, explained

| Term | Meaning |
|---|---|
| **Raster tiles** | The world cut into 256×256 PNG images per zoom level. Simple; blurry when rotated/zoomed between levels; style fixed by the provider. (Leaflet's default.) |
| **Vector tiles** | The same tiling but containing geometry data; the browser draws them with **WebGL** → sharp at any zoom, restyle-able, rotate/tilt. (MapLibre's default.) |
| **Style** | JSON describing colours, fonts, which layers to draw. OpenFreeMap offers ready styles. |
| **Clustering** | Grouping nearby points into "42" bubbles at low zoom so 10k markers stay readable and fast. MapLibre does it on the GPU-friendly source; Leaflet uses a plugin. |
| **GeoJSON** | The standard JSON format for geographic features. Our outlets file. |
| **PMTiles** | A whole tileset in one file, read with HTTP range requests → no tile server. |
| **Attribution** | OSM data licence (ODbL) requires "© OpenStreetMap contributors" visible on the map. |

## B7. Data pipeline, explained

| Term | Meaning |
|---|---|
| **ETL** | Extract (fetch locators/ATP/OSM) → Transform (clean, geocode, assign district, dedupe) → Load (write to Postgres). |
| **Idempotent** | Running the pipeline twice gives the same result — essential for retries. Achieved with upserts keyed on `outlet id`. |
| **Orchestrator** | A tool that schedules steps, retries failures and shows run history (Airflow, Prefect, Dagster). Plain scripts + GitHub Actions do the same job at our scale. |
| **Rate limiting / politeness** | Pausing between requests (e.g. Nominatim 1 req/s) and honouring robots.txt. |
| **Upsert** | `INSERT … ON CONFLICT DO UPDATE` — insert new outlets, update existing ones, set `last_seen`. |

---

# Part D: The data pipeline in detail (for the chosen stack)

Context: Python pipeline → Neon PostGIS (schema owned by the Spring Boot app's **Flyway** migrations) → Spring Boot API → Next.js on Vercel. Source coverage (what All the Places already has for Malaysia) is in **`data-sourcing.md` §3.2**: ~20 Malaysia spiders, mostly international master-franchise chains (KFC 758, McDonald's 738, FamilyMart 506, Pizza Hut 457 …); **homegrown franchise brands are mostly not covered**, so most of the 50 brands need our own fetchers.

## D1. End-to-end flow

```
brands.yaml ──▶ FETCH (one fetcher per brand) ──▶ NORMALISE (Python) ──▶ LOAD to staging (Postgres)
                                                                              │
              run report ◀── MERGE in SQL (district, dedupe, upsert, closures) ◀┘
                  │
                  └──▶ if OK: Vercel deploy hook → site rebuild
```

| Step | Where it runs | What it does | Output |
|---|---|---|---|
| 0. Read config | Python | Load `brands.yaml`: id, name, category, costs + sources, and `outlet_source` (`atp:<spider>`, `locator:<module>`, `osm:<Qid>`, `csv:<file>`) | List of brand jobs |
| 1. Fetch | Python | Call the brand's source; save the raw response to `raw/<run_id>/<brand>.json` (debugging, replay) | Raw records |
| 2. Normalise | Python | Map each source's fields to one `RawOutlet` pydantic model; clean names/addresses; validate coordinates (inside Malaysia bbox); geocode missing coordinates (Nominatim, ≤1 req/s, cached in a `geocode_cache` table) | Clean rows |
| 3. Load to staging | Python → SQL | `COPY`/batch insert into `staging_outlets` tagged with `run_id` | Staging rows |
| 4. Merge | **SQL in PostGIS** (called from Python) | Assign state/district; dedupe within ~30 m; upsert into `outlets` (`first_seen`/`last_seen`); mark closures; refresh area statistics | Updated tables |
| 5. Report + publish | Python | Per-brand counts and changes vs last run; fail loudly on anomalies; trigger the Vercel deploy hook | Run summary, rebuilt site |

## D2. The four kinds of fetchers

**a) All the Places (ATP).** ATP publishes each weekly run's results (`https://data.alltheplaces.xyz/runs/latest.json` lists the files: per-spider GeoJSON in `output.zip`, plus `output.parquet`). We only need the Malaysia spiders: download, read the GeoJSON features for e.g. `familymart_my`, map `properties` (`name`, `addr:full`, `addr:postcode`, `ref`, …) and `geometry`.
- Pros: no scraping by us, CC0 licence, maintained by a community. Cons: their weekly schedule; a broken upstream spider means no data that week.

**b) Brand store locator (JSON/GraphQL API).** Found in browser DevTools → Network → Fetch/XHR. Typical fetcher:
```python
def fetch_tealive(client: httpx.Client) -> list[RawOutlet]:
    r = client.get("https://<brand-site>/api/stores", params={"country": "MY"})   # URL found in DevTools
    r.raise_for_status()
    return [RawOutlet(brand_id="tealive", source="locator", source_ref=str(s["id"]),
                      name=s["name"], address=s["address"], lat=s.get("lat"), lng=s.get("lng"))
            for s in r.json()["stores"]]
```
- One small module per brand (~20–60 lines). Polite: identifying User-Agent, ≤1 request/s, one run per week, never bypass logins/CAPTCHAs (see `data-sourcing.md` §5).
- This is where most effort goes, and where breakage happens (sites change).

**c) OpenStreetMap (Overpass API).** For brands tagged in OSM with a Wikidata id:
```
[out:json][timeout:120];
area["ISO3166-1"="MY"][admin_level=2]->.my;
nwr["brand:wikidata"="Q…"](area.my);
out center tags;
```
- Free, ODbL licence (attribution + share-alike), coverage uneven → fallback or cross-check.

**d) Manual CSV.** `data/manual/<brand>.csv` edited by hand for brands that only list outlets in text/images.

## D3. The merge step in SQL (why PostGIS does the geo work)

```sql
-- 1. Assign state & district (point in polygon, uses GiST index on districts.geom)
UPDATE staging_outlets s SET district_id = d.id, state_id = d.state_id
FROM districts d
WHERE s.run_id = :run AND ST_Contains(d.geom, s.geom);

-- 2. Dedupe: same brand within 30 m → keep one (first by source priority)
WITH ranked AS (
  SELECT s.*, ROW_NUMBER() OVER (
           PARTITION BY s.brand_id, ST_ClusterDBSCAN(s.geom::geometry, eps := 0.0003, minpoints := 1)
                        OVER (PARTITION BY s.brand_id)
           ORDER BY s.source_priority) AS rn
  FROM staging_outlets s WHERE s.run_id = :run)
DELETE FROM staging_outlets t USING ranked r WHERE t.id = r.id AND r.rn > 1;
-- (sketch: real query clusters first, then ranks; ~0.0003° ≈ 30 m)

-- 3. Upsert: new outlets get first_seen, existing ones get last_seen
INSERT INTO outlets (id, brand_id, name, address, geom, state_id, district_id, source, first_seen, last_seen, status)
SELECT id, brand_id, name, address, geom, state_id, district_id, source, :today, :today, 'open'
FROM staging_outlets WHERE run_id = :run
ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name, address = EXCLUDED.address, geom = EXCLUDED.geom,
  last_seen = EXCLUDED.last_seen, status = 'open';

-- 4. Closures: only for brands whose fetch SUCCEEDED this run and the previous run
UPDATE outlets o SET status = 'closed'
WHERE o.brand_id = ANY(:brands_ok_twice) AND o.last_seen < :previous_successful_run_date;
```
Alternatives: the same logic in Python with `shapely` (STRtree) or DuckDB-spatial. Doing it in PostGIS means one place for geo logic, spatial indexes for free, and SQL the user can show for the Java/SQL role.

## D4. Safety rules (from data-sourcing risks #10–11)

- A brand returning **0 rows** or **< 70% of last run's count** = suspected broken fetcher → its rows are not merged, no closures for that brand, run report flags it.
- An outlet is marked closed only after missing from **2 consecutive successful runs**.
- Every run has a `run_id`; staging rows and raw files are kept for a few runs → any run can be replayed or rolled back.
- The pipeline never deletes outlets; it only changes `status`.

## D5. Schema ownership with Spring Boot

Flyway (in the Spring Boot repo folder) owns **all** tables, including `staging_outlets`, `geocode_cache`, `pipeline_runs`. The Python pipeline only reads/writes rows. Rule: a schema change = a new Flyway migration first, then pipeline/API code. A small shared doc (`docs/data-model.md`) lists the tables.

## D6. Testing the pipeline

- **Fetchers:** saved sample responses (fixtures) + `pytest`; HTTP mocked with `respx` (httpx's mocking library). Catches parsing bugs without hitting brand sites.
- **Merge SQL:** run against a throwaway PostGIS (Docker `postgis/postgis` or Testcontainers-python) with small fixture data.
- **Live smoke test:** a manual workflow run with `--brands tealive,zus` before enabling the weekly schedule.

## D7. The three open proposals, with alternatives

| Decision | Proposal | Alternatives | Why the proposal |
|---|---|---|---|
| **Structure** | Plain Python package + small CLI (`typer`): `pipeline fetch|normalise|load|merge|run --brands …`; managed with **uv** (env + lockfile) | **Scrapy** project for all fetchers; **ATP-style spiders contributed upstream** (ATP runs them, we download); orchestrators (Prefect/Dagster/Airflow) | Most locators are one JSON request → Scrapy is heavier than needed; orchestrators add a service for a weekly job. Hybrid stays open: write fetchers cleanly and contribute stable ones to ATP later |
| **Libraries** | `httpx`, `pydantic` v2, `psycopg` 3, `geopy` (Nominatim), `rapidfuzz` (name matching), `typer`, `pytest` + `respx`; geo merge **in PostGIS SQL** | `requests`; `shapely` / `geopandas` / DuckDB-spatial for geo in Python; SQLAlchemy | Fewest dependencies; PostGIS already holds the data and indexes; SQL showcase for the Java/SQL goal |
| **Scheduling** | **GitHub Actions** weekly cron (e.g. Monday 03:00 MYT) + manual "Run workflow" button; secrets: Neon URL, Vercel deploy hook URL; local run for locators that block cloud IPs | Render cron job (paid); local Task Scheduler only; Prefect Cloud; a Spring `@Scheduled` job calling the pipeline | Free, logs kept per run, already where the code lives |

### Option worth deciding explicitly: contribute to All the Places?

| | Our own fetchers only | Contribute spiders to ATP | Hybrid |
|---|---|---|---|
| Who runs scraping | Us (GitHub Actions) | ATP's weekly run | Us first, then ATP for merged spiders |
| Code style | Simple httpx modules | Scrapy spiders following ATP conventions, reviewed by maintainers | Both |
| Speed to data | Immediate | After PR review/merge + next ATP run | Immediate |
| Maintenance | We fix breakage | Community can fix breakage | Shared over time |
| Benefit | Simplicity | Open-source contribution, data for everyone | Best of both |

---

# Part C: Deciding by measuring (so the choice is yours, not an LLM's)

Instead of choosing from tables, build two or three **spikes** (throwaway mini-versions, ½–1 day each) and compare real numbers. Suggested:

1. **Front-end spike:** the same "Tealive brand page + map of 50 outlets" in **two** frameworks (e.g. Next.js, which you know, vs one new one: Astro or SvelteKit or Angular). Measure: Lighthouse score and LCP on "Mobile, slow 4G"; total JS KB (DevTools → Network); how the code felt to write.
2. **Back-end spike:** one endpoint `GET /outlets?lat&lng&radius_km` against Neon PostGIS in **two** frameworks (e.g. FastAPI vs Spring Boot, or FastAPI vs ASP.NET Core). Measure: cold-start time after idle, memory in the container, p95 latency with a load tool (`oha` or `k6`), lines of code.
3. **Hosting spike:** deploy spike 1's static output to **two or three** hosts (e.g. Vercel, Cloudflare, S3 + CloudFront). Compare: setup time, TTFB from Malaysia (PageSpeed Insights or WebPageTest with a Singapore location), dashboard/logs quality, how deploys from GitHub Actions felt.

Record results in a small table in this file; the numbers plus your own experience become the decision reasons in §9.

---

## 9. Decisions

> Decided with the user, 2026-12-09 → 2026-12-11. These supersede `mvp-requirements.md` §5–§6 (static-JSON "API", Vercel-only stack).

| Layer | Decision | Reason |
|---|---|---|
| Project purpose | **Learning first**, not job-hunting | User, 2026-12-09 |
| Backend API | **Yes, from day one**: separate read-only API (brands, outlets incl. bbox and near-me, areas, meta) | User, 2026-12-09; confirmed on best-fit review 2026-12-10 |
| Back-end framework | **Spring Boot (Java), shape J1 in B3e**: Spring Boot 3.x/4.x on Java 21/25 LTS; Spring Data JPA + Hibernate Spatial for simple reads, native PostGIS SQL / `JdbcClient` for spatial queries; **Flyway** (plain SQL migrations) owns the schema; Bean Validation; springdoc-openapi → `openapi-typescript` types for Next.js; JUnit 5 + MockMvc + **Testcontainers (PostGIS)**; Docker; JVM tuned for 512 MB | User, 2026-12-10: goal of building more Java + SQL experience; Spring Boot's free-hosting weaknesses have known fixes. Pipeline stays Python (J1, not all-Java J2) to keep Python's scraping/geo tools |
| (history) | FastAPI was chosen on 2026-12-10 on best fit, then replaced by Spring Boot the same day for the Java/SQL learning goal. Previous FastAPI details: (shape C in B3d: separate read-only API) + **SQLAlchemy 2 + GeoAlchemy2**, **Alembic** migrations owning the schema, **pydantic** models shared with the Python pipeline, OpenAPI → `openapi-typescript` types for Next.js | User, 2026-12-10, after re-evaluating on best fit (B3d): one language wherever data is touched, shared models with the pipeline, documented public API, runs natively on Windows, deploys almost anywhere. Ruled out: ASP.NET Core (third language, no product benefit), Django (GDAL friction, admin not needed), Spring Boot, NestJS, "no backend" (A) and "Next.js as backend" (B) |
| (history) | ASP.NET Core was chosen on 2026-12-09 for learning value, then replaced by FastAPI on 2026-12-10 when the user switched the criterion to best fit | |
| Database | **PostgreSQL + PostGIS on Neon** (free plan; region nearest Malaysia, e.g. AWS Singapore); API via Spring Data JPA / JdbcClient (PostgreSQL JDBC driver); pipeline upserts via psycopg 3 into the Flyway-managed schema | User, 2026-12-10: best geo tools, fast wake-up, fits a public site. Ruled out: SQLite/SpatiaLite (teaches least), Azure SQL free offer (free on auto-pause, but monthly compute can run out and take the DB offline until next month), Supabase (pauses after ~1 week idle) |
| API hosting | **Render free web service in a separate workspace "Franchise-Map"** (empty, verified 2026-12-11; the user's other project stays in its own workspace), kept awake with **UptimeRobot** (5-min checks); Docker image, JVM tuned for 512 MB; Render region nearest Neon (Singapore if offered on free) | User, 2026-12-11: no card, separate 750 h allowance so the existing project isn't put at risk. Render docs grant hours per workspace; Render's terms on multiple workspaces were not found — accepted risk |
| Site framework | **Next.js (App Router) + TypeScript** — rendering mode (static export vs server rendering/ISR) to settle together with hosting | User, 2026-12-09, after comparing Next.js / Astro / React Router (B2b): deepen the React framework already partly known and most listed in jobs. Ruled out: Angular (payoff too small for this project), SvelteKit (rarely in job requirements), Vite SPA (SEO/social previews) |
| Map library | **MapLibre GL JS via `react-map-gl`** (follows from Next.js) | |
| Basemap tiles | **OpenFreeMap** now (style URL in config; self-hosted PMTiles later is optional) | Zero setup, no key, free (decided 2026-12-09) |
| Pipeline structure | **Plain Python package + `typer` CLI** (`fetch → normalise → load → merge → report`), managed with **uv**; design in Part D. **Hybrid ATP**: use ATP data where it exists, write our own fetchers, contribute stable ones to All the Places later | User, 2026-12-11 |
| Geo / data libraries | **`httpx`, `pydantic` v2, `psycopg` 3, `geopy` (Nominatim, cached), `rapidfuzz`, `pytest` + `respx`**; state/district assignment, dedupe, upsert and closures **in PostGIS SQL** (D3) | User, 2026-12-11 |
| Brand scope (input for `data-sourcing.md`) | Not only Malaysian brands: include **international chains** (KFC, McDonald's, …; ATP already covers several) and **Chinese brands popular in Malaysia**, especially F&B (e.g. Mixue, Chagee, Luckin Coffee). Brands not selling unit franchises stay marked via `franchise_model` / `accepting_franchisees` | User, 2026-12-11. Pipeline impact: many Chinese brands list stores only in apps/mini-programs, so expect more OSM/manual sources for them |
| Storage | Neon PostgreSQL is the system of record for outlets/areas; curated `brands.yaml` (costs, sources) stays in git and is loaded by the pipeline | Follows from the database + backend decisions (2026-12-10) |
| Scheduling | **GitHub Actions in a public repository**: weekly cron (e.g. Monday 03:00 MYT) + manual "Run workflow"; secrets: Neon connection string, Vercel deploy hook URL; local run on the user's PC only for brands whose locators block cloud IPs | User, 2026-12-11: standard runners are free with no minute limit on public repos (private would be 2,000 min/month; usage ~40–80). Alternatives considered: Windows Task Scheduler, Oracle VM cron, Cloud Run Jobs, Render cron (paid) |
| Repository | **Public** GitHub repo (needed for unlimited free Actions; fits the portfolio). Never commit secrets: Neon URL, deploy hook and any keys live in GitHub/Render/Vercel secrets | User, 2026-12-11 |
| Site hosting | **Vercel (Hobby)** for the Next.js site: pages statically generated at build from the Spring Boot API; the pipeline triggers a rebuild through a Vercel **deploy hook** after each weekly run (ISR optional later) | User, 2026-12-11: familiar platform, best Next.js support, no card. Caveat: Hobby is non-commercial only (ads/affiliate/sponsorship would need Pro) |

*Free-tier limits quoted above change often; re-check each provider's pricing page when signing up.*

### Sources (checked 2026-12-09)
- Randstad Malaysia, in-demand tech jobs: https://www.randstad.com.my/most-in-demand-jobs-malaysia-emerging-technology/
- Reeracoen, top IT jobs in Malaysia 2026: https://www.reeracoen.com.my/articles/top-it--tech-jobs-in-malaysia-2026
- Robert Walters Malaysia, software development jobs: https://www.robertwalters.com.my/expertise/technology-and-transformation/software-development-jobs.html
- Cloudflare, migrate from Pages to Workers static assets: https://developers.cloudflare.com/workers/static-assets/migrate-from-pages/
- Hosting free-tier comparison (third-party, verify with vendors): https://hostfleet.pages.dev/cf-pages-vs-vercel-vs-netlify-2026/
- AWS Free Tier terms and CloudFront always-free 1 TB: https://aws.amazon.com/free/terms · https://aws.amazon.com/blogs/aws/aws-free-tier-data-transfer-expansion-100-gb-from-regions-and-1-tb-from-amazon-cloudfront-per-month/
- Azure Static Web Apps quotas: https://learn.microsoft.com/azure/static-web-apps/quotas
