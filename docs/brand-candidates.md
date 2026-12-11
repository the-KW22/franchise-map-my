# Brand Candidates (draft v0.1)

> 2026-12-11 · Input for `pipeline/brands.yaml`. Rules: `data-sourcing.md` §2.
> **Status:** proposed shortlist of 50 + benchmark brands + reserves. Nothing below is verified against official franchisor pages yet. That is the next step.

## How this list was built
1. **Combined 4 Malaysian franchise lists** (about 150 unique brands): [onesearchpro.my](https://onesearchpro.my/franchise-business-malaysia/) (updated Oct 2026), [ifranchisemalaysia.com](https://ifranchisemalaysia.com/100-popular-franchises-in-malaysia.html) (undated, ~2023), [myweekendplan.asia](https://myweekendplan.asia/top-best-franchises-malaysia/) (2024), [news.mrclean.my](https://news.mrclean.my/best-franchise-malaysia/) (2022–24, self-published by a laundry franchisor). A brand listed on several pages scored higher.
2. **Added well-known chains** from news coverage: convenience stores, coffee chains, and Chinese brands (Mixue, Luckin, Chagee).
3. **Balanced categories** so it isn't F&B-heavy: education, beauty/health, laundry, fitness and services each get places.
4. **Excluded fee figures for now.** The lists contradict each other (e.g. Daily Fresh capital RM85k vs RM250k; Big Apple fee differs ~10×), and one page admits most franchisors no longer publish fees. Costs get collected later from official sources only (`data-sourcing.md` §4).

**Legend**
- **Open?** = does the brand sell unit franchises in Malaysia? `likely` (appears on franchise lists with terms) · `yes` (confirmed from an official source) · `no` (confirmed company-owned or master-franchise only) · `verify`
- **Outlets** = indicative Malaysian count from the lists or news (often old). The pipeline will produce the real number.
- **Source guess** = `ATP` (All the Places spider exists, count from its 2026-11-28 run) · `locator?` (brand site likely has a store locator, to check) · `OSM/manual?` (likely no usable locator)

---

## A. Proposed shortlist (50 franchise brands)

### F&B: beverages (8)
| # | Brand | Origin | Open? | Outlets | Source guess | Notes |
|---|---|---|---|---|---|---|
| 1 | Tealive | Local | likely | ~800 (Bernama, Oct 2026) | locator? | Biggest local beverage franchise. On all 4 lists |
| 2 | Mixue | China | likely | many (fast growth) | OSM/manual? | Official site `mixuemalaysia.com` says it is the **only** official franchise channel and warns about fake agents. Stores mostly listed in its app |
| 3 | Chatime | Taiwan | likely | 150+? | locator? | Master franchise (Loob historically, now other operator). Verify who franchises today |
| 4 | Each-A-Cup | Local/SG | likely | 100+ | locator? | Low-cost kiosk model |
| 5 | Boost Juice | Australia | likely | ~90 | locator? | |
| 6 | CHATTO | Local | likely | 30+ | locator? | |
| 7 | DABOBA | Local | likely | 40+ | OSM/manual? | |
| 8 | Gloria Jean's Coffees | Australia | likely | 40+ | locator? | |

### F&B: restaurants & quick service (11)
| # | Brand | Origin | Open? | Outlets | Source guess | Notes |
|---|---|---|---|---|---|---|
| 9 | Marrybrown | Local | likely | 500+ (incl. overseas) | locator? | Mostly franchised (Wikipedia) |
| 10 | OldTown White Coffee | Local | likely | 200+ | locator? | On all 4 lists |
| 11 | Kenny Rogers Roasters | US/Local | likely | ~90 | locator? | |
| 12 | Subway | US | likely | 200+ | locator? (global locator) | |
| 13 | PappaRich | Local | likely | 80+ | locator? | |
| 14 | Ayam Penyet AP | Local | likely | 20–45 | locator? | |
| 15 | Kyros Kebab | Local | likely | 30+ | locator? | |
| 16 | Hot & Roll | Local | likely | 120+ | OSM/manual? | Kiosk model |
| 17 | MyeongDong Topokki | Korean concept, local | likely | 30+ | locator? | Offers outlet / cloud-kitchen / kiosk formats |
| 18 | Sugarbun | Local (Sarawak) | likely | ~90 | locator? | Strong in East Malaysia, good for regional coverage |
| 19 | I Love Yoo! | Local | likely | 70+ | locator? | |

### Bakery, dessert & snacks (6)
| # | Brand | Origin | Open? | Outlets | Source guess | Notes |
|---|---|---|---|---|---|---|
| 20 | Secret Recipe | Local | likely | 380+ | locator? | |
| 21 | Big Apple Donuts & Coffee | Local | likely | 80+ | locator? | Fee figures conflict wildly across lists |
| 22 | Daily Fresh | Local | likely | many kiosks | OSM/manual? | |
| 23 | Nelson's | Local | likely | ~80 | OSM/manual? | Very low entry cost, kiosk |
| 24 | COOLBLOG | Local | likely | 250+ | locator? | |
| 25 | Baskin Robbins | US | likely | 100+ | locator? | Master franchise. Verify unit sales |

### Convenience & retail (5)
| # | Brand | Origin | Open? | Outlets | Source guess | Notes |
|---|---|---|---|---|---|---|
| 26 | 7-Eleven Malaysia | US/Japan via local | likely | ~2,000+ | locator? | Lists show a franchise programme. Biggest single dataset |
| 27 | FamilyMart | Japan via QL Resources | verify | 506 | **ATP** (`familymart_my`) | Easy data. Franchise status unclear |
| 28 | Bonia | Local | likely | 100+ | locator? | Fashion |
| 29 | Vincci | Local | likely | 100+? | locator? | Fashion. Counts conflict |
| 30 | Ms. Read | Local | likely | ~18 | locator? | Fashion |

### Health, beauty & optical (6)
| # | Brand | Origin | Open? | Outlets | Source guess | Notes |
|---|---|---|---|---|---|---|
| 31 | Focus Point | Local | likely | ~200 | locator? | Optical |
| 32 | Clara International | Local | likely | 50+ | locator? | Beauty salon |
| 33 | SHINS | Local | likely | 40–50 | locator? | Beauty retail. One source says it isn't a franchise, so verify |
| 34 | Hai-O | Local | likely | 50+ | locator? | Health / traditional products |
| 35 | AsterSpring | Local | likely | 70+ | locator? | Skincare salon |
| 36 | Celmonze | Local | likely | 40+ | locator? | Skincare salon |

### Education & enrichment (7)
| # | Brand | Origin | Open? | Outlets | Source guess | Notes |
|---|---|---|---|---|---|---|
| 37 | Q-Dees | Local | **yes** | 261 | locator (WP REST) | Moved up from #38. Verified in batch 1 |
| 38 | Eye Level | Korea | likely | ? | locator? | Moved up from #43 |
| 39 | Yamaha Music School | Japan | likely | ? | locator? | |
| 40 | Bright Kids | Local | likely | 50+ | locator? | |
| 41 | Cambridge English For Life | Local | likely | ~60 | locator? | |
| 42 | Smart Reader | Local | likely | ? | locator? | |
| 43 | Pingu's English | Local | likely | ? | locator? | Reserve brought in when Kumon was dropped (2026-12-11) |

### Laundry & cleaning (3)
| # | Brand | Origin | Open? | Outlets | Source guess | Notes |
|---|---|---|---|---|---|---|
| 44 | Cleanpro | Local | likely | 400+ (MY + SEA) | locator? | Self-service laundry leader |
| 45 | dobiQueen | Local | likely | 60+ | locator? | |
| 46 | Mr.Clean | Local | likely | ? | locator? | Source list was its own blog |

### Fitness (2)
| # | Brand | Origin | Open? | Outlets | Source guess | Notes |
|---|---|---|---|---|---|---|
| 47 | Anytime Fitness | US | likely | 30+ | locator? (global finder) | |
| 48 | Curves | US | likely | ~9 | locator? | |

### Services & automotive (2)
| # | Brand | Origin | Open? | Outlets | Source guess | Notes |
|---|---|---|---|---|---|---|
| 49 | Mail Boxes Etc | US | likely | ? | locator? | Shipping/printing |
| 50 | Metro Driving Academy | Local | likely | ? | OSM/manual? | Driving school. No strong automotive franchise (car wash/tyre) found yet |

**Mix:** 25 F&B (50%) · 5 retail · 6 health/beauty · 7 education · 3 laundry · 2 fitness · 2 services. Origins: ~33 local, ~16 international, 1 Chinese (Mixue). The other big Chinese brands turned out **not** to sell franchises in Malaysia (see B).

---

## B. Benchmark brands (shown on the map, marked "not open to franchisees")
Not counted in the 50. These are useful because a would-be franchisee wants to see **all** competition nearby, and several are cheap to add through ATP.

| Brand | Origin | Why not open | Outlets | Source guess |
|---|---|---|---|---|
| ZUS Coffee | Local | Company-owned in Malaysia (own FAQ + Vulcan Post) | 700+ | locator? |
| Luckin Coffee | China | Master franchise held by Hextar (Global Aroma Sdn Bhd) | 120+ (Jul 2026) | OSM/manual? |
| Chagee | China | Company-operated | 100+ | OSM/manual? |
| Starbucks | US | Licensed to Berjaya | 400+? | locator? |
| KFC | US | Master franchise (QSR Brands). Lists show fees, so **verify** | 758 | **ATP** |
| McDonald's | US | Lists show fees, so **verify** whether units are sold | 738 | **ATP** |
| Pizza Hut | US | Master franchise. Verify | 457 | **ATP** |
| Burger King | US | Master franchise | 184 | **ATP** |
| KK Mart | Local | Company-run (listing on Bursa Dec 2026) | 1,106 | locator? |
| 99 Speedmart | Local | Company-run | 2,500+ | locator? |
| myNEWS | Local | Verify | 550+ | locator? |

---

## C. Reserves (swap in if a shortlisted brand fails verification or has no usable outlet data)
- **F&B:** Texas Chicken, A&W, Dave's Deli, Manhattan Fish Market, Hailam Kopitiam, SCR, US Pizza, Shell Out, Gindaco, Sushi Mentai, Vivo American Pizza, Sakae Sushi, Austin Chase Coffee, Tutti Frutti, Bangi Kopitiam, Burger Bakar Abang Burn, Domino's
- **Chinese F&B:** Bingxue, Cotti Coffee, Yi Fang (no Malaysian franchise info found yet)
- **Retail:** Senheng, Red Modani
- **Health & beauty:** MEIKO, Elianto, Tim Bodycare, Beaubelle, Natural Health Farm, Gintell
- **Education:** Kumon (dropped 2026-12-11: `kumon.com.my` unreachable; re-check later), Mathnasium, Direct English, Wynkids, Vital Years, Krista, Math Monkey, Mathnasium
- **Laundry:** Smart Wash, Laundrybar, City Coin Laundry
- **Automotive:** none confirmed. Candidates in directories (car wash / detailing / oil change) still need research.

---

## D. Verification plan: batches, not all 50 up front (decided 2026-12-11)

Checking all 50 by hand up front is slow and costly. Instead:

1. **Batch 1: 10 brands now.** They mix categories and source types, so the pipeline, API and map can be built end to end with them. Verified by a low-cost session; results go in `brand-verification.md`.
2. **Triage script later.** The first real pipeline code: `pipeline triage brands.yaml` fetches each brand's site, finds franchise and store-locator links, checks Wikidata, OSM counts and ATP coverage, and writes a CSV for a quick human review (about 1–2 min per brand, no AI cost).
3. **Remaining brands are verified as their fetchers get written.** You're on the locator page anyway, so the franchise check adds about a minute.
4. **Costs come last.** Public fee and capital figures are collected at milestone 4 (brand and compare pages), and only for brands with `accepting_franchisees: yes`.
5. **Launch size is flexible.** The site can launch with 20–30 brands and grow to 50.

### Batch 1 (10 brands)
| Brand | Category | Why it's in batch 1 |
|---|---|---|
| Tealive | Beverage | Largest local beverage franchise. Tests a big locator |
| Mixue | Beverage (China) | Tests the OSM/manual path (app-only stores) |
| Marrybrown | Quick service | Large local franchise, East and West Malaysia |
| Secret Recipe | Bakery/café | Large local franchise |
| 7-Eleven Malaysia | Convenience | Biggest dataset (~2,000+). Tests volume |
| FamilyMart | Convenience | Tests the **ATP** path (`familymart_my`) |
| Q-Dees | Education | Replaced Kumon (site unreachable, nothing verifiable). Largest local preschool franchise |
| Cleanpro | Laundry | Non-F&B, self-service model |
| Focus Point | Optical | Health/retail category |
| Anytime Fitness | Fitness | Non-F&B. Global club finder |

For each brand, record: official site, franchise page URL, `franchise_model`, `accepting_franchisees`, store-locator URL and how it loads data (JSON/GraphQL API / HTML / app only), approximate outlet count, OSM coverage, ATP spider, Wikidata ID, and notes. Each fact gets a source URL.

### Sources
- onesearchpro.my, Top 30+ franchises (updated 2026-10-20): https://onesearchpro.my/franchise-business-malaysia/
- ifranchisemalaysia.com, 100 popular franchises: https://ifranchisemalaysia.com/100-popular-franchises-in-malaysia.html
- myweekendplan.asia, Top 60 franchises: https://myweekendplan.asia/top-best-franchises-malaysia/
- news.mrclean.my, best franchises: https://news.mrclean.my/best-franchise-malaysia/
- Bernama, Tealive outlets / franchise registrations: https://www.bernama.com/en/general/news.php?id=2630465
- ZUS Coffee FAQ: https://zuscoffee.com/faq/ · Vulcan Post: https://vulcanpost.com/?p=847420
- Luckin master franchise (Hextar): https://technode.global/2024/11/29/malaysia-listed-hextar-industries-bags-chinese-luckin-coffees-malaysias-master-franchise/ · 120 outlets: https://newswav.com/article/luckin-coffee-passes-120-outlets-heads-south-A2607_wo6G14
- Chagee: https://en.wikipedia.org/wiki/Chagee
- Mixue official site: http://www.mixuemalaysia.com/cooperation
- KK Mart (1,106 stores, listing): https://theedgemalaysia.com/node/827429
- myNEWS: https://en.wikipedia.org/wiki/Mynews.com
- Marrybrown: https://en.wikipedia.org/wiki/Marrybrown
- All the Places latest run: https://data.alltheplaces.xyz/runs/latest.json
