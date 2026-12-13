-- Area statistics (M6, R-1). Design: docs/adr/0011-area-pages.md.
--
-- area_brand_counts is a materialized view of open outlets per brand and area. The pipeline
-- refreshes it after each run's merge (REFRESH MATERIALIZED VIEW area_brand_counts).
-- area_stats is a plain view on top: per area totals, outlets per 100k residents and how many
-- brands are missing. Brands with accepting_franchisees = 'no' (benchmarks) are not counted as
-- missing, because a would-be franchisee cannot open them.

CREATE MATERIALIZED VIEW area_brand_counts AS
SELECT 'state'::text AS level, state_id::integer AS area_id, brand_id, count(*)::integer AS outlets
FROM outlets WHERE status = 'open' AND state_id IS NOT NULL
GROUP BY state_id, brand_id
UNION ALL
SELECT 'district'::text, district_id, brand_id, count(*)::integer
FROM outlets WHERE status = 'open' AND district_id IS NOT NULL
GROUP BY district_id, brand_id;

CREATE UNIQUE INDEX area_brand_counts_pk ON area_brand_counts (level, area_id, brand_id);

CREATE VIEW area_stats AS
WITH areas AS (
    SELECT 'state'::text AS level, s.id::integer AS area_id, s.slug, s.name,
           NULL::text AS state_slug, NULL::text AS state_name, s.population
    FROM states s
    UNION ALL
    SELECT 'district', d.id, d.slug, d.name, s.slug, s.name, d.population
    FROM districts d JOIN states s ON s.id = d.state_id
),
totals AS (
    SELECT c.level, c.area_id,
           sum(c.outlets)::integer AS outlets,
           count(*)::integer AS brands_present,
           count(*) FILTER (WHERE b.accepting_franchisees <> 'no')::integer AS open_brands_present
    FROM area_brand_counts c JOIN brands b ON b.id = c.brand_id
    GROUP BY c.level, c.area_id
),
open_brands AS (
    SELECT count(*)::integer AS n FROM brands WHERE accepting_franchisees <> 'no'
)
SELECT a.level, a.area_id, a.slug, a.name, a.state_slug, a.state_name, a.population,
       coalesce(t.outlets, 0) AS outlets,
       coalesce(t.brands_present, 0) AS brands_present,
       ob.n - coalesce(t.open_brands_present, 0) AS brands_missing,
       CASE WHEN a.population > 0
            THEN round(coalesce(t.outlets, 0) * 100000.0 / a.population, 2) END AS outlets_per_100k
FROM areas a
CROSS JOIN open_brands ob
LEFT JOIN totals t ON t.level = a.level AND t.area_id = a.area_id;
