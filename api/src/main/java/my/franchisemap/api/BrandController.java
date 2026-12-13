package my.franchisemap.api;

import java.util.List;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.http.HttpStatus;

@RestController
class BrandController {

	private static final String SELECT = """
			SELECT b.id, b.name, b.category, b.description, b.origin, b.franchise_model, b.accepting_franchisees,
			       b.franchisor_company, b.website, b.franchise_url, b.franchise_fee_min, b.franchise_fee_max,
			       b.initial_capital_min, b.initial_capital_max, b.royalty_pct, b.cost_source_url, b.cost_as_of,
			       b.cost_source_type, b.cost_quoted_text, b.outlet_source, b.last_refreshed,
			       (SELECT count(*) FROM outlets o WHERE o.brand_id = b.id AND o.status = 'open') AS outlet_count,
			       NULL AS state_counts
			FROM brands b
			""";

	private final JdbcClient jdbc;

	BrandController(JdbcClient jdbc) {
		this.jdbc = jdbc;
	}

	@GetMapping("/brands")
	List<Brand> list(@RequestParam(required = false) String category,
			@RequestParam(name = "accepting_franchisees", required = false) String accepting) {
		if (accepting != null && !List.of("yes", "no", "unknown").contains(accepting)) {
			throw new ResponseStatusException(HttpStatus.BAD_REQUEST,
					"accepting_franchisees must be yes, no or unknown");
		}
		return jdbc.sql(SELECT + """
				WHERE (cast(:category AS text) IS NULL OR b.category = :category)
				  AND (cast(:accepting AS text) IS NULL OR b.accepting_franchisees = :accepting)
				ORDER BY b.name
				""").param("category", category).param("accepting", accepting).query(Brand.class).list();
	}

	@GetMapping("/brands/{id}")
	Brand one(@PathVariable String id) {
		Brand brand = jdbc.sql(SELECT + " WHERE b.id = :id").param("id", id).query(Brand.class).optional()
				.orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "No brand with id " + id));
		List<Brand.StateCount> counts = jdbc.sql("""
				SELECT s.slug, s.name, count(*) AS outlets
				FROM outlets o JOIN states s ON s.id = o.state_id
				WHERE o.brand_id = :id AND o.status = 'open'
				GROUP BY s.slug, s.name ORDER BY count(*) DESC, s.name
				""").param("id", id).query(Brand.StateCount.class).list();
		return brand.withStateCounts(counts);
	}
}
