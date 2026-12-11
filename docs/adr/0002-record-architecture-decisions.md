---
status: accepted
date: 2026-12-11
issue: "#2"
---
# ADR-0002: Record architecture decisions

## Context
This is a solo project that will run for months, and the stack choices (three languages, free-tier hosting, a public repo) have reasons that are easy to forget. Decisions currently live in [tech-stack-options.md](../tech-stack-options.md), which is long and mixes options with outcomes.

## Options considered
1. Keep decisions inside the planning documents only.
2. Short ADRs in `docs/adr/`, one per decision, with the planning documents kept as background.
3. Decision records in GitHub issues or Discussions.

## Decision
Use short ADRs from [`docs/templates/ADR.md`](../templates/ADR.md), numbered in order and stored in `docs/adr/`. A decision made or changed gets a new ADR; an old one is marked `superseded by ADR-NNNN` rather than edited away. [ADR-0001](0001-stack-and-architecture.md) records the stack.

## Consequences
- The reasons stay in the repo, next to the code, and render on GitHub.
- Each decision costs a few minutes to write down.
- The backlog originally named this file `0001-record-architecture-decisions.md`, but 0001 was already used by the stack ADR, so this one is 0002.
