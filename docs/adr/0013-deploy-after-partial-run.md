---
status: accepted
date: 2026-12-21
issue:
---
# ADR-0013: Rebuild the site after a partial run

## Context
[ADR-0009](0009-weekly-run-and-deploy-hook.md) fired the Vercel hook only when every brand succeeded. The 2026-12-20 scheduled run had 8 of 40 brands blocked or skipped on GitHub's servers (they fetch fine from a PC), so it stayed red and never rebuilt the site.

## Options considered
1. Keep the rule and run blocked brands by hand every week.
2. Rebuild after any run where at least one brand merged; keep the job red.
3. Treat known-blocked brands as expected and exit green.

## Decision
Option 2. A failed or skipped brand keeps its old rows, and an outlet is closed only after missing 2 successful runs, so a partial run cannot make the data worse. The job still exits 1 so GitHub emails the owner and the report names the brands to run locally. A run where no brand merged still does not rebuild.

## Consequences
- The site rebuilds every week even while some brands stay blocked.
- Blocked brands go stale until someone runs them locally; the red job is the reminder.
- Option 3 (an allow-list of expected failures) can be added later if the weekly red becomes noise.
