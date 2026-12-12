-- SAMPLE DATA for building the map UI. Not real outlets: names say SAMPLE, ids start with "sample-".
-- Re-runnable. Remove with the two DELETEs below. Replace with a real pipeline run before any public demo.
--   psql "$NEON_URL" -f scripts/seed_sample_outlets.sql
DELETE FROM outlets WHERE brand_id LIKE 'sample-%';
DELETE FROM brands WHERE id LIKE 'sample-%';

INSERT INTO brands (id, name, category, origin, franchise_model, accepting_franchisees, outlet_source) VALUES
  ('sample-tea',   'SAMPLE Tea',   'Beverage',          'local',         'unit_franchise', 'yes',     'manual'),
  ('sample-chick', 'SAMPLE Chick', 'Fast food',         'international', 'mixed',          'no',      'manual'),
  ('sample-mart',  'SAMPLE Mart',  'Convenience store', 'local',         'unit_franchise', 'yes',     'manual'),
  ('sample-gym',   'SAMPLE Gym',   'Fitness',           'china',         'unit_franchise', 'unknown', 'manual');

INSERT INTO outlets (id, brand_id, name, address, postcode, city, geom, source, source_ref, source_url,
                     first_seen, last_seen, status)
SELECT b.id || ':' || c.name || ':' || g,
       b.id,
       b.label || ' ' || c.name || ' ' || g,
       'Sample address ' || g || ', ' || c.name,
       NULL,
       c.name,
       ST_SetSRID(ST_MakePoint(c.lng + (random() - 0.5) * 0.12, c.lat + (random() - 0.5) * 0.12), 4326),
       'manual',
       c.name || ':' || g,
       'https://www.openstreetmap.org/',
       current_date, current_date, 'open'
FROM (VALUES ('sample-tea', 'SAMPLE Tea'), ('sample-chick', 'SAMPLE Chick'),
             ('sample-mart', 'SAMPLE Mart'), ('sample-gym', 'SAMPLE Gym')) AS b(id, label)
CROSS JOIN (VALUES ('Kuala Lumpur', 101.6869, 3.1390, 40), ('Penang', 100.3327, 5.4141, 18),
                   ('Johor Bahru', 103.7414, 1.4927, 18), ('Kuching', 110.3593, 1.5535, 10),
                   ('Kota Kinabalu', 116.0735, 5.9804, 10), ('Ipoh', 101.0901, 4.5975, 8),
                   ('Melaka', 102.2501, 2.1896, 8), ('Kuantan', 103.3260, 3.8077, 6)) AS c(name, lng, lat, n)
CROSS JOIN LATERAL generate_series(1, c.n) AS g;

UPDATE outlets o SET state_id = (SELECT s.id FROM states s WHERE ST_Contains(s.geom, o.geom) LIMIT 1)
WHERE o.brand_id LIKE 'sample-%';
