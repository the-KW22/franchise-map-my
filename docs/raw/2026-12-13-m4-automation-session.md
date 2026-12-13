---
type: raw-session
date: 2026-12-13
issues: [35, 36, 37]
pr: "#64"
ingested: true
---
# Raw session: Milestone 4, automation and operations (2026-12-13)

A raw record of one working session: what was asked, what was observed, what broke. It is not edited afterwards. The cleaned-up facts are copied into the wiki notes listed under "Ingested into".

## Request
Look into Milestone 4 and go through the project, then complete all three M4 issues (#35 weekly workflow, #36 deploy hook and "last updated", #37 local-run guide), commit them as one PR closing all three, merge it, and move the board cards to Done.

## Observations
- **State at the start:** M0 to M3 closed; M4 had three open issues in Backlog. The pipeline already exited 1 when a brand failed or was skipped, rendered a text report, and stored `--trigger`. `/meta` already returned the last success or partial run with `finishedAt`. `getMeta` existed in `web/src/lib/api.ts` but nothing called it.
- **Gap 1:** the site had no "last updated" date at all, so #36's second criterion was new UI work.
- **Gap 2:** the map is a client-side app that fetches outlets by bounding box, so a Vercel rebuild changes no data. The date therefore has to come from `/meta` at runtime; the rebuild only starts to matter with the static brand and area pages of M5 and M6.
- **Gap 3:** a partial run exits 1. The criterion says the hook runs only when the run "succeeded", read strictly as status `success`.
- **Gap 4:** the pipeline writes to Neon, not git, so it is not repository activity. GitHub disables scheduled workflows after 60 days without commits; the tech-stack note had assumed a weekly data commit would prevent that.
- **Raw responses:** locator responses can contain phone numbers, and artifacts on a public repo are downloadable, so a "keep raw files on failure" upload was written and then removed before the PR.
- **Repo naming:** `gh api repos/the-KW22/franchise-map/milestones` returned 404 because the repo is `franchise-map-my`; `gh issue` and `gh project` worked from the local checkout.
- **Board:** the three cards were still in Backlog after the merge (no automation moved them); set to Done with `gh project item-edit` using the Status field and option ids from `gh project field-list`.
- **PR:** #64 opened against `main`, squash-merged after all six checks passed (api, pipeline, web, detect, Vercel, Vercel Preview Comments). The only review comment was the Vercel bot's "Ready" preview note. Repository auto-merge is not enabled.
- **Tests at the end:** pipeline 49, web 72, ruff and eslint clean, `next build` fine.

## What was built
- `.github/workflows/pipeline.yml`: cron `0 19 * * 0`, manual dispatch with `brands` and `deploy`, concurrency group, 90-minute timeout, inputs passed through `env`, report written to `$GITHUB_STEP_SUMMARY`.
- `pipeline/src/franchise_pipeline/deploy_hook.py`, `run --deploy` and `--summary-file` in `cli.py`, `VERCEL_DEPLOY_HOOK_URL` in `config.py`, and `tests/test_deploy_hook.py` (7 tests).
- `web`: `formatUpdated` and a "Data updated" span in `Attribution.tsx`, a `getMeta` call in `MapPage.tsx`, a `dataUpdated` prop through `MapView.tsx`, plus 3 tests.
- `pipeline/README.md`: Actions setup, secrets, and the blocked-brands guide. `docs/adr/0009-weekly-run-and-deploy-hook.md`.

## Mistakes and fixes during the session
- Ruff rule B008 rejected an inline `typer.Option(...)` default for `--summary-file`; moved to a module-level `SummaryOpt`.
- `set_monitor` was first called without the PR `url`; it needs the URL when `auto_fix` is set.
- The first `wrap_up` offered a "commit" action the app did not list at that moment; the call was repeated without it.
- ADR-0008 and `docs/raw/` were untracked but already linked from `Home.md` and the dev log, so they went into the same PR to avoid broken links. Two unrelated edits (`brand-verification.md`, `data-sourcing.md`) were deliberately left out and are still uncommitted.
- Git warned about CRLF to LF conversion on every touched file; `.gitattributes` handles it, no action taken.

## Open at the end
- **Not verified:** the workflow has never run on GitHub. It needs four repository secrets (`DATABASE_URL`, `DATABASE_USER`, `DATABASE_PASSWORD`, `VERCEL_DEPLOY_HOOK_URL`) and a Vercel deploy hook on `main`, then one manual run with one or two brands.
- Neon still holds the 4-brand sample data; the first real run replaces it and may trip the 70% rule for brands whose sample count was higher.
- Anytime Fitness (ATP) and 7-Eleven were flagged in [brand-verification](../brand-verification.md) as blocked or unconfirmed from cloud addresses; they may need the local-run route.
- Whether the 60-day schedule auto-disable needs a keep-alive is undecided.

## Decisions taken
See [ADR-0009](../adr/0009-weekly-run-and-deploy-hook.md).

## Ingested into
- [adr/0009-weekly-run-and-deploy-hook.md](../adr/0009-weekly-run-and-deploy-hook.md): hook only on `success`, date from `/meta`, no raw-response artifact, the 60-day caveat.
- [pipeline/README.md](../../pipeline/README.md): workflow, secrets and local-run guide.
- [log/2026-12-13.md](../log/2026-12-13.md): the day's note, including the open items.
- [Home.md](../Home.md): index entries for this raw session and ADR-0009.
