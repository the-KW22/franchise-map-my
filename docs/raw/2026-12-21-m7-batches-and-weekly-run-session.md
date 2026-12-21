---
type: raw-session
date: 2026-12-21
issues: [44, 45, 46, 47, 48, 72]
pr: "#76, #77, #78, #79, #80"
ingested: true
---
# Raw session: Milestone 7 brand batches and the failed weekly run (2026-12-16 to 2026-12-21)

A raw record of one working session: what was asked, what was observed, what broke. It is not edited afterwards. The cleaned-up facts are copied into the wiki notes listed under "Ingested into".

## Request
Read Milestone 7 and the repo, then work through its issues in order: #44 (triage script), #45 to #48 (brand batches 2 to 5, with KFC, McDonald's, Pizza Hut and Burger King as benchmarks in batch 5). Then "what's next?", then "check the weekly pipeline, I think it failed this morning", then run the failed brands locally, rebuild the site, and make the workflow tolerate blocked brands.

## Starting point
- Brand count 10 before batch 2; 49 after batch 5. Each issue was one branch and one squash-merged PR: #44 PR #76, #45 PR #77, #46 PR #78 (`7e11185`), #47 PR #79 (`32316e4`), #48 PR #80 (`484bf76`).
- The weekly workflow (`pipeline.yml`, cron `0 19 * * 0`, timeout 240 minutes) rebuilds the site only when every brand succeeded (ADR-0009).

## What was done
- **#44:** `pipeline triage` reads `candidates.yaml` and reports franchise and locator links, Wikidata, OSM counts and ATP spiders to a git-ignored CSV.
- **#45 to #47:** locator fetchers and `brands.yaml` entries, each brand checked and written up in [brand-verification.md](../brand-verification.md). Batch 4 added ten locator brands (831 outlets) and a `normalise.py` fix so "Jalan Brunei" is not read as an address in Brunei.
- **#48:** four ATP benchmarks (KFC 759, McDonald's 738, Pizza Hut 457, Burger King 184) plus Wash Studio (45), Texas Chicken (112), Nando's (82), Tyreplus (135) and Mister Minit (18): 2,532 outlets. Wash Studio is read from each store page's embedded WP Store Locator JSON and named by place, because the REST titles can be an owner's name. Texas Chicken has no coordinates, so its outlets are geocoded.
- **Weekly run of 2026-12-20** (run 50686902102, "Run 7", 61.7 minutes, partial): 40 brands, 7,217 outlets merged, site rebuild not triggered. Eight brands did nothing: Marrybrown and LaundryBar `JSONDecodeError`; Natural Health Farm `Network is unreachable`; Ayam Penyet AP, Kyros Kebab, US Pizza, Curves and I Love Yoo fetched 0 rows and were skipped by the 0-row rule. The run had checked out `32316e4`, so batch 5 was not in it.
- **Local run** of those 8 into production ("Run 8", 43.2 minutes, success): 963 outlets merged, none closed. LaundryBar 546, Marrybrown 225 (+7), US Pizza 70, I Love Yoo 68, Natural Health Farm 28, Ayam Penyet AP 14, Curves 8, Kyros Kebab 4.
- **Rebuild:** a manual workflow run on `7-eleven` with deploy on ("Run 9") fired the Vercel hook.
- **Workflow change** on branch `deploy-on-partial-run`: the hook now fires after a `success` or `partial` run; the job still exits 1. [ADR-0013](../adr/0013-deploy-after-partial-run.md) supersedes decision 2 of ADR-0009. Pushed, not yet a PR.

## Observations
- All 8 failing brands fetched normally from this PC the same day (264, 568, 28, 16, 4, 71, 8, 68 outlets), so the sites treat GitHub's servers differently. The log does not keep what the runner received, so the cause is unproven. Marrybrown is the one regression: it fetched 255 on 2026-12-14.
- The failed run cost nothing: failed and skipped brands keep their old rows, and no outlet is closed on a failed fetch.
- The local `.env` pointed at the Neon `dev` branch (migration 3, no `description` column), not `production` (migration 7, 40 brands, 7,435 outlets before the local run). The first local run died on the brands insert with `UndefinedColumn`, before loading any outlet.
- Dev and production have different database passwords; the dev one gave `password authentication failed` on production.

## Decisions taken
- Run blocked brands from the PC (the documented fallback) rather than work around the block; no bot protection was bypassed.
- Rebuild the site after a partial run, keep the job red ([ADR-0013](../adr/0013-deploy-after-partial-run.md)). An allow-list of expected failures was left for later.

## Mistakes and fixes during the session
- Earlier in Milestone 7: a stray 704 KB `bo.html` was left in the Git Bash install folder (the user was asked to delete it); one robots-disallowed `/wp-admin/admin-ajax.php` request was made before robots.txt was read (the copy was deleted); invented Wikidata IDs in batch 2 were removed before commit; a LaundryBar "Jalan Brunei" address was wrongly dropped (fixed in `normalise.py`); a Wash Studio title carried personal names (fixed by naming by place).
- The first local run used the dev database from `.env` and failed at once. Fixed by switching the `.env` host and password to production, after an explicit yes.
- The production connection string, with its password, was returned in a tool result and so sits in this session's transcript. Rotate it in Neon if the transcript is shared.
- A first connection test failed with `KeyError: 'DATABASE_URL'` because the shell had not loaded `.env`; the test was redone by reading the file directly.

## Verification
Batch 5: `ruff check` and `ruff format` clean, 92 tests passed with 15 `test_db.py` errors (no Docker locally), CI on PR #80 passed all six checks. Workflow change: ruff clean, 93 passed with the same 15 errors; two deploy tests were rewritten and one added. Production after the local run: the report shows 8 brands ok. The Vercel build itself was not checked, and the live site was not re-read for the new brands.

## Open at the end
- Open a PR for `deploy-on-partial-run` (no issue exists for it).
- The 8 blocked brands will probably fail on GitHub again; they need a local run after each weekly run until they get another source.
- `.env` now points at production; the old dev settings are in the session scratchpad as `env.dev.bak`.
- [#72](https://github.com/the-KW22/franchise-map-my/issues/72): Marrybrown 225 of 264 pinned.
- Next scheduled run includes batch 5 (49 brands, about 900 new addresses to geocode): check it against the 240-minute limit.
- Milestone 8 is next ([#49](https://github.com/the-KW22/franchise-map-my/issues/49) first).

## Ingested into
- [adr/0013-deploy-after-partial-run.md](../adr/0013-deploy-after-partial-run.md) and [adr/0009-weekly-run-and-deploy-hook.md](../adr/0009-weekly-run-and-deploy-hook.md): the new deploy rule.
- [log/2026-12-21.md](../log/2026-12-21.md): the day's record.
- [brand-verification.md](../brand-verification.md) and [log/2026-12-16.md](../log/2026-12-16.md), [log/2026-12-18.md](../log/2026-12-18.md): the batch notes (written during the batches).
- [Home.md](../Home.md): the dev log and raw session indexes.
