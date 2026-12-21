---
status: accepted   # decision 2 superseded by ADR-0013
date: 2026-12-13
issue: "#35, #36, #37"
---
# ADR-0009: Weekly run, deploy hook and "last updated" date (Milestone 4)

## Context
[Part D](../tech-stack-options.md#part-d-the-data-pipeline-in-detail-for-the-chosen-stack) says a GitHub Actions cron runs the pipeline and then triggers a Vercel rebuild. Two details were open: when the hook may fire, and how the site learns the data date.

## Decisions
1. **One workflow, `pipeline.yml`.** Cron `0 19 * * 0` (Monday 03:00 MYT) plus manual dispatch with `brands` and `deploy` inputs. A `concurrency` group stops two runs overlapping; timeout 90 minutes. Inputs reach the shell through `env`, never spliced into the script.
2. **The hook fires only on status `success`.** A partial run (a brand failed or was skipped by the 70% rule) turns the job red and does not rebuild. A hook failure also fails the job. The hook call lives in the pipeline (`run --deploy`), not in workflow YAML, so it is unit-tested and the URL never reaches a log.
3. **The date comes from `/meta` at runtime.** The map is a client-side app, so a rebuild does not change any data. The page reads `lastSuccessfulRun.finishedAt` from `/meta` and shows it in the attribution bar in Malaysia time. The rebuild is kept as the spec says, and it will matter once Milestones 5 and 6 add statically generated brand and area pages.
4. **No raw-response artifact.** Raw locator responses may contain phone numbers (PDPA), and artifacts on a public repo are downloadable, so failed runs do not upload `data/raw`.
5. **Blocked brands run locally** with the same CLI (see the [pipeline README](../../pipeline/README.md#when-a-site-blocks-githubs-servers)); no block is worked around.

## Consequences
- The repo needs four secrets: `DATABASE_URL`, `DATABASE_USER`, `DATABASE_PASSWORD`, `VERCEL_DEPLOY_HOOK_URL`.
- The pipeline writes to Neon, not git, so it does not count as repository activity: GitHub may disable the schedule after 60 days of no commits.
- A brand that always fails from GitHub makes every weekly run red until it is moved to another source.
