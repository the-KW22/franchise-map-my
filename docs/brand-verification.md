# Brand verification, batch 1

Checked 2026-12-11 by a low-cost research session. Scope: the 10 brands in `brand-candidates.md` §D. Every fact has a source URL. "Not found" means I looked and could not find it, not that it does not exist. Costs are only included when they appear on the brand's own franchise page.

How I checked: plain HTTP GETs with a descriptive user agent, one request per endpoint, no login, CAPTCHA or bot-protection bypass, no form submitted. OSM counts are Overpass `out count` for `brand:wikidata` inside the `ISO3166-1=MY` area, run on 2026-12-11 (see the note under the table for the two brands with no Wikidata brand item).

## Summary

| Brand | franchise_model | accepting_franchisees | Outlets in MY (approx.) | Recommended source | Wikidata | OSM (MY) |
|---|---|---|---|---|---|---|
| Tealive | unit_franchise | yes (per 2023 support article) | ~744 (locator, counted) | Locator HTML (16 state pages) + geocode; OSM to cross-check | Q95722097 | 261 |
| Mixue | unit_franchise | yes | 700+ (2025 press, not official) | OSM + manual CSV (no public locator) | Q107406476 | 215 |
| Marrybrown | unit_franchise | yes | 255 (locator, counted) | Locator (WordPress REST list + page HTML) + geocode | Q3380773 | 131 |
| Secret Recipe | unit_franchise (partly inferred) | unknown (no franchise page found) | 365 in MY (locator JSON, counted) | **Locator JSON API** (has lat/lng) | Q7444079 | 175 |
| 7-Eleven Malaysia | mixed | yes | ~2,700 (annual report) | Locator (Agile Store Locator, nonce) or OSM; no ATP spider | Q259340 | 1,639 |
| FamilyMart (MY) | master_franchise_only (benchmark) | no | 506 (JSON feed, counted) | **ATP** `familymart_my` | Q11247682 | 148 |
| ~~Kumon (MY)~~ **dropped** | unit_franchise (instructor-franchisee) | unknown | not found | swapped for Q-Dees (2026-12-11) | Q142054 | 11 |
| **Q-Dees** (replaces Kumon) | unit_franchise | yes | 261 (centre list API, counted) | **Locator: WordPress REST `centre_list`** + centre pages | not found | ~11 (name query) |
| Cleanpro | unit_franchise | yes | 300+ (press, not official) | Locator `admin-ajax` (paginated) + OSM by name | not found | ~19 (name query) |
| Focus Point | mixed | yes | 207 (company, Mar 2026); 209 entries on locator | Locator HTML (one page) + geocode | not found for the brand (Q139387693 is the holding company) | ~19 (name query) |
| Anytime Fitness (MY) | mixed | unknown | 100 (Jan 2026, press) | **ATP** `anytime_fitness` (filter `country=MY`) | Q4778364 | 22 |

Note on OSM: Overpass was overloaded (many 502/504 responses), so counts came from retries. The Kumon, Cleanpro, Focus Point and Anytime Fitness counts were measured on 2026-12-11 on the maps.mail.ru Overpass mirror (Cleanpro and Focus Point both returning 19 is a coincidence). Cleanpro and Focus Point have no brand Wikidata item I could find, so their figure is a `name~"^Cleanpro"` / `name~"^Focus Point"` count instead of a `brand:wikidata` count. Treat those two as rough.

## Findings that change the plan

