---
status: accepted
date: 2026-12-11
issue: "#6"
---
# ADR-0004: Area reference data as a generated Flyway migration

## Context
The merge step needs state and district polygons and population in PostGIS. The issue allowed "a one-off script or migration". The data changes yearly at most, and has to exist in Neon, in Testcontainers and in any future database.

## Options considered
1. A Python loader that writes to whatever database it is pointed at.
2. A Flyway Java migration that reads files at start-up.
3. A script that **generates a plain SQL migration**, committed to the repo.

## Decision
Option 3. `scripts/build_areas_migration.py` (standard library only) turns geoBoundaries ADM1/ADM2 and OpenDOSM files into `V3__load_states_districts.sql` (about 1.1 MB). Boundaries are rounded to 5 decimal places (about 1 m). Population is the DOSM figure for **1 January 2024**, because DOSM's 2026 figures use 166 districts that the 2020 polygons lack. State population is the sum of its districts. Sources, licences and attribution are in [data-model.md](../data-model.md#area-data-sources-and-licences).

## Consequences
- Every database gets the same data from Flyway alone, and tests prove it (counts, validity, known points, no overlaps).
- New data means a new generated migration (V-next), not an edit to V3. The inputs are not committed; the script lists their URLs.
- The repo carries a 1 MB SQL file.
- Attribution to OpenStreetMap contributors, geoBoundaries and citypopulation.de, and DOSM must appear on the site (#49).
