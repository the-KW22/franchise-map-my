# Franchise Map Malaysia: project wiki

This `docs/` folder is the project's wiki. Open it as an **Obsidian vault** (Open folder as vault → `docs/`), or read it straight on GitHub: every link is a normal Markdown link, so both work.

- **Repo:** https://github.com/the-KW22/franchise-map-my
- **Board:** https://github.com/users/the-KW22/projects/1
- **Issues:** https://github.com/the-KW22/franchise-map-my/issues

## Start here
1. [MVP requirements](mvp-requirements.md): problem, audience, scope, data model, API, milestones.
2. [Tech stack decisions](tech-stack-options.md#9-decisions) (§9) and the [pipeline design](tech-stack-options.md#part-d-the-data-pipeline-in-detail-for-the-chosen-stack) (Part D).
3. [Backlog](backlog.md): milestones M0–M8 and every issue with acceptance criteria. GitHub issues are the live copy.

## Reference
| Note | What it holds |
|---|---|
| [Data sourcing, terms and risks](data-sourcing.md) | Where outlets come from, Franchise Act basics, what we may publish, risk table, refresh cadence |
| [Brand candidates](brand-candidates.md) | 50-brand shortlist, benchmark brands, reserves, batch plan |
| [Brand verification, batch 1](brand-verification.md) | Per-brand locator endpoints, counts, franchise model, official costs |
| [Tech stack options](tech-stack-options.md) | All options compared, with the reasoning behind each choice |
| [Data model](data-model.md) | Every database table, area-data sources and licences |
| [Lighthouse and first-paint performance](performance/lighthouse-2026-12.md) | Measurements, the Slow 4G analysis, before and after |

## Decisions (ADRs)
New decisions, or changes to old ones, go in [`adr/`](adr/) as `NNNN-short-title.md` using [the ADR template](templates/ADR.md).

- [ADR-0001: Stack and architecture](adr/0001-stack-and-architecture.md)
- [ADR-0002: Record architecture decisions](adr/0002-record-architecture-decisions.md)
- [ADR-0003: API build and test setup](adr/0003-api-build-and-test-setup.md)
- [ADR-0004: Area reference data as a generated migration](adr/0004-area-data-as-generated-migration.md)
- [ADR-0005: Pipeline design choices](adr/0005-pipeline-design-choices.md)
- [ADR-0006: API v1 design choices](adr/0006-api-v1-design-choices.md)
- [ADR-0007: Map UI design choices](adr/0007-map-ui-design-choices.md)
- [ADR-0008: Slim the basemap style for first paint](adr/0008-slim-basemap-style.md)
- [ADR-0009: Weekly run, deploy hook and last-updated date](adr/0009-weekly-run-and-deploy-hook.md)
- [ADR-0010: Brand pages and cost provenance](adr/0010-brand-pages-and-cost-provenance.md)
- [ADR-0011: Area statistics, `/areas` and state pages](adr/0011-area-pages.md)
- [ADR-0012: Cleaner geocoding queries and a postcode fallback](adr/0012-postcode-geocoding-fallback.md)

## Dev log
One note per working day in [`log/`](log/), from [the dev log template](templates/Dev%20log.md). In Obsidian the daily-note button creates it for you.

- [2026-12-11](log/2026-12-11.md): planning finished, Milestones 0 and 1 (pipeline v1) built
- [2026-12-12](log/2026-12-12.md): Milestone 2 (API v1) built, merged and deployed to Render
- [2026-12-13](log/2026-12-13.md): Milestone 3 live on Vercel, first-paint performance pass, Milestone 4 automation (PR #64), Milestone 5 brand pages and costs (PR #65), Milestone 6 area pages (PR #66)
- [2026-12-14](log/2026-12-14.md): geocoding recovery (#67, #71), approximate pins, sample data deleted
- [2026-12-16](log/2026-12-16.md): FamilyMart range retry (#75), site rebuilt
- [2026-12-18](log/2026-12-18.md): batch 4 (PR #79), batch 5 work
- [2026-12-21](log/2026-12-21.md): Milestone 7 done (PR #80), failed weekly run, deploy after a partial run

## Raw sessions
Unedited records of a working session (observations, mistakes, decisions), kept in [`raw/`](raw/). Facts worth keeping are copied ("ingested") into the notes above, and each raw note lists where.

- [2026-12-11: Milestone 1, pipeline v1](raw/2026-12-11-m1-pipeline-session.md)
- [2026-12-12: Milestone 2, API v1](raw/2026-12-12-m2-api-session.md)
- [2026-12-13: Milestone 3 deploy and first-paint performance](raw/2026-12-13-m3-deploy-perf-session.md)
- [2026-12-13: Milestone 4, automation and operations](raw/2026-12-13-m4-automation-session.md)
- [2026-12-13: Milestone 5, brand pages and costs](raw/2026-12-13-m5-brand-pages-session.md)
- [2026-12-13: Milestone 6, area pages](raw/2026-12-13-m6-area-pages-session.md)
- [2026-12-14: geocoding recovery, sample-data cleanup and FamilyMart](raw/2026-12-14-geocoding-and-cleanup-session.md)
- [2026-12-21: Milestone 7 brand batches and the failed weekly run](raw/2026-12-21-m7-batches-and-weekly-run-session.md)

## Specs and plans (Superpowers)
When the Superpowers plugin is on, design docs go in [`superpowers/specs/`](superpowers/specs/) and implementation plans in [`superpowers/plans/`](superpowers/plans/), one file per issue: `YYYY-MM-DD-<issue#>-<name>.md`.

## Templates
- [ADR](templates/ADR.md): for a decision.
- [Dev log](templates/Dev%20log.md): for a working day.
- [Spike](templates/Spike.md): for the write-up of a `type:spike` issue.

## Conventions
- **Where things live:** requirements and design in these notes; tasks and their status in GitHub issues and the board; why a decision was made in an ADR. Don't track tasks in the wiki.
- **Links:** standard Markdown links with relative paths (set in `.obsidian/app.json`), never `[[wikilinks]]`, so GitHub renders them.
- **Images:** go in `assets/`.
- **Dates:** absolute (`2026-12-11`), never "last week".
- **Privacy:** the repo is public. No personal details, secrets, connection strings or phone numbers in any note.