- **Best sources in this batch:** FamilyMart (ATP, 506 records with coordinates, run of 2026-12-05 had 0 errors), Secret Recipe (clean JSON with coordinates), Marrybrown (WordPress REST gives the outlet list, but no coordinates).
- **No coordinates in the source:** Tealive, Marrybrown and Focus Point list addresses only, so the pipeline needs a geocoding step. That is a real cost; budget for it in milestone 2.
- **Bot protection:** `anytimefitness.com` (Imperva/Incapsula) serves a challenge page to a plain client. I did not try to get past it. ATP already scrapes it, so use ATP output, not our own fetcher.
- **Kumon:** `kumon.com.my` timed out from two different clients here (curl and the in-app browser), so nothing about the official site or locator was verified. Treat as unverified.
- **Mixue:** official site has no store locator; the franchise page is a hotline plus an eight-step process.
- **Swap candidates:** recommend **swapping Kumon** for a reserve (e.g. Senheng or Domino's from §C) if the official site is still unreachable from a normal network, because it is the only brand with nothing verified. FamilyMart should stay as a **benchmark** only (not open to individual franchisees), but it is the cleanest ATP test case. Everything else can stay. Anytime Fitness can stay too, but its `accepting_franchisees` needs a human check because its franchise page is behind bot protection.

---

## Live fetch check (2026-12-11)

Run by the pipeline's own fetchers on 2026-12-11, without a database. Raw notes: [the session record](raw/2026-12-11-m1-pipeline-session.md). Corrections to the sections below are listed here.

| Brand | Fetched | Source used | Corrections |
|---|---|---|---|
| Tealive | 745 | locator HTML, 16 state pages | no coordinates, geocoded |
| Mixue | 215 | OSM `Q107406476` | undercounts vs 700+ in press |
| Marrybrown | 255 | REST list + `/location/` page | the page has the addresses; individual outlet pages do not |
| Secret Recipe | 365 | locator JSON | needs `Accept: application/json` and `X-Requested-With: XMLHttpRequest`, else an empty body |
| 7-Eleven | 2,983 | ASL plugin, 2 requests | **confirmed**: JSON with coordinates; count is above the annual report's 2,700 |
| FamilyMart | 506 | ATP `familymart_my` | matches |
| Q-dees | 261 | REST list + 261 centre pages | JSON-LD on each page has coordinates and address |
| Cleanpro | 133 | `admin-ajax` per state, paged | only some outlet types listed; press says 300+ |
| Focus Point | 209 | one page | 233 entries before removing repeats; `/store-locator` is not disallowed by `robots.txt` |
| Anytime Fitness | 73 | ATP `anytime_fitness`, `MY` | press says about 100 clubs |

## 1. Tealive

- **Official site:** https://www.tealive.com.my/ (200; robots.txt allows `/`, disallows `/shop/`; https://www.tealive.com.my/robots.txt).
- **Franchise page:** none on the main site. "Business opportunities" (https://www.tealive.com.my/business/) is a corporate/B2B enquiry (bulk drinks, vouchers, events), not a franchise page. The franchise route is an official support article, last modified 2023-11-27: https://tealive.freshdesk.com/en/support/solutions/articles/153000091021-how-can-i-join-tealive-as-a-franchisee-in-malaysia-. It says the franchise program investment ranges from RM400k to RM650k depending on location size and store format, points to an enquiry form (Microsoft Forms), and gives the franchise team number 03 6151 8581. It is a support article, not a franchise page, and it is three years old.
- **Model:** `unit_franchise`; `accepting_franchisees: yes` as of the 2023 article, current status not confirmed.
- **Locator:** https://www.tealive.com.my/outlets/ , then 16 state pages such as https://www.tealive.com.my/outlets/kedah/ . Server-rendered HTML (Next.js). Each outlet has name, address, hours and a Google Maps `cid` link. **No lat/lng.**
- **Outlet count:** about 744. I fetched the 16 state pages once each; each outlet's "Open in Google Maps" text appears twice in the HTML (checked on Kedah: 43 outlets, 86 matches), and the total of matches was 1,489. By state (outlets): Johor 84, Kedah 43, Kelantan 20, Kuala Lumpur 62, Labuan 2, Melaka 24, Negeri Sembilan 31, Pahang 32, Penang 41, Perak 54, Perlis 7, Putrajaya 8, Sabah 64, Sarawak 46, Selangor ~209, Terengganu 17 (the figures are match counts divided by two). Older press: 730+ (2022) https://www.malaymail.com/news/money/2022/05/01/brewed-for-survival-and-innovation-tealive-survived-lockdown-and-moves-forw/2056599
- **ATP:** no spider (no `tealive*` file in `locations/spiders`, checked against the repo tree).
- **Wikidata / OSM:** Q95722097 (https://www.wikidata.org/wiki/Q95722097); 261 OSM features in MY.
- **Costs on a franchise page:** none (no official franchise page). The RM400k–RM650k figure above is from the support article only.
- **Recommended source:** locator HTML plus geocoding; OSM covers about a third, so use it as a cross-check, not the base. **Risk:** low (robots allow, plain HTML). The page layout is a new Next.js build, so expect selectors to change.

## 2. Mixue

- **Official site:** http://www.mixuemalaysia.com/ . Over `https` the certificate does not match (curl: `SEC_E_WRONG_PRINCIPAL`), so use `http`. The site's own notice says the only official sites are `www.mixuemalaysia.com` and `my.snowking.cn`, and warns about fake franchise sites.
- **Franchise page:** http://www.mixuemalaysia.com/cooperation . "Eight steps to open a profitable MIXUE store": cooperation consultation (hotline / WhatsApp), brand briefing session, personal joining application, and so on. Licensing hotline 03-9767 1008. **No costs shown.**
- **Model:** `unit_franchise`; `accepting_franchisees: yes`. Corroboration: company release says 300+ local store owners, 93.19% Malaysian (Feb 2026): https://www.thestar.com.my/aseanplus/aseanplus-news/2026/09/09/from-scaling-up-to-qualitydriven-growth-mixue-reinforces-longterm-development-through-safety-and-quality . A later press line says the focus is shifting from rapid expansion to quality, so new franchise intake may be slower; verify with a human.
- **Locator:** none found. The site menu is About Us / Business opportunity / Menu / Stores / Hiring, and "Stores" (http://www.mixuemalaysia.com/stores) is a "New Store Design" page, not a locator. The site is a Nuxt single-page app; no data API was called on the pages I opened. Treat as **app-only / no public locator**.
- **Outlet count:** "over 700" in Malaysia in 2025 per press (search summary of a Malaysiakini report, not opened; another source says the exact number is not disclosed). Not official.
- **ATP:** no spider.
- **Wikidata / OSM:** Q107406476 (global "Mixue Ice Cream & Tea"); 215 OSM features in MY, about 30% of the 700+ figure.
- **Recommended source:** OSM plus manual CSV. **Risk:** high for completeness (no official list); counts will undercount. Good test of the manual path as planned.

## 3. Marrybrown

- **Official site:** https://marrybrown.com/ (robots: `Disallow:` empty, https://marrybrown.com/robots.txt).
- **Franchise page:** https://marrybrown.com/corporate/franchise-opportunities/ . Franchise term 8 years; franchise fee RM150,000 per unit; royalty 4% of gross sales; advertising 3% of gross sales; start-up cost RM800,000 to RM1,000,000; shop-lot size 1,500 to 3,000 sq ft. Online application form (CAPTCHA). Six-step process from application to opening. Own financing required (https://marrybrown.com/faq/).
- **Model:** `unit_franchise`; `accepting_franchisees: yes`.
- **Locator:** https://marrybrown.com/location/ . WordPress custom post type `location`. A single GET of https://marrybrown.com/wp-json/wp/v2/location?per_page=1 returns header `X-WP-Total: 255`. The JSON has title, slug, state taxonomy and service tags, but the ACF fields are empty, so **no address or coordinates in the API**; those are only in the rendered page (Elementor loop, 261 loop items on the first page including non-outlet items). Filters: state and services (Drive Thru, Berbaloi Meals, Birthday Party...).
- **Outlet count:** 255 on the locator. Press: ~300 (Bernama, CEO quote, undated): https://www.bernama.com/en/news.php?id=2621659
- **ATP:** no spider.
- **Wikidata / OSM:** Q3380773 (https://www.wikidata.org/wiki/Q3380773); 131 OSM features in MY. A second item Q65436816 ("Marrybrown", no description) has 0 features.
- **Recommended source:** locator (REST for the list, page HTML for addresses) plus geocoding; OSM covers about half. **Risk:** low.

## 4. Secret Recipe

- **Official site:** https://www.secretrecipe.com.my/ (robots: `Allow` all, https://www.secretrecipe.com.my/robots.txt).
- **Franchise page:** **not found** on the official site. Guessed paths (`/franchise`, `/franchising`, `/business-opportunity`...) all redirect to the home page, and the home page only links "corporate sales". MATRADE lists Secret Recipe as a franchise brand: https://www.matrade.gov.my/en/source-from-malaysia/directories/malaysian-brands/franchise/secret-recipe . Franchise partners are also mentioned in the press (https://www.malaymail.com/news/money/2022/08/23/secret-recipe-to-expand-to-more-than-400-outlets-nationwide-in-two-years/24310). A blog quotes fee/capital figures; **not recorded here** (not official).
- **Model:** `unit_franchise` (inferred from MATRADE and press; not confirmed on an official page). `accepting_franchisees: unknown`.
- **Locator:** https://www.secretrecipe.com.my/restaurants-cafes (the old `/locations` URL redirects to it). The page calls a JSON endpoint: `GET https://www.secretrecipe.com.my/our-outlets/getOutletLocation?outlet_id=` returns `{"data":[...]}` with 422 records. Each has id, name, address, state, phone, opening hours, `lat`, `lng`, `country`, `is_active`. I made one GET to confirm. Records by `country`: Malaysia 365, Thailand 32, Bangladesh 17, Singapore 3, Brunei 3, Maldives 2. All 422 were `is_active=1`. The page contains reCAPTCHA and a Google Maps key for other features, but the endpoint answered without them.
- **Outlet count:** 365 in Malaysia. Press: 350th outlet Feb 2023 (https://nst.com.my/amp/lifestyle/jom/2023/02/880294/jom-eat-secret-recipe-opens-its-350th-outlet).
- **ATP:** no spider.
- **Wikidata / OSM:** Q7444079 (https://www.wikidata.org/wiki/Q7444079); 175 OSM features in MY.
- **Costs:** none on an official page.
- **Recommended source:** **locator JSON** (best of the batch, with coordinates). **Risk:** low; keep to one request per run, filter to `country == "Malaysia"`. The endpoint is undocumented and could change.

## 5. 7-Eleven Malaysia

- **Official site:** https://www.7eleven.com.my/ (robots allows `/wp-admin/admin-ajax.php`, https://www.7eleven.com.my/robots.txt).
- **Franchise page:** https://www.7eleven.com.my/franchise-franchis7e/ . An application form: requires being 21 or older and a Malaysian citizen; asks for available funds and the state you want. Other pages: store opportunities https://www.7eleven.com.my/store-opportunities/ . **No costs shown.**
- **Model:** `mixed` (company-operated plus franchise; the annual report says franchising opened to local entrepreneurs after 1,000 stores). `accepting_franchisees: yes`.
- **Locator:** https://www.7eleven.com.my/store-locator/ . The page is built with the WordPress **Agile Store Locator** plugin (`ASL_REMOTE` config, `admin-ajax.php`, a per-page nonce). Data comes from `admin-ajax.php?action=asl_load_stores...` with the nonce. **I did not confirm the response or count:** a bulk request for all stores was blocked by this session's permission check and I did not retry it. Format is therefore inferred from the plugin, not observed.
- **Outlet count:** over 2,700 (FY2024 annual report, https://www.7eleven.com.my/wp-content/uploads/2025/04/7-Eleven-Annual-Report-2025.pdf); 2,646 as of March 2025 per a press summary.
- **ATP:** none for Malaysia (spiders exist for AU, CA/US, DK, JP, MX, PH, SE, TH, TW only).
- **Wikidata / OSM:** Q259340 is the global 7-Eleven item; 1,639 OSM features in MY carry it, roughly 60% of the network.
- **Recommended source:** locator via the ASL endpoint (needs one page load for the nonce, then one call) with OSM as fallback. **Risk:** medium: it is a big dataset, the nonce expires, and the call pattern is the kind a WAF could rate-limit. Write the fetcher to be gentle.

## 6. FamilyMart (Malaysia)

- **Official site:** https://familymart.com.my/ (a minimal landing page titled "Welcome"; `robots.txt` returns 404).
- **Franchise page:** **not found.** Press: Malaysia is run by QL Resources through its unit Maxincome under a master franchise from FamilyMart Co (secondary, from search summaries; pages not opened): https://hype.my/familymart-popular-japanese-convenience-store-franchise-to-open-in-malaysia-this-year/ . I found no public programme for individuals.
- **Model:** `master_franchise_only`; `accepting_franchisees: no`. Show as a benchmark brand.
- **Locator / data:** `GET https://d1b9rei9wqfp7s.cloudfront.net/stores.json` returns a JSON array of **506** stores with `name`, `address`, `state`, `position {lat,lng}`, `operating_hour`, `temp_close_date`. This is the feed the ATP spider reads.
- **Outlet count:** 506. Press says about 500 as of Sept 2026 (https://www.thestar.com.my/starpicks/2026/11/07/familymart-marks-10th-anniversary-with-new-coffee-range-exclusive-nigo-collection).
- **ATP:** **yes**, `familymart_my` (https://github.com/alltheplaces/alltheplaces/blob/master/locations/spiders/familymart_my.py). Latest run 2026-12-05 returned 506 features and 0 errors (https://alltheplaces-data.openaddresses.io/runs/2026-12-05-13-32-33/stats/_results.json).
- **Wikidata / OSM:** Q11247682 (the item ATP uses; "Family Mart", the Japanese chain; Q1191685 is the company); 148 OSM features in MY.
- **Recommended source:** **ATP.** **Risk:** low. The CloudFront feed is not under the brand's domain, so it could move without notice.

## 7b. Q-Dees (replaces Kumon, checked 2026-12-11)

- **Official site:** https://www.q-dees.com/ (robots: only `/wp-admin/` disallowed, `admin-ajax.php` allowed; https://www.q-dees.com/robots.txt). Listed in the MFA directory: https://mfa.org.my/?p=485
- **Franchise page:** https://www.q-dees.com/franchise/ . "Q-dees Franchise Opportunity", 30+ years in early childhood education. It claims most franchisees recover their investment in 2–3 years (**a marketing claim; show it only as "brand claims"**). No fee, capital or royalty shown.
- **Model:** `unit_franchise`; `accepting_franchisees: yes`.
- **Locator:** https://www.q-dees.com/centre/ . WordPress custom post type `centre_list`. One GET to `https://www.q-dees.com/wp-json/wp/v2/centre_list?per_page=1` returned header `X-WP-Total: 261`. Each record has title (e.g. "Q-dees Tapah"), slug and a link to its centre page. The REST record has no address. The locator page contains at least one `"latitude"` value, so coordinates are likely in the page or centre pages; confirm when writing the fetcher.
- **Outlet count:** 261 on the API. The company's recruiting profile says almost 250 franchised centres.
- **ATP:** no spider.
- **Wikidata / OSM:** no brand item found; 11 OSM features match `name~"q-?dees"` (maps.mail.ru mirror).
- **Recommended source:** locator (REST list + centre pages, geocode if needed). **Risk:** low.

## 7. Kumon (Malaysia) — dropped 2026-12-11, kept for reference

- **Official site:** **not verified.** `kumon.com.my` timed out (curl and the in-app browser), also on `www.` and plain `http`. Possibly a network or geo block here.
- **Franchise page:** not found. Secondary source only (a 2019 Malaysian interview/press release): applicants email franchise_opportunity@kumon.com.my, receive an application form, then phone interview, briefing, orientation and training; the franchisee must be a Kumon instructor: https://malaysiaglobalbusinessforum.com/post/kumon-targets-20-new-centres-by-2020 . A figure of about RM70,000 from that source is **not recorded as a cost** (not official, 2019).
- **Model:** `unit_franchise` (instructor-franchisee). `accepting_franchisees: unknown`.
- **Locator:** not found; global centre finder not checked because the Malaysian site is unreachable.
- **Outlet count:** not found for the present. 200 centres in 2012 (https://www.pressreader.com/malaysia/the-star-malaysia/20120322/283536562704842); plan to open 20 more by 2020 (same 2019 source).
- **ATP:** only `kumon_jp.py`; no Malaysian spider.
- **Wikidata / OSM:** Q142054 (https://www.wikidata.org/wiki/Q142054); 11 OSM features in MY.
- **Recommended source:** manual CSV or OSM. **Risk:** high. **Swap:** replace with a reserve unless the official locator is confirmed from a normal connection.

## 8. Cleanpro

- **Official site:** https://www.cleanpro.asia/ (robots: `Disallow:` empty, https://www.cleanpro.asia/robots.txt). The `cleanpro.com.my` guess did not resolve.
- **Franchise page:** https://www.cleanpro.asia/own-a-cleanpro-franchise/ . Self-service laundry franchise (premium and affordable concepts), says it is a registered franchisor under KPDNHEP MyFEX2.0 and an MFA member; package includes equipment, detergents, marketing support, training and technical support. **No costs shown.** Related: https://www.cleanpro.asia/build-your-own-laundry-brand/
- **Model:** `unit_franchise`; `accepting_franchisees: yes`. Note the group also has non-franchise outlets and a "build your own brand" arm.
- **Locator:** https://www.cleanpro.asia/locate-outlets/ . Select a state and an outlet category (Express, Ibu Sayang); results load in batches of 10 with a "Load more" button. The page script calls `POST /wp-admin/admin-ajax.php` with `action=update_outlet_list` plus state/outlet/offset values and gets HTML fragments (name and address, **no coordinates**). I did not call it. (The WordPress REST API has no outlet type; `/wp-json/wp/v2/portfolio` is unrelated.)
- **Outlet count:** 300+ nationwide (an article from Jan 2026 about the LG partnership; counts only LG-equipped outlets). A sponsored RinggitPlus piece claims 500 franchise plus 2,000 non-franchise outlets across the region: https://ringgitplus.com/en/blog/sponsored/explore-new-business-opportunities-with-cleanpro-laundry-franchise.html (marketing claim, regional).
- **ATP:** no spider.
- **Wikidata / OSM:** no brand item found (a search for "Cleanpro" only returned an unrelated company). OSM figure is a name query: ~19.
- **Recommended source:** locator `admin-ajax` (paginated, politely) plus geocoding, with OSM as a cross-check. **Risk:** medium: HTML scraping with no coordinates, several outlet categories, and a regional brand.

## 9. Focus Point

- **Official site:** https://www.focus-point.com.my/ (a Magento online store; the `focuspoint.com.my` guess did not resolve).
- **Franchise page:** https://www.focus-point.com.my/franchise-opportunities/ . Franchise programme launched in 2002; "Investment ranges from RM300,000 to RM480,000", depending on concept (Focus Point, Whoosh, other), premises size and location, and stock and equipment; financing support available; a newer Focus Point SightSavers open-rack concept (frames RM48 to RM168) launched June 2023. Royalty and fee are not stated.
- **Model:** `mixed` (company-owned majority plus franchise outlets; the page says 60+ franchise outlets across Malaysia and Brunei, an older figure). `accepting_franchisees: yes`.
- **Locator:** https://www.focus-point.com.my/store-locator/ . A static list inside the page (region filter in the page), 209 "Google maps" links, each a `maps/search/<address>` URL. Includes sub-brands (Focus Point, Concept Store, Eyefont, and so on) and Brunei. **No coordinates.** The site `robots.txt` blocks only Magento system folders in the lines I read (the file was cut off in my check, so confirm `/store-locator` is not disallowed before building the fetcher).
- **Outlet count:** 207 outlets as of March 2026 per company release (search summary); 209 entries on the locator page (includes Brunei and sub-brands, so filter to Malaysia). Star: 200th outlet May 2025: https://www.thestar.com.my/news/nation/2025/05/10/focus-point-celebrates-grand-opening-of-200th-outlet-marking-a-milestone-ahead-of-36th-anniversary
- **ATP:** no spider.
- **Wikidata / OSM:** no brand item found; only the holding company Q139387693 ("Focus Point Holdings Berhad"), which is not a brand tag. OSM figure is a name query: ~19.
- **Recommended source:** locator HTML (one page) plus geocoding. **Risk:** low to medium (single page; brand has several banners to normalise).

## 10. Anytime Fitness (Malaysia)

- **Official site:** https://www.anytimefitness.my/ , which redirects to https://www.anytimefitness.com/en-my . A 2024 MFA press release names anytimefitness.my: https://www.mfa.org.my/?p=15788
- **Bot protection:** **every `anytimefitness.com` URL I requested (home, `/en-my/`, `locations.json`, `robots.txt`) returned an Imperva/Incapsula challenge stub (`/_Incapsula_Resource`) instead of content.** I did not attempt to get past it, so the franchise page, locator and robots could not be read.
- **Franchise page:** not read (blocked). Press says Inspire Brands Asia is the regional master franchisee, with corporate-managed clubs and franchise owners such as Simon Raadsma (Aman Cheras); FHR Alliance targets 25 clubs by 2029: https://www.freemalaysiatoday.com/category/leisure/2026/01/26/anytime-fitness-accelerates-growth-in-malaysia . A 2016 article said interested parties contact the franchise business manager (too old to rely on).
- **Model:** `mixed`; `accepting_franchisees: unknown` (needs a human to check; the page I could not read).
- **Locator:** official locator is the global club finder on `anytimefitness.com`, fed by https://www.anytimefitness.com/wp-content/uploads/locations.json (the URL the ATP spider uses; blocked for my client). Not confirmed by me.
- **Outlet count:** 100th Malaysian club in Jan 2026 (same FMT article). Not counted from the data.
- **ATP:** **yes**, `anytime_fitness` (https://github.com/alltheplaces/alltheplaces/blob/master/locations/spiders/anytime_fitness.py). It is one global spider, with `country` per record, so filter to `MY`. Latest run 2026-12-05 returned 4,419 features worldwide with 0 errors; I did not download the 3 GB output to count the MY records. There is also `anytime_fitness_jp`, which is Japan only.
- **Wikidata / OSM:** Q4778364 (https://www.wikidata.org/wiki/Q4778364); 22 OSM features in MY.
- **Recommended source:** **ATP** (not our own fetcher, because of the bot protection). **Risk:** high for our own fetching, low through ATP.

---

## Not verified / left open

- Whether the Tealive franchise intake is still open, and Mixue's current appetite for new franchisees (press says expansion is slowing).
- Kumon: dropped and replaced by Q-Dees. It could be re-checked later from a normal connection.
- Anytime Fitness: franchise page, locator, robots.txt (all behind Imperva).
- 7-Eleven locator response and count (not requested).
- Cleanpro locator count (batch endpoint not called).
- Secret Recipe, FamilyMart: no official franchise page found; models are inferred from MATRADE and press.
- Costs are only recorded for Marrybrown and Focus Point (official franchise pages) and, flagged as a support article, Tealive.

---

# Brand verification, batch 2 (#45)

Checked 2026-12-16. Triage run: `pipeline triage data/candidates.yaml`. Every locator below was fetched live at one request per second per host and parsed by a fetcher in `pipeline/src/franchise_pipeline/fetchers/`. Counts are what the fetcher returned on 2026-12-16, not independent totals.

## Summary

| # | Brand | Model | Source | Outlets fetched | Risk |
|---|---|---|---|---|---|
| 1 | OldTown White Coffee | unit_franchise | `locator:oldtown` | 93 | low |
| 2 | Boost Juice | mixed (master franchise) | `locator:boost_juice` | 170 | medium |
| 3 | SugarBun | mixed | `locator:sugarbun` | 90 | low |
| 4 | Subway | master_franchise_only | `locator:subway` | 419 | low |
| 5 | Big Apple Donuts & Coffee | mixed | `locator:big_apple` | 103 | low |
| 6 | Bonia | mixed | `locator:bonia` | 30 | medium |
| 7 | dobiQueen | unit_franchise | `locator:dobiqueen` | 99 | medium |
| 8 | Curves | unit_franchise | `locator:curves` | 8 | low |
| 9 | Eye Level | unit_franchise | `locator:eye_level` | 98 | low |
| 10 | Domino's Pizza (replaces Chatime) | master_franchise_only | `osm:Q839466` | 192 | medium |

## Findings that change the plan

- **Chatime dropped.** `chatime.com.my` does not resolve (DNS failure), OSM has 13 outlets, and press reports Loob rebranded its Malaysian Chatime outlets to Tealive in 2017. Replaced by Domino's.
- **Boost Juice lists delivery-only entries.** 131 of the 170 open entries have a DELIVERY-only type. They stay in for now and need a decision before launch (a delivery kitchen is not a place to visit).
- **Subway Peninsular Malaysia is a master franchise** held by Pegacorn Sdn Bhd since May 2022, so a would-be franchisee does not buy from the brand directly: https://newsroom.subway.com/2022-05-10-Subway-Announces-Master-Franchise-Agreement-in-Peninsular-Malaysia-to-Drive-Local-and-International-Growth . Whether sub-franchising is open is not published. `accepting_franchisees: unknown`.
- **Bonia's locator and Eye Level's centre list contain personal data** (manager names, phones, emails). The fetchers never read those fields and the tests check it. Raw captures stay in the git-ignored `data/raw/`.
- **Big Apple's robots.txt sets `Crawl-delay: 10`.** The fetcher makes one request per run.
- **dobiQueen needs about 100 requests per run** (an index plus one page per outlet), about 2 minutes at the polite rate.
- **No coordinates** from OldTown, SugarBun, Big Apple and Boost Juice's 1 listing without `latLong`; the geocoder fills them in.

## 1. OldTown White Coffee

- **Official site:** https://www.oldtown.com.my/ . Franchise page: https://www.oldtown.com.my/franchise-opportunity/ (enquiry form; no costs shown).
- **Model:** `unit_franchise`, `accepting_franchisees: yes`.
- **Locator:** https://www.oldtownmy.com/store-locator/ , cards with name and address (no coordinates). First request once returned a Sucuri 502 page; a retry returned 200. 93 outlets.
- **ATP:** no Malaysian spider. **Wikidata / OSM:** Q7085308; 89 OSM features.

## 2. Boost Juice

- **Official site:** https://www.boostjuicebars.com.my/ . No franchise page found; Boost Juice uses master franchises worldwide: https://www.global-franchise.com/master-franchises/boost-juice-bars-2 . The Malaysian master franchise was bought in 2009 by Dr Soraya Ismail and Nick Tiernan (EY profile found via search, current owner not confirmed).
- **Model:** `mixed`, `accepting_franchisees: unknown`.
- **Locator:** https://restaurant.momos.io/boost-icb2b/locations , JSON in `__NEXT_DATA__`, 171 listed, 170 open (1 `CLOSED_TEMPORARILY`). See the delivery-only caveat above.
- **ATP:** none. **Wikidata / OSM:** none found; 3 OSM features.

## 3. SugarBun

- **Official site:** https://sugarbun.com/ . Franchise page: https://sugarbun.com/franchise.html (opportunity for South East Asia and Australia; no costs shown).
- **Model:** `mixed`, `accepting_franchisees: yes`.
- **Locator:** static pages `find-us`, `find-us-btu`, `find-us-myy`, `find-us-sbh`, `find-us-sbw`, `find-us-wm` under https://sugarbun.com/ . Brunei and Pezzo pages skipped. 90 outlets, no coordinates.
- **ATP:** none. **Wikidata / OSM:** no Wikidata item verified; 0 OSM features.

## 4. Subway

- **Official site:** https://www.subway.com.my/ . Master franchise note above.
- **Locator:** https://www.subway.com.my/find-a-subway , Joomla FocalPoint `markerData` JSON with coordinates. 419 outlets.
- **ATP:** no Malaysian spider checked. **Wikidata / OSM:** Q244457; 177 OSM features.

## 5. Big Apple Donuts & Coffee

- **Official site:** https://www.bigappledonuts.com/ . Franchise page: https://www.bigappledonuts.com/franchise/ (business plan and application steps; no costs shown).
- **Model:** `mixed`, `accepting_franchisees: yes`.
- **Locator:** https://www.bigappledonuts.com/stores/malaysia/ , store cards, no coordinates. 103 outlets.
- **ATP / Wikidata / OSM:** none found.

## 6. Bonia

- **Official site:** https://www.bonia.com.my/ . No official franchise page found. A 2017 third-party blog quotes figures that are **not recorded**.
- **Model:** `mixed`, `accepting_franchisees: unknown`.
- **Locator:** Stockist feed `https://stockist.co/api/v1/map_93g8xxpq/locations/all`, 84 entries, 30 in Malaysia (the rest are other countries and are dropped). Includes department-store counters.
- **ATP:** none. **Wikidata:** the top search hit is a plant genus, so no item is recorded.

## 7. dobiQueen

- **Official site:** https://www.dobiqueen.my/ . Franchise page: https://dobiqueen.my/franchise-opportunity . Quoted on the page: "investment annually with an investment as low as RM 380,000*" (the asterisk's footnote was not captured, so the figure is recorded as a minimum with its quote). Also advertises a buy-back guarantee.
- **Model:** `unit_franchise`, `accepting_franchisees: yes`.
- **Locator:** https://www.dobiqueen.my/stores (99 outlet links) plus one page per outlet with address and a Waze link carrying coordinates. 99 outlets.
- **ATP / Wikidata / OSM:** none found.

## 8. Curves

- **Official site:** https://curves.com.my/ . Franchise page: https://curves.com.my/franchise/ (no costs shown).
- **Model:** `unit_franchise`, `accepting_franchisees: yes`.
- **Locator:** https://curves.com.my/locations/ , 8 clubs (7 with coordinates from the Waze link). The HQ block is skipped.
- **ATP:** no Malaysian spider. **Wikidata:** the top search hit is a video game, so none is recorded.

## 9. Eye Level

- **Official site:** https://www.myeyelevel.com/Malaysia/index.do (robots.txt disallows only `/ELADMIN*/`). Franchise site: https://my.eyelevelfranchise.com/ (no costs found).
- **Model:** `unit_franchise`, `accepting_franchisees: yes`.
- **Locator:** https://www.myeyelevel.com/Malaysia/find-a-center.do . The page's own script posts to `/Malaysia/getCenterList.do` and gets every Malaysian centre as JSON, with coordinates. 98 centres. The response also holds a teacher's name, phone and email, which the fetcher never reads.
- **ATP / Wikidata / OSM:** none checked.

## 10. Domino's Pizza (replaces Chatime)

- **Official site:** https://www.dominos.com.my/ . Press says the Malaysian master franchise is held by Dommal Food Services and was acquired by DPE in 2022; a January 2026 report says it is opening to new franchise opportunities: https://www.dailyexpress.com.my/news/273526/domino-s-pizza-opens-doors-to-new-franchise-opportunities/ . Not confirmed on an official page, so `accepting_franchisees: unknown`.
- **Source:** OSM through Wikidata Q839466, 192 outlets (press says 270+ stores, so OSM is probably incomplete; revisit with a locator if the gap matters). **ATP:** not checked.

## Not verified / left open (batch 2)

- Chatime's current status beyond the 2017 rebrand reports.
- Costs: only dobiQueen's is recorded.
- Boost Juice operator and franchise intake; Bonia franchise intake; Domino's current intake.
- ATP spiders for Subway, Eye Level and Domino's.

---

# Brand verification, batch 3 (#46)

Checked 2026-12-16. The 10 brands were a mixed pick; three were then replaced (below). Triage run: `pipeline triage` on the 10 original picks. Counts are what each fetch returned on 2026-12-16, not independent totals.

## Summary

| Brand | Model | Source | Outlets fetched | Coverage |
|---|---|---|---|---|
| Gloria Jean's Coffees | unit_franchise | `osm:Q2666365` | 13 | partial (44 reported in 2023) |
| PappaRich | mixed | `osm:Q95721282` | 18 | partial |
| Baskin-Robbins | mixed | `osm:Q584601` | 67 | probably partial |
| Coolblog | mixed | `locator:coolblog` | 188 | full list |
| I Love Yoo! | unit_franchise | `locator:i_love_yoo` | 68 | full list (Malaysia) |
| Vincci | company_owned | `locator:vincci` | 27 | Vincci-named stores only |
| Ms. Read | mixed | `locator:ms_read` | 12 | full list, no street addresses |
| AsterSpring | mixed | `locator:asterspring` | 32 | full list |
| Cambridge English For Life | unit_franchise | `locator:cambridge_english` | 66 | full list |
| Mail Boxes Etc | unit_franchise | `locator:mail_boxes_etc` | 134 | full list |

## Replaced picks

- **Kenny Rogers Roasters** → I Love Yoo!. `krr.com.my` answers with a Cloudflare challenge (not bypassed); OSM has only 6 outlets.
- **Smart Reader** → Cambridge English For Life. The centre list loads from `/wp-admin/admin-ajax.php`, and https://smartreader.edu.my/robots.txt disallows `/wp-admin/`. The endpoint was requested once before the rule was read; the copy was deleted and nothing uses it. No OSM data.
- **Yamaha Music School** → Ms. Read. The school finder is Yamaha's dealer locator with a 10 s crawl delay, and its request parameters were not worked out; OSM has none. Worth another look later.

## Why three brands come from OSM

- **Gloria Jean's:** `gloriajeanscoffees.com.my` redirects to the Australian site; no Malaysian locator found. A January 2023 report says 44 outlets, run by Pernas subsidiary Wonderful Lifestyle: https://www.mfa.org.my/?p=13330
- **PappaRich:** the Malaysian site does not resolve. New owner since 2023, who has spoken of franchising again: https://www.mfa.org.my/?p=15381
- **Baskin-Robbins:** the site's outlet data comes from `/api/`, which https://www.baskinrobbins.com.my/robots.txt disallows.

The site should mark these three as possibly incomplete (not built yet).

## Franchise facts

- **Coolblog:** https://www.coolblog.com.my/franchise/ quotes "Start-up Cost Start from RM130,000", "Franchise Fee RM30,000 per unit", a 5-year term and a royalty of RM1,383 per month (a flat sum, so no `royalty_pct`). Stores page embeds all outlets with coordinates.
- **I Love Yoo!:** https://www.iloveyoo.com.my/franchise quotes a franchise fee of RM50,000 for the first 5-year term (RM25,000 for the second), royalty 4% plus 1% A&P. Outlets are listed on regional pages; closed ones are left in HTML comments and skipped.
- **Ms. Read:** https://msreadshop.com/pages/franchise-opportunity invites franchisees. Addresses are unit and mall name only, so geocoding depends on the name fallback. Two of the 12 are department store counters.
- **Cambridge English For Life:** https://cambridgeforlife.org/franchise ; centres at https://cambridgeforlife.org/centres with coordinates.
- **Mail Boxes Etc:** franchise sign-up at http://www.mbe.com.my/franchise_signup ; paginated search at https://www.mbe.com.my/advance_search?state= (no coordinates).
- **AsterSpring:** https://asterspring.com/pages/store-locator , coordinates included, Malaysia entries only. No franchise page found.
- **Vincci:** https://corporate.padini.com/about-us/our-stores/ ; only Vincci and Vincci Accessories cards in Malaysian states. Vincci is also sold inside Padini Concept Stores, which are not counted. No franchise page found; `company_owned` is **inferred**, not confirmed.
- **AsterSpring, Baskin-Robbins, PappaRich, Gloria Jean's models** are inferred and `accepting_franchisees: unknown`.

---

# Brand verification, batch 4 (#47)

Checked 2026-12-16. MyeongDong Topokki and DABOBA were picked too but had no usable source; Dave's Deli and LaundryBar replaced them. Sources were found by checking each site's robots.txt and pages directly, not with `pipeline triage`. Counts are what each fetch returned on 2026-12-16, not independent totals.

## Summary

| Brand | Model | Source | Outlets fetched | Coverage |
|---|---|---|---|---|
| Celmonze | unit_franchise | `locator:celmonze` | 45 | full list (Malaysia), with coordinates |
| Daily Fresh | unit_franchise | `locator:daily_fresh` | 68 | the site's list |
| Nelson's | unit_franchise | `locator:nelsons` | 15 | partial |
| Ayam Penyet AP | unit_franchise | `locator:ayam_penyet_ap` | 16 | partial (the page claims 45+, including abroad) |
| Kyros Kebab | unit_franchise | `locator:kyros_kebab` | 4 | the site's list |
| US Pizza | unit_franchise | `locator:us_pizza` | 71 | full list |
| Natural Health Farm | mixed | `locator:natural_health_farm` | 30 | NHF-named outlets only |
| The Manhattan Fish Market | unit_franchise | `locator:manhattan_fish_market` | 9 | the site's list, mall names only |
| Dave's Deli | unit_franchise | `locator:daves_deli` | 5 | full list, closed outlets and head office skipped |
| LaundryBar | unit_franchise | `locator:laundrybar` | 568 | the site's list (it claims 850, including abroad) |

Only Celmonze publishes coordinates. The other nine depend on geocoding, which has not been run for them.

## Franchise facts

No fee or capital figures were found on any of these sites' own pages.

- **Celmonze:** franchise programme at https://celmonzesignatureaesthetic.com/be-a-salon-owner/ ; outlets at https://celmonzesignatureaesthetic.com/outlet/ .
- **Daily Fresh:** kiosks at https://dailyfresh.com.my/ . No franchise page found; `unit_franchise` is **inferred** from third-party franchise lists, `accepting_franchisees: unknown`.
- **Nelson's:** https://nelsons.com.my/index.php/contact-us/ lists stores and a franchise e-mail address. A few listed names have no address and are skipped.
- **Ayam Penyet AP:** application form at http://www.ayampenyet-ap.com/franchise/ ; outlets on the home page. Phone numbers are cut.
- **Kyros Kebab:** the home page describes a franchising programme and lists the outlets.
- **US Pizza:** https://uspizza.my/franchising/ ; list at https://uspizza.my/store-location/ .
- **Dave's Deli:** https://www.davesdeli.com.my/franchise ; outlets at https://www.davesdeli.com.my/location .
- **LaundryBar:** https://laundrybar.com.my/laundrybar-franchise-opportunity/ ; outlets from `https://laundrybar.com.my/wp-json/wp/v2/location`, which also carries phone fields that are never read.
- **Natural Health Farm:** https://nhf.com.my/eng/locate-us/ also lists independent shops that stock NHF products; those are excluded. No franchise page found; model is **inferred**, `accepting_franchisees: unknown`.
- **The Manhattan Fish Market:** https://www.manhattanfishmarket.com/malaysia/franchise-requirements/ . The address search uses `/wp-admin/`, which robots.txt disallows, so the store records are read from the WordPress REST API, which has no street address.

## Not verified / left open (batch 4)

- **Senheng:** considered as a replacement, but its site has no franchise page and only an old franchise programme was found.
- **LaundryBar geocoding:** 25 of its addresses have no postcode, and 568 new addresses will make the next geocoding run much longer (at most one lookup a second).
- **MyeongDong Topokki, DABOBA:** neither site lists outlets, neither has a Wikidata item (so the OSM fetcher cannot query them), and the Overpass servers were too busy to count them by name.
- **CHATTO:** `chatto.com.my` disallows all crawling.
- **SHINS:** the store locator loads by script; its data source was not worked out.
- Models and outlet counts were not cross-checked against third-party sources.


# Brand verification, batch 5 (#48)

Checked 2026-12-18. Nine brands, not ten: most of the old shortlist could not be used (below), so this batch is the four benchmarks from All the Places (ATP) plus the five brands that had a usable franchise story and outlet list. Sites were checked directly (robots.txt, then pages), not with `pipeline triage`. Counts are from a live fetch on 2026-12-18.

## Summary

| Brand | Model | Source | Outlets fetched | Coverage |
|---|---|---|---|---|
| KFC (benchmark) | master_franchise_only | `atp:kfc_my` | 759 | ATP run |
| McDonald's (benchmark) | mixed | `atp:mcdonalds_my` | 738 | ATP run |
| Pizza Hut (benchmark) | master_franchise_only | `atp:pizza_hut_my` | 457 | ATP run |
| Burger King (benchmark) | master_franchise_only | `atp:burger_king_my` | 184 | ATP run |
| Wash Studio | unit_franchise | `locator:wash_studio` | 45 | the site's list, with coordinates |
| Texas Chicken (benchmark) | master_franchise_only | `locator:texas_chicken` | 112 | the site's list |
| Nando's (benchmark) | master_franchise_only | `atp:nandos_my` | 82 | ATP run |
| Tyreplus | unit_franchise | `atp:tyreplus_my` | 135 | ATP run |
| Mister Minit | unit_franchise | `atp:mister_minit_asia_pacific` (country MY) | 18 | ATP run |

KFC, McDonald's, Pizza Hut, Burger King, Nando's and Tyreplus come with coordinates; Wash Studio does too. Texas Chicken has none, so its 112 addresses wait for geocoding, which has not been run. Wikidata ids were looked up through the Wikidata API, not typed from memory.

## Franchise facts

All four benchmark chains and Nando's and Texas Chicken are kept as competition on the map, so `accepting_franchisees` is `unknown` for them rather than "no": no franchisor page saying so was found.

- **KFC, Pizza Hut:** run in Malaysia by QSR Brands (controlled by Johor Corporation) under a master franchise: https://www.wattagnet.com/top-poultry-companies/company/qsr-brands-m-holdings-sdn-bhd , https://qsrbrands.com/restaurants/ . A takeover of QSR Brands is reported in late 2026; no ownership change is recorded here.
- **McDonald's:** a developmental licensee (Lionhorn) has run Malaysia since 2016: https://www.nst.com.my/amp/business/nation/2016/12/193962/mcdonalds-announces-new-developmental-licensee-msia-singapore . mcdonalds.com.my also hosts a franchise booklet (https://mcdonalds.com.my/others/10621_Franchise_Booklet_Rivision_01.pdf , not read), so the model is `mixed`.
- **Burger King:** master franchisee Cosmo Restaurants (reported 2012-2015; later ownership not confirmed): https://www.mfa.org.my/?p=2441 .
- **Texas Chicken:** Envictus holds the master franchise (renewed 2022): https://thesun.my/business/envictus-secures-renewal-of-texas-chicken-malaysia-franchise-rights-xa9266303/ . The page robots.txt allows `/locations`.
- **Nando's:** Nando's Chickenland Malaysia holds the master franchise (a trade-press profile): https://www.foodbeverage-outlook.com/restaurants-outlets/nandos-malaysia-the-thrill-of-the-grill .
- **Wash Studio:** franchise page https://www.washstudiolaundry.com.my/laundry-franchise/ ; stores from https://www.washstudiolaundry.com.my/store-locators/ . The WP Store Locator records only carry the owner's business name (often a person), so each store's own page is read for address and coordinates and the outlet is named by place; 45 page requests per run.
- **Tyreplus:** Michelin's franchise network, introduced to Malaysia in 2009: https://paultan.org/2014/07/08/michelin-tyreplus/ . Michelin reported 54 outlets in 2019; ATP lists 135 Malaysian rows, probably including independent dealers, so the count is not checked.
- **Mister Minit:** franchise terms found only for Singapore and Australia; Malaysia is the 18 rows ATP lists for it. The model is **inferred**.

## Not verified / left open (batch 5)

The old shortlist is mostly used up. These could not be added:

- **Each-A-Cup, Hot & Roll, Clara International, Mr.Clean, Metro Driving Academy, Pingu's English:** no official site found (guessed domains do not resolve; Pingu's English times out). Nothing here has a franchise page or outlet list.
- **Hai-O:** the site now redirects to Beshom, a direct-selling company; no franchise route found.
- **Bright Kids:** `brightkids.com.my` is a book shop, not the school.
- **Gintell:** the store locator page only shows a login form.
- **Tutti Frutti:** the home page loads its outlets through `/wp-admin/admin-ajax.php`, which was not requested.
- **Yamaha Music School, Smart Reader, Kenny Rogers Roasters, Gloria Jean's:** see the batch 3 notes.
- **Senheng, Sausage Sizzle:** see batch 4 and `brand-candidates.md`; Sausage Sizzle's site was not found.
- **Mathnasium:** the Malaysian site fails its TLS certificate check.
- **ZUS, Luckin, Chagee, Starbucks, KK Mart, 99 Speedmart, myNEWS:** left in `candidates.yaml` as later benchmarks; not part of #48.
- Texas Chicken addresses are the site's lower-case text re-capitalised (so "Sg", "Ta'Zim") and some lack a street number.

