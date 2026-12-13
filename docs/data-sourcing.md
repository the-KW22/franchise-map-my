# Data Sourcing, Franchise Terms & Risks (draft v0.1)

> 2026-12-09, updated 2026-12-11 · Companion to `mvp-requirements.md` (stack: `tech-stack-options.md` §9). Covers: where brands, outlets and franchise terms come from, and the legal or practical issues that could cause problems.
> **Not legal advice.** Malaysian law points below come from secondary sources (law-firm guides). Check the statute text before relying on any of them.

---

## 1. Three kinds of data, three different problems

| Data | Difficulty | Main source | Refresh |
|---|---|---|---|
| **A. Brand list** (which 50 brands, and are they really franchises?) | Medium: needs judgement | Manual curation | Every few months, by hand |
| **B. Outlet locations** | High volume, technical | All the Places + our own scrapers + OSM | Automated, periodically |
| **C. Franchise terms & costs** | Hard: often not public | Brands' own franchise pages, brochures, expos | By hand, each value with a date |

---

## 2. A. Brand list: deciding what counts as a "franchise"

### Where to find candidates
- **Malaysian Franchise Association directory**, browsable by category: <https://mfa.org.my/?p=192>. Members only, so it isn't complete.
- **MATRADE franchise brand directory**: <https://www.matrade.gov.my/en/choose-malaysia/directories/malaysian-brands-directory/111-franchise>
- **Lists**: CompareHero, TrustedMalaysia, IQI, Franchising.com Malaysia
- **Franchise International Malaysia (FIM) expo** exhibitor lists (run by MFA every year)
- **KPDN register (MyFEX 2.0)**: <https://myfexv2.kpdn.gov.my/>. I found no public search. Section 56 of the Franchise Act lets the Registrar allow public inspection of disclosure documents, at its discretion. We could email the division (francais@kpdnhep.gov.my) to ask whether a list of registered franchisors is available. **The user would send this, not me.**

### The trap: a famous chain isn't always a franchise you can buy
Some big chains are **company-owned**. Others are run by **one master franchisee** that doesn't sell individual units (a Malaysian company holds the whole country's rights). They are "franchises" legally, but a would-be franchisee **can't buy one**.

So every brand gets two fields:

| Field | Meaning | Example values |
|---|---|---|
| `franchise_model` | How the brand operates in Malaysia | `unit_franchise` · `master_franchise_only` · `company_owned` · `mixed` |
| `accepting_franchisees` | Can an individual apply today? | `yes` (franchise page / enquiry form exists) · `no` · `unknown` |

