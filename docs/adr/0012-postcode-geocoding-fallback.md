---
status: accepted
date: 2026-12-13
issue: "none yet (found in the first real pipeline run)"
---
# ADR-0012: Cleaner geocoding queries and a postcode fallback

## Context
The first real run (2026-12-13) kept 4,823 outlets but dropped 834 whose address Nominatim could not find: Tealive 401 of 745, Marrybrown 152 of 255, Focus Point 137 of 209, Q-dees 108 of 261, Cleanpro 36 of 133. The failing addresses are mall units and lot lists ("Lot LG316D, Lower Ground Floor, 1 Utama, No 1, Lebuh Bandar Utama…"). The old retry only dropped up to two leading comma parts, and [ADR-0005](0005-pipeline-design-choices.md) kept the rule "never coarser than street level" so that town-level pins would not collapse neighbouring outlets. Every miss was cached for good, so a better query could never run again. The safety rule could not see the loss either, because it compares a run with the previous run's kept rows.

## Decisions
1. **Cleaner street-level queries.** Besides the full address, try it with unit, lot, floor and "No …" fragments removed anywhere (not only in front), and once more without the first remaining part. A 5-digit postcode and any part with a street word are never treated as a unit fragment. In a spot test, 3 of 5 failed addresses were found this way.
2. **Postcode fallback, flagged.** If nothing at street level is found and the address has a postcode, look up "postcode, town, state". The pin is in the postcode area, not at the shop. It is stored with `location_approximate = true` (V7) and the API sends `approximate: true`; the outlet card says "Approximate location". In the spot test the postcode lookup found all 5.
3. **Approximate pins are not de-duplicated.** Outlets of one brand in one postcode share the same pin, so the 30 m merge rule would turn them into one. The merge step leaves approximate rows out of the clustering.
4. **Misses are versioned.** `geocode_cache.provider` holds the rules version (`GEOCODE_VERSION`, now `nominatim-2`); a cached miss from another version counts as not looked up. A change to the query rules therefore needs a version bump, not a manual delete. The cache also stores `precision` (`street` or `postcode`).

## Consequences
- The first run after this change looks up the 834 old misses again: up to about 5 lookups each at 1 per second, so up to about 70 minutes on top of a normal run. Later runs read the cache. The workflow's 90-minute limit may need raising for that one run, or run the five brands from a PC.
- Several approximate outlets can sit on the same spot on the map. The card tells the reader why.
- Area counts include approximate outlets; a postcode pin can fall in the wrong district near a boundary. That is accepted for a count by state and district.
- Closing logic is unchanged: an outlet that moves from a street-level pin to a postcode pin keeps its id, since ids come from the source, not the location.

## Follow-up (2026-12-14, #71)
The rerun recovered 587 outlets but 243 addresses still failed. Of those, 157 have no postcode (no fallback is possible) and 86 have a 5-digit number that did not work. Three fixes, rules version now `nominatim-3`:
- A 5-digit number right after lot, pt, ptb, no or unit is a lot number, not the postcode.
- Repeated comma parts (an address pasted twice) are removed before queries are built.
- An address naming Brunei counts as outside Malaysia and is never looked up.
- The approximate fallback now has three steps, most precise first, rules version `nominatim-4`: the named building (a part with plaza, mall, wisma, hypermarket, a petrol brand and so on) with the parts after it; the street name with the last two parts; then the postcode and town. The pin is flagged `approximate` whichever step found it (stored as `precision = 'postcode'`; the column name predates the building and street steps). The card says "the nearby building, street or postcode area".
- Two more steps, rules version `nominatim-7`: a building name that is a mall-type word (plaza, mall, parade, hotel and so on) is also tried on its own, so a unit in a mall pins at the mall. Chain names (petrol brands, Giant, Aeon, Tesco and so on) are never tried alone, since many places share them. Last, the outlet name (for example "Marrybrown Chendering DT" gives "Chendering") is tried with the street part, or alone if it has no chain word. A name-only hint once landed 31 km away on another Petronas, which is why chain-named hints are never searched alone. Those pins are approximate too.
- Result of the run after #73 (2026-12-14): 5,567 real open outlets, 611 of them approximate. Marrybrown rose from 120 to 218 of 255; Tealive 716, Q-Dees 254, Focus Point 197, Cleanpro 132. The 37 Marrybrown misses left are tracked in #72.
- A town-only fallback is still not done: it would be coarser than a postcode and needs its own decision.
