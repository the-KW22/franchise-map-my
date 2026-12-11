# Franchise Map Malaysia: MVP Requirements (v0.2)

> Status: scope and stack decided · updated 2026-12-11
> Goal: a side project, **learning first** (also a portfolio piece), that shows every outlet of franchise brands in Malaysia on one map, built for **would-be franchisees**.

---

## 1. Problem & audience

**User:** someone in Malaysia thinking of buying a franchise.

**Questions they can't easily answer today:**
1. Which franchise brands exist in my category and budget?
2. Where does each brand already operate, and how crowded is my area?
3. In my district, which brands are present, which are missing, and how many outlets are there per resident?
4. What does each brand cost to join (fee, capital, royalty)?

**What makes this different:** a single map that covers every franchise brand, plus area-level comparisons. No existing source does this (see §2).

---

## 2. Competitor / prior-art research

| Site / tool | What it does | Gap compared with our idea |
|---|---|---|
| [MFA Franchise Directory](https://mfa.org.my/?p=192) (Malaysian Franchise Association) | Brand directory by category. Brands get listed by paying for MFA membership | Members only. No outlet map. Not a full register |
| [MATRADE Malaysian Brands: Franchise](https://www.matrade.gov.my/en/choose-malaysia/directories/malaysian-brands-directory/111-franchise) | Company profile and contacts for exporting brands | Export-focused. No outlet locations |
| [Franchising.com: Malaysia](https://www.franchising.com/region/asia/malaysia/franchise_opportunities/) | Listings of brands that are recruiting franchisees | Paid listings. No locations. Thin coverage |
| [TrustedMalaysia](https://www.trustedmalaysia.com/best-franchise-malaysia/), [CompareHero](https://www.comparehero.my/blog/50-franchises-malaysia), [IQI blog](https://iqiglobal.com/blog/?p=64705) | Blog-style lists comparing fees and capital | Static articles. Undated, conflicting figures (e.g. Tealive capital RM250k+ vs RM460k+) |
| KPDN [MyFEX 2.0](https://myfexv2.kpdn.gov.my/) | Official franchise registration portal | No public search or export found. Registration only |
| Kalibrate, Buxton, SiteSeer, Maptive, Smappen, Esri ([overview](https://kalibrate.com/industries/franchise-location-analysis/)) | Paid site-selection and whitespace tools for **franchisors** | Enterprise pricing. Not aimed at Malaysian would-be franchisees |
| Google Maps | Find a single brand near you | One brand at a time. No franchise context, costs or comparisons |

**Conclusion:** the gap is real. Malaysian sources are brand directories with no map, and mapping tools are expensive enterprise products for franchisors. Nothing free and public combines all franchise brands' outlets on one map with cost data.

**Market size, for context:** KPDN reported 3,681 franchise registrations as of Oct 2026 ([RTM](https://berita.rtm.gov.my/niaga/senarai-berita-niaga/senarai-artikel/3681-pendaftaran-francais-direkodkan-62-2-peratus-francaisor-tempatan/)). That figure counts franchisees and other registrations too, so it is not the number of brands. MATRADE cites 600+ franchise systems. Big brands run hundreds of outlets each, e.g. Tealive about 830 and ZUS about 700 (unofficial counts). **Expect roughly 5,000 to 15,000 outlets for the top ~50 brands.**

---

## 3. MVP scope

### In scope
- **50 franchise brands across all categories**, curated by hand (see `data-sourcing.md` §2 for the inclusion rule).
- **Nationwide outlets** for those brands.
- **Map page:** clustered markers, filters for brand, category and state, a search box, and the user's own location.
- **Brand list and compare:** a sortable table of category, outlet count, franchise fee, initial capital and royalty.
- **Brand detail page:** description, cost figures (with source and date), an outlet mini-map, outlets per state, and a link to the brand's franchise enquiry page.
- **Area page (state, later district):** brands present, outlet counts, outlets per 100k residents, and brands *absent* from the area.
- **Data freshness:** a "last updated" date on every page, and sources listed on an About page.

### Out of scope for the MVP
User accounts, reviews, franchisor self-submission, lead forms, outlet growth history charts, drive-time catchments, and a mobile app.

### Definition of "franchise brand"
A brand is included if it **sells franchises in Malaysia**: it has a franchise or "become a partner" page, or it appears in the MFA directory or a news report of its KPDN registration. The site says *"outlets of franchise brands"*. It does not claim that each outlet is franchisee-owned, because that information isn't public.

---

## 4. Data

### 4.1 Data model

```
brands               (curated in brands.yaml in git, loaded into Postgres by the pipeline)
  id (slug)           e.g. "tealive"
  name, logo_url, category (F&B: beverage / fast food / café …; retail; services; education …)
  origin              local | international | china
  franchise_model     unit_franchise | master_franchise_only | company_owned | mixed
  accepting_franchisees  yes | no | unknown
  franchisor_company
  website, franchise_url
  franchise_fee_min/max, initial_capital_min/max, royalty_pct   (all nullable)
  cost_source_url, cost_as_of (date)
  wikidata_id         (for OSM matching, nullable)
  outlet_source       alltheplaces | locator | osm | manual
  last_refreshed

outlets              (PostgreSQL + PostGIS, geometry(Point, 4326))
  id                  "{brand}:{source_ref}"
  brand_id
  name, address, postcode, city, state, district
  lat, lng
  source, source_ref, source_url
  first_seen, last_seen    (an outlet missing for 2 runs is marked closed)

areas (static reference)
  state / district polygons + population
```

### 4.2 Where each piece comes from

| Data | Source | Licence / notes |
|---|---|---|
| **Brand list** | Curated by hand from the MFA directory, brands' franchise pages, CompareHero/TrustedMalaysia lists and KPDN news | Our own curation |
| **Cost figures** | Each brand's own franchise page or brochure first, then reputable articles. Always store the source and date | Facts. Cite the source |
| **Outlets: option A** | **[All the Places](https://github.com/alltheplaces/alltheplaces)**, an open-source project with 2,000+ store-locator scrapers and weekly GeoJSON output | **CC0 data, MIT code.** Check first which Malaysian brands it already covers. We can write new spiders for it and contribute them back (good for a portfolio) |
| **Outlets: option B** | The brand's own store locator. Most call a JSON API you can see in the browser's Network tab | Check robots.txt and terms. Fetch slowly, cache results, and credit the source |
| **Outlets: option C** | **OpenStreetMap** through the Overpass API, using `brand:wikidata=Q…` inside Malaysia | ODbL licence: attribute and share alike. Coverage is patchy; use it as a fallback or cross-check |
| **Outlets: option D** | Manual entry or a CSV for small brands | Last resort |
| **Geocoding** (when a locator gives an address but no coordinates) | Nominatim (OSM). Limit of 1 request per second, with results cached | Free. Avoid Google, whose terms block storing results |
| **State & district boundaries** | geoBoundaries or OSM admin boundaries (GeoJSON) | CC BY / ODbL |
| **Population by district** | **OpenDOSM / data.gov.my** open API | Open government data |
| **Map tiles** | OpenFreeMap (free, no API key) | Attribution required |

**Not used:** the Google Places API. It costs money and its terms forbid storing results.

### 4.3 Data pipeline

Python package with a `typer` CLI, managed with `uv` (full design in `tech-stack-options.md` Part D):

```
brands.yaml (curated, in git)
      │
      ▼
fetch ──── per brand: ATP output | own locator fetcher (httpx) | Overpass query | manual CSV
      │
      ▼
normalise ── clean names/addresses (pydantic models) → geocode if needed (geopy + Nominatim, cached)
      │
      ▼
load ───── upsert raw outlets into Neon PostgreSQL (psycopg 3) – staging tables
      │
      ▼
merge ──── in PostGIS SQL: assign state/district (ST_Contains) → dedupe (same brand ≤30 m,
      │     rapidfuzz on names) → validate (inside Malaysia) → first_seen / last_seen / closed
      ▼
report ─── run summary per brand (counts, failures) → trigger Vercel deploy hook
```

It runs **weekly on GitHub Actions** (public repo, e.g. Monday 03:00 MYT) and can also be started by hand. Brands whose locators block cloud IPs run locally on the user's PC.

---

## 5. API

**A read-only backend API from day one** (decided 2026-12-09, for learning value). The pipeline writes to the database; the API only reads.

| Endpoint | Content |
|---|---|
| `GET /brands` | All brands with category, cost fields and outlet counts (filters: category, accepting_franchisees) |
| `GET /brands/{id}` | One brand with costs, sources and per-state counts |
| `GET /outlets?bbox=…&brand=…&category=…` | Outlets inside the visible map area |
| `GET /outlets/near?lat=…&lng=…&radius_km=…` | Outlets near a point (PostGIS `ST_DWithin`) |
| `GET /areas` / `GET /areas/{state or district}` | Population, outlets by brand, outlets per 100k, missing brands |
| `GET /meta` | Last refresh time, run status, source credits |

The OpenAPI spec (springdoc-openapi) generates TypeScript types for the Next.js site (`openapi-typescript`).

---

## 6. Tech stack (decided 2026-12-11)

Full reasoning and the options considered are in **`tech-stack-options.md` §9**.

| Layer | Choice |
|---|---|
| Site | **Next.js (App Router) + TypeScript**: pages statically generated at build time from the API, rebuilt weekly via a Vercel deploy hook |
| Map | **MapLibre GL JS** via `react-map-gl` + **OpenFreeMap** tiles |
| API | **Spring Boot (Java 21/25 LTS)**: Spring Data JPA + Hibernate Spatial, native PostGIS SQL via `JdbcClient`, Bean Validation, springdoc-openapi; tests with JUnit 5, MockMvc, Testcontainers (PostGIS); Docker, JVM tuned for 512 MB |
| Database | **Neon PostgreSQL + PostGIS** (free plan, Singapore region); schema owned by **Flyway** SQL migrations |
| Pipeline | **Python** package + `typer` CLI, `uv`; `httpx`, `pydantic` v2, `psycopg` 3, `geopy`, `rapidfuzz`, `pytest` + `respx` |
| Outlet sources | **Hybrid All the Places**: use ATP data where it exists, write our own fetchers, contribute stable ones to ATP later |
| Scheduling | **GitHub Actions** weekly cron + manual run (public repo → free minutes) |
| Site hosting | **Vercel Hobby** (non-commercial only) |
| API hosting | **Render free web service** in its own "Franchise-Map" workspace, kept awake by **UptimeRobot** |
| Repository | **Public GitHub repo**; secrets only in GitHub/Render/Vercel settings |

**Repository layout**
```
franchise-map/
  web/            Next.js site
  api/            Spring Boot API (Flyway migrations in src/main/resources/db/migration)
  pipeline/       Python package: fetchers/, normalise, load, merge, report; brands.yaml
  docs/           requirements, data sourcing, tech stack
  .github/workflows/  refresh.yml (weekly), ci.yml
```

---

## 7. Non-functional requirements
- **Mobile first.** Most users will browse on a phone.
- **Performance:** first map paint under 2.5 s on 4G. The map loads only outlets inside the visible area (`/outlets?bbox=`), clustered.
- **Accuracy:** each outlet links back to its source. A "report a wrong location" link opens a GitHub issue or form.
- **Ethics and legal:** follow robots.txt and rate limits, credit every source, show OSM/ODbL notices, and include a disclaimer that this is not financial advice and figures may be outdated.
- **Cost:** RM0 per month on free tiers (Vercel Hobby, Render free, Neon free, GitHub Actions on a public repo).
- **Cold starts:** the Render free service sleeps when idle; UptimeRobot pings it every 5 minutes, and the site is statically generated so visitors never wait on the API for page loads.

---

## 8. Milestones

| # | Milestone | Done when |
|---|---|---|
| 0 | **Brand list + feasibility** | Candidate list done (`brand-candidates.md`). **Batch 1 (10 brands)** verified in `brand-verification.md`; the rest are verified in batches as fetchers get written (plan in `brand-candidates.md` §D). For each brand: outlet source chosen (ATP, locator, OSM or manual) and cost data found |
| 1 | **Foundations** | Repo, Neon database with Flyway schema, pipeline v1 loading 5 brands end to end with state assignment and dedupe |
| 1b | **API v1** | Spring Boot `/brands`, `/outlets` (bbox, near) and `/meta`, deployed to Render |
| 2 | **Map UI** | Clustered map with filters, search and geolocation, reading the API, deployed to Vercel |
| 3 | **All MVP brands** | Remaining fetchers written. Weekly cron job runs |
| 4 | **Brand + compare pages** | Brand detail pages and the cost compare table |
| 5 | **Area pages** | State and district stats, per-capita figures, missing brands |
| 6 | **Polish** | About/sources page, SEO metadata, Open Graph images, README write-up |

---

## 9. Decisions
1. **Categories:** all categories, not F&B only. About 8 categories × 5–8 brands. *(2026-12-09)*
2. **Brand count:** 50. *(2026-12-09)*
3. **Brand scope:** local brands **plus international chains and Chinese brands popular in Malaysia** (e.g. Mixue, Chagee, Luckin Coffee). Brands that don't sell unit franchises are marked via `franchise_model` / `accepting_franchisees`. *(2026-12-11)*
4. **Language:** English only. *(2026-12-09)*
5. **Pipeline language:** Python. *(2026-12-09)*
6. **All the Places:** hybrid. Use ATP data where it exists, write our own fetchers, contribute stable ones later. *(2026-12-11)*
7. **Purpose:** learning first, portfolio second. *(2026-12-09)*
8. **Tech stack:** see §6 and `tech-stack-options.md` §9. *(2026-12-11)*
9. **Name and domain:** on hold until deployment.

Data sources, franchise-term collection and legal risks are in **`data-sourcing.md`**.

---

### Sources
- MFA Franchise Directory: https://mfa.org.my/?p=192
- MATRADE franchise directory: https://www.matrade.gov.my/en/choose-malaysia/directories/malaysian-brands-directory/111-franchise
- Franchising.com Malaysia: https://www.franchising.com/region/asia/malaysia/franchise_opportunities/
- TrustedMalaysia: https://www.trustedmalaysia.com/best-franchise-malaysia/
- CompareHero: https://www.comparehero.my/blog/50-franchises-malaysia
- IQI: https://iqiglobal.com/blog/?p=64705
- KPDN Franchise Development Division: https://www.kpdn.gov.my/en/corporate-info/department/deputy-secretary-general-domestic-trade-development/distributive-trade-and-business-sector/franchise-development-division
- MyFEX 2.0 background: https://dsly-law.com/2/
- RTM (3,681 registrations): https://berita.rtm.gov.my/niaga/senarai-berita-niaga/senarai-artikel/3681-pendaftaran-francais-direkodkan-62-2-peratus-francaisor-tempatan/
- Bernama (franchisor counts): https://bernama.com/en/news.php?id=2642671
- MATRADE industry overview: https://www.matrade.gov.my/documents/ebook/franchise/files/assets/basic-html/page7.html
- Kalibrate franchise analysis: https://kalibrate.com/industries/franchise-location-analysis/
- Buxton: https://www.buxtonco.com/solutions/franchise/products/franchise-franchise-unit-potential-analysis
- All the Places: https://github.com/alltheplaces · https://wiki.openstreetmap.org/wiki/All_the_Places
- OSM brand:wikidata: https://wiki.openstreetmap.org/wiki/Key:brand%3Awikidata
- Name Suggestion Index: https://wiki.openstreetmap.org/wiki/Name_Suggestion_Index
