package my.franchisemap.api;

import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

/** State and district statistics from the {@code area_stats} view (refreshed by the pipeline after each run). */
@RestController
class AreaController {

	private static final String SELECT = """
			SELECT level, slug, name, state_slug, state_name, population, outlets, brands_present, brands_missing,
			       outlets_per_100k AS outlets_per100k, NULL AS brands, NULL AS missing_brands
			FROM area_stats
			""";

	private final JdbcClient jdbc;

	AreaController(JdbcClient jdbc) {
		this.jdbc = jdbc;
	}

	/** States by default; {@code level=district} lists districts, optionally of one {@code state}. */
	@GetMapping("/areas")
	List<Area> list(@RequestParam(defaultValue = "state") String level,
			@RequestParam(required = false) String state) {
		if (!level.equals("state") && !level.equals("district")) {
			throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "level must be state or district");
		}
		if (state != null && level.equals("state")) {
			throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "state can only be combined with level=district");
		}
		return jdbc.sql(SELECT + """
				WHERE level = :level AND (cast(:state AS text) IS NULL OR state_slug = :state)
				ORDER BY name
				""").param("level", level).param("state", state).query(Area.class).list();
	}

	@GetMapping("/areas/{state}")
	Area state(@PathVariable String state) {
		return detail("state", null, state)
				.orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "No state with id " + state));
	}

	@GetMapping("/areas/{state}/{district}")
	Area district(@PathVariable String state, @PathVariable String district) {
		return detail("district", state, district).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND,
				"No district with id " + state + "/" + district));
	}

	/** One area with its brands present (with per-100k) and its brands missing; empty when there is no such area. */
	private java.util.Optional<Area> detail(String level, String stateSlug, String slug) {
		var found = jdbc.sql("SELECT area_id FROM area_stats WHERE level = :level AND slug = :slug "
				+ "AND state_slug IS NOT DISTINCT FROM cast(:state AS text)").param("level", level).param("slug", slug)
				.param("state", stateSlug).query(Integer.class).optional();
		if (found.isEmpty()) {
			return java.util.Optional.empty();
		}
		int areaId = found.get();
		Area area = jdbc.sql(SELECT + " WHERE level = :level AND slug = :slug AND state_slug IS NOT DISTINCT FROM cast(:state AS text)")
				.param("level", level).param("slug", slug).param("state", stateSlug).query(Area.class).single();
		List<Area.BrandCount> present = jdbc.sql("""
				SELECT b.id, b.name, b.category, b.accepting_franchisees, c.outlets,
				       CASE WHEN cast(:population AS bigint) > 0 THEN round(c.outlets * 100000.0 / cast(:population AS bigint), 2) END AS outlets_per100k
				FROM area_brand_counts c JOIN brands b ON b.id = c.brand_id
				WHERE c.level = :level AND c.area_id = :id
				ORDER BY c.outlets DESC, b.name
				""").param("population", area.population() == null ? 0 : area.population()).param("level", level)
				.param("id", areaId).query(Area.BrandCount.class).list();
		List<Area.MissingBrand> missing = jdbc.sql("""
				SELECT b.id, b.name, b.category, b.accepting_franchisees
				FROM brands b
				WHERE b.accepting_franchisees <> 'no'
				  AND NOT EXISTS (SELECT 1 FROM area_brand_counts c
				                  WHERE c.level = :level AND c.area_id = :id AND c.brand_id = b.id)
				ORDER BY b.name
				""").param("level", level).param("id", areaId).query(Area.MissingBrand.class).list();
		return java.util.Optional.of(area.withBrands(present, missing));
	}
}