**Inclusion rule for the 50:** a brand needs a working franchise/partner enquiry page, or an MFA listing, **and** an outlet source we can use. Big master-franchise brands (KFC, McDonald's and similar) can be shown as *"benchmark / competitor"* brands, marked "not open to franchisees". Their outlets are still useful for judging how crowded an area is.

### Brand scope (decided 2026-12-11)
Not only Malaysian brands. Include:
- **Local brands** that sell franchises (the core for would-be franchisees).
- **International chains** (KFC, McDonald's, Pizza Hut, …). Several are already in ATP. Many are master franchises, so they are often `accepting_franchisees: no` but still useful as benchmarks.
- **Chinese brands popular in Malaysia**, especially F&B (e.g. Mixue, Chagee, Luckin Coffee). Their franchise models vary a lot, so check each one. Many list stores only in mobile apps or WeChat mini-programs, not on a website, so expect more **OSM or manual** sources for these.

Each brand's `origin` is `local`, `international` or `china`.

### Categories (all, as decided)
F&B (beverage, fast food, café, restaurant, bakery/dessert), convenience & retail, health & beauty (salons, pharmacies, spas), education & tuition/enrichment, services (laundry, car care, printing, logistics), fitness, childcare, property/agency.
**Target: about 8 categories × 5–8 brands = 50.**

---

## 3. B. Outlet locations

### 3.1 Source priority for each brand (hybrid ATP approach, decided 2026-12-11)
1. **All the Places (ATP)**, if it already has a spider (scraper) for the brand. Free, open licence (CC0), refreshed weekly.
2. **The brand's own store locator.** Most locator pages call a JSON or GraphQL API in the background. Open the browser's DevTools → Network tab, filter by Fetch/XHR, and look for the request that returns the outlet list. Then write a small fetcher for it. *Example: ATP's `kfc_my` spider queries `https://kfc.com.my/graphql` directly.*
3. **OpenStreetMap (Overpass API)**, filtered by `brand:wikidata=Q…` inside Malaysia. Useful as a fallback or cross-check. Malaysian coverage is uneven.
4. **Manual CSV** for small brands that only list outlets as text or images (e.g. Instagram posts).

### 3.2 What All the Places already covers in Malaysia (checked 2026-12-09)
ATP has **6,125 spiders** worldwide. The latest run (28 Nov – 2 Dec 2026) produced 47.5M locations. **About 20 spiders are Malaysia-specific**, plus some multi-country brands that include Malaysia:

| Spider | Brand | Outlets in latest run |
|---|---|---|
| `kfc_my` | KFC | 758 |
| `mcdonalds_my` | McDonald's | 738 |
| `familymart_my` | FamilyMart | 506 |
| `pizza_hut_my` | Pizza Hut | 457 |
| `econsave_my` | Econsave | 230 |
| `burger_king_my` | Burger King | 184 |
| `nandos_my` | Nando's | 82 |
| `delifrance` (multi-country) | Delifrance | 72 (all countries) |
| `five_guys_my` | Five Guys | 2 |
| also | AEON BiG, Giant, The Store, Pacific, Super Jimat, Milimewa, Tyreplus, POS Malaysia, Digi, car dealers, Costa, Mister Minit, Yogurt Factory, Sephora, … | – |

**What this means (and why hybrid):** ATP covers the big international chains, which are mostly master franchises. It does **not** cover the homegrown franchise brands that matter most to our users: bubble tea and coffee chains, local fast food, tuition centres, laundromats and so on. **Expect to write scrapers for most of the 50 brands ourselves.** We write them in our own `pipeline/fetchers/` package first (fast iteration), in a style close to ATP's, and contribute the stable ones to ATP later.

Downloading ATP data: `https://data.alltheplaces.xyz/runs/latest.json` returns links to the latest `output.zip` (GeoJSON per spider), `output.parquet` and `output.pmtiles`. We only need to filter for the Malaysian spiders.

### 3.3 Fields we keep (and don't)
**Keep:** brand, outlet name, address, postcode, city, state, lat/lng, source, source ref/URL, first_seen, last_seen.
**Don't keep:** phone numbers, owner or manager names, emails. Small franchise outlets sometimes list a franchisee's **personal mobile number**, and storing that adds PDPA risk for no benefit (see §5).

### 3.3b How the fetchers behave (built 2026-12-11)
- **One client for everything:** identifying User-Agent, at most 1 request per second per host, retries with backoff on 429/5xx (never on 4xx), every response saved under `data/raw/<run>/` for replay. Choices: [ADR-0005](adr/0005-pipeline-design-choices.md).
- **ATP without the 3 GB download:** the fetcher reads the zip's index and one spider file with HTTP range requests (about 3 requests).
- **Ordinary AJAX headers are fine, workarounds are not:** Secret Recipe's endpoint wants `Accept: application/json` and `X-Requested-With`. Nothing is spoofed, and a 403 is a stop, not a puzzle.
- **Not stored:** phone numbers and emails appear in several sources (ATP, Secret Recipe, Q-dees, Focus Point). The models have no field for them, so they cannot reach the database (PDPA).
- **Cost of politeness:** Q-dees takes about 4.5 minutes (one page per centre); Tealive, Marrybrown, Focus Point and Cleanpro geocoding is about 1,400 lookups on a first run, cached afterwards.

### 3.4 Geocoding & admin areas
*Built 2026-12-11:* Nominatim, 1 request/s, every address looked up once (misses cached too, in `geocode_cache`). If the full address fails it is retried without the lot/unit part in front, never at town level: a town-centre pin would put neighbouring outlets of one brand on the same point and the 30 m dedupe would merge them. Geocoded rows are not marked in the database yet.
- If the locator gives an address but no coordinates, use **Nominatim** (OSM) through `geopy`, with results cached. Its usage policy allows at most 1 request per second, requires a proper User-Agent and caching, and forbids heavy bulk use. Fine for a few hundred addresses.
- To assign each outlet a state and district, load geoBoundaries / OSM admin boundaries into PostGIS and use `ST_Contains` in the merge step. Dedupe and closure detection also run as PostGIS SQL.
- Population by district comes from **OpenDOSM / data.gov.my**.

---

## 4. C. Franchise terms & costs: what we can and can't know

### 4.1 How the Malaysian system works
- Under the **Franchise Act 1998** (amended 2020), franchisors must register with the Registrar of Franchises (KPDN, via MyFEX 2.0).
- The franchisor must give a prospective franchisee the **Franchise Disclosure Document (FDD)**, the draft agreement and supporting documents **at least 10 days before signing** (s.15 per most sources). These include financials and manuals.
- After signing, the franchisee has a **7-working-day cooling-off** right (s.18(4)).
- Since the 2020 amendments, **franchise consultants and brokers must also register** via MyFEX.

**Key point:** the detailed terms (the FDD) go **privately to serious prospects**, usually under a **non-disclosure agreement**, and only after an enquiry or interview. **They are not public, and we must not publish them.**

### 4.2 What we *can* publish
Only what franchisors **publish themselves**, or what reputable media report:

| Field | Typically public? | Where it usually appears |
|---|---|---|
| Franchise fee | Often | Franchise page, brochure PDF, expo booth, news interviews |
| Total initial investment / capital range | Often | Same |
| Royalty % | Sometimes | Same |
| Marketing/advertising fee % | Sometimes | Same |
| Space/shop size requirement | Often | Franchise page ("min 800 sq ft, ground floor") |
| Contract term & renewal | Sometimes | Brochure |
| Training & support offered | Usually (marketing text) | Franchise page |
| Payback period / ROI claims | Sometimes, but **marketing claims** | Show only as "Brand claims …", never as fact |
| Full agreement, financials, outlet P&L | **No**: FDD only | Not publishable |

Each value is stored with `value`, `source_url`, `source_type` (official / media / blog), `as_of` (date) and `quoted_text` (a short snippet as evidence). The UI shows **"Not publicly disclosed – enquire with franchisor"** instead of guessing.

### 4.3 How we collect it
1. Read the brand's franchise page and any downloadable brochure.
2. Search news (The Star, Bernama, The Edge, SoyaCincau, Vulcan Post) for "<brand> franchise fee".
3. Look at blog lists last, labelled `source_type=blog`, and only when nothing better exists.
4. **Don't** submit enquiry forms pretending to be a prospect to obtain FDDs. That would be misleading, and the documents are confidential anyway. If the user wants to ask a franchisor what is public, they can do so openly as the site's author.

Expect **gaps**: for maybe 30–50% of brands, at least one cost field will be "not disclosed". That's fine, and honest.

---

## 5. Risks & how we handle them

| # | Risk | Why it matters | Mitigation |
|---|---|---|---|
| 1 | **Publishing confidential franchise terms** | FDD contents are usually under NDA. Publishing them could breach confidence | Publish only franchisor-public or media-reported figures. Never accept leaked FDDs from users |
| 2 | **Wrong cost data → bad investment decision** | People may make big decisions using our numbers | Show source and date on every figure, plus a "verify with franchisor" disclaimer and a "Report an error" link. No "best franchise" rankings or recommendations |
| 3 | **Looking like an unregistered franchise broker/consultant** | Brokers and consultants must register under the amended Act | Run no lead-gen, take no commissions, never act as intermediary, only link to the brand's own enquiry page. State "independent, not affiliated" on the site |
| 4 | **Scraping: terms of service** (runs from GitHub Actions; some sites block cloud IPs, and those brands run from the user's PC) | No Malaysian case law on scraping found. A ToS breach is mainly a contract issue if you agreed to the terms | Use ATP/OSM first. Fetch only public locator data, slowly (≤1 request/s), cache, once per refresh, with an identifying User-Agent. Stop if a brand objects |
| 5 | **Scraping: bypassing protection** | Copyright Act s.36A prohibits circumventing technological protection measures | Never bypass logins, CAPTCHAs, tokens or bot protection. If a locator is protected, use OSM or manual entry |
| 6 | **Copyright in data** | Malaysia has no separate database right, and bare facts (addresses, coordinates) are generally not copyright works. Descriptions and photos are | Store facts only. Write brand descriptions ourselves. No copied marketing text or photos |
| 7 | **Logos & trademarks** | Logos can be protected by both copyright and trademark | MVP: **text names plus a coloured category icon, no logos**. Later, maybe logos from Wikidata/Commons where the licence allows, plus a "trademarks belong to their owners" notice |
| 8 | **PDPA (personal data)** | The 2024 PDPA amendments (in force from 2025) raised the obligations | Don't store personal phone numbers or names. Outlets are business locations. Any feedback form collects nothing personal, or uses GitHub issues |
| 9 | **OSM licence (ODbL, share-alike)** | Mixing OSM rows into our dataset makes the combined database ODbL | Tag OSM-sourced rows. Attribute "© OpenStreetMap contributors". Publish our dataset under ODbL if it includes OSM data (fine for a side project) |
| 10 | **Defamation and false "closures"** | A scraper failure looks like an outlet closure. "Brand X closed 40 outlets" could be false and harmful | Mark an outlet closed only after it is missing from **2+ successful runs**. Ignore failed runs (0 results). Never publish closure trends in the MVP |
| 11 | **Data quality** | Duplicates (mall + street listings), wrong coordinates, outlets outside Malaysia | Dedupe within ~30 m, check against a Malaysia bounding box/polygon, spot-check samples per brand |
| 12 | **Brand objects to being listed** | Possible even when everything is lawful | Have a takedown/contact process. Remove the brand promptly |

---

## 6. How often to refresh (and why)

| Data | Suggested cadence | Reason |
|---|---|---|
| Outlets | **Weekly** (any cadence from daily to monthly would work) | Outlets open and close over weeks, not hours. ATP itself runs weekly. Weekly is gentle on brand sites and free in CI. Daily adds load but almost no value |
| Franchise costs | **Manual, quarterly** (or when a brand announces changes) | Changes rarely and needs human judgement |
| Brand list | **Manual, every few months** | Editorial decision |
| Boundaries & population | **Yearly** | Census or official updates |

---

## 7. Next steps
1. ✅ Candidate list drafted: `brand-candidates.md` (50 + benchmarks + reserves).
2. Verify in batches (batch 1 = 10 brands, see `brand-candidates.md` §D). For each brand, record: franchise page URL, `accepting_franchisees`, and outlet source (ATP spider / locator API found / OSM / manual).
3. Collect public cost figures with sources.
4. Prototype 3 fetchers: one from ATP (e.g. `familymart_my`), one locator API, and one from OSM.
5. Check the 3–5 Chinese brands on the list early. They are the most likely to need OSM or manual sources.

### Sources
- All the Places: <https://github.com/alltheplaces/alltheplaces> · latest run metadata <https://data.alltheplaces.xyz/runs/latest.json> · why-spider policy <https://github.com/alltheplaces/alltheplaces/blob/master/docs/WHY_SPIDER.md>
- Franchise Act 1998 (official reprint, pre-2020): <https://www.kpdn.gov.my//images/dokumen/awam/perundangan/AktaBI/8-bi-Franchise-Act-1998-as-at-1-1-2013.pdf>
- Legal500 Malaysia franchise guide: <https://www.legal500.com/guides/chapter/malaysia-franchise-licensing/>
- Bird & Bird franchise law tracker (Malaysia): <https://twobirds.com/en/trending-topics/international-franchise-laws/page-components/international-franchise-law-tracker/malaysia>
- Mondaq: registration of franchises: <https://www.mondaq.com/franchising/1026324/registration-of-franchises-in-malaysia>
- Baker McKenzie: 2020 amendments: <https://insightplus.bakermckenzie.com/bm/intellectual-property/malaysia-amendments-to-the-malaysian-franchise-act-in-force>
- MyFEX 2.0 overview: <https://dsly-law.com/2/>
- Asia IP Law: web scraping legal landscape: <https://asiaiplaw.com/article/the-legal-landscape-of-web-scraping>
- Chambers: Trade Marks & Copyright 2026, Malaysia: <https://chambers.com/practice-guides/guides/trade-marks-copyright-2026/malaysia>
- MFA directory: <https://mfa.org.my/?p=192>
