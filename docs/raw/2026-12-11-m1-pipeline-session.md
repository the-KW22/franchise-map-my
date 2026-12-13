---
type: raw-session
date: 2026-12-11
issues: [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]
pr: "#58"
ingested: true
---
# Raw session: Milestone 1, pipeline v1 (2026-12-11)

A raw record of one working session: what was asked, what was observed, what broke. It is not edited afterwards. The cleaned-up facts are copied into the wiki notes listed under "Ingested into".

## Request
Take over after Milestone 0 and build Milestone 1 (issues #8 to #21) to the end.

## Observations from live sources
Every request below was a single polite GET or POST (1 request/s per host, identifying User-Agent). Nothing was bypassed.

- **All the Places:** `runs/latest.json` points at `output.zip` (3.23 GB, run 2026-12-05). `Range: bytes=-N` was ignored and the server started streaming the whole file (about 1.6 GB downloaded before I stopped it and deleted it). Explicit `bytes=a-b` ranges return 206. Zip index plus one spider file is about 3 requests. `familymart_my.geojson`: 506 features, all `addr:country = MY`, `ref` is a hash. `anytime_fitness.geojson`: 4,419 features worldwide, 73 with `MY`; properties include `branch`, `phone` and `email` (ignored).
- **Secret Recipe:** a plain GET of `getOutletLocation?outlet_id=` returned `200` with an empty body. With `Accept: application/json` and `X-Requested-With: XMLHttpRequest` it returned 198 KB: 365 Malaysian rows with `lat`/`lng`, all with phone numbers (ignored).
- **Marrybrown:** REST `wp/v2/location` (255, 85 pages of 3; `per_page=100` is 3 pages) has titles and links only. Individual outlet pages carry no address. The `/location/` listing page (2 MB) has Elementor loop items with class `e-loop-item-<post id>`, an `h2` name and a `p` address, which join to the REST ids.
- **Tealive:** `/outlets/` links to 16 state pages (`johor`, `kedah`, ..., `kuala-lumpur`, `penang`, ...). Each outlet is a `li` with an `h3 > a[href=/outlets/<state>/<slug>/]` and a following `p` address. Class names are hashed (`wOeN3G_item`), so the parser uses structure. 745 outlets, no coordinates.
- **Q-dees:** REST `centre_list` 261. Each centre page has JSON-LD (`Preschool`/`LocalBusiness`) with `geo.latitude/longitude` (with stray spaces) and `address.streetAddress`; it also lists phones and emails (ignored). So Q-dees needs no geocoding but costs 261 page requests.
- **Focus Point:** one page, `div.state-locator` blocks with `.state-title` and `div.item-store` (`.store-name`, first `p` is the address). `robots.txt` has no rule for `/store-locator`. 233 items before dedupe, 209 unique, Brunei excluded.
- **Cleanpro:** `locate-outlets` page has `#state-dropdown` (13 states). `POST admin-ajax.php` with `action=update_outlet_list&state=<slug>&outlet=all[&offset=<n>]` returns `{"success":true,"data":"<html cards>"}`. Pages until empty; 133 outlets in total (Selangor 56). Press says 300+, so the locator probably lists only some outlet types.
- **7-Eleven (spike #15):** the store-locator page embeds `ASL_REMOTE = {"nonce": ...}`. `GET admin-ajax.php?action=asl_load_stores&nonce=<n>&load_all=1&layout=1` returned 2.06 MB of JSON for 2,990 stores (2,983 Malaysia, 7 US), all with `lat`/`lng`. Response header says `text/html` although the body is JSON.
- **Mixue (OSM):** 215 elements via `brand:wikidata=Q107406476`.
- **Nominatim:** found a Kulim address; failed on a lot-prefixed Arau address and a made-up one.

## What was built
Everything in PR #58 (squash commit `971ec73`): `pipeline/` package, `data/brands.yaml`, 42 tests (fixtures with respx, merge against PostGIS in Docker), ADR-0005, README, dev log.

## Mistakes and fixes during the session
- uv could not cache across drives (`os error 17`): `UV_CACHE_DIR` set on D:.
- Central-directory struct slice was 2 bytes short; found by testing against the live archive, fixed.
- YAML `yes`/`no` parsed as booleans; quoted.
- 70% rule test failed because the test data was below 70% of the previous run: a test bug, not a code bug.
- Focus Point rows were duplicated across state blocks; deduplicated in the fetcher.
- First geocoder design fell back to town level; rejected because the 30 m dedupe would merge neighbouring outlets at the same pin. Fallback now only drops the lot/unit prefix.

## Decisions taken
See [ADR-0005](../adr/0005-pipeline-design-choices.md).

## Ingested into
- [brand-verification.md](../brand-verification.md#live-fetch-check-2026-12-11): counts and corrected facts per brand.
- [data-sourcing.md](../data-sourcing.md#33-fields-we-keep-and-dont): how the fetchers behave and the geocoding fallback.
- [data-model.md](../data-model.md#how-the-pipeline-uses-these-tables): how the pipeline reads and writes each table.
- [Home.md](../Home.md): index entry for raw sessions.
