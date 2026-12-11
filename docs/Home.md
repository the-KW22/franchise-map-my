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

## Decisions (ADRs)
New decisions, or changes to old ones, go in [`adr/`](adr/) as `NNNN-short-title.md` using [the ADR template](templates/ADR.md).

- [ADR-0001: Stack and architecture](adr/0001-stack-and-architecture.md)
- [ADR-0002: Record architecture decisions](adr/0002-record-architecture-decisions.md)
- [ADR-0003: API build and test setup](adr/0003-api-build-and-test-setup.md)
- [ADR-0004: Area reference data as a generated migration](adr/0004-area-data-as-generated-migration.md)
- [ADR-0005: Pipeline design choices](adr/0005-pipeline-design-choices.md)

## Dev log
One note per working day in [`log/`](log/), from [the dev log template](templates/Dev%20log.md). In Obsidian the daily-note button creates it for you.

- [2026-12-11](log/2026-12-11.md): planning finished, Milestones 0 and 1 (pipeline v1) built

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
