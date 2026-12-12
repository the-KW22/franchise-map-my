package my.franchisemap.api;

import java.util.List;
import org.springframework.jdbc.core.simple.JdbcClient;

/**
 * Filters shared by the outlet endpoints. The SQL it builds expects the aliases {@code o} (outlets), {@code b}
 * (brands) and {@code s} (states, left joined).
 */
record OutletFilter(String brands, String category, String state, String accepting) {

	static final int MAX_BRANDS = 20;

	/** Validates the raw request values; {@code brand} is a comma-separated list of brand ids. */
	static OutletFilter of(JdbcClient jdbc, String brand, String category, String state, String accepting) {
		String brands = null;
		if (brand != null && !brand.isBlank()) {
			List<String> ids = List.of(brand.split(",")).stream().map(String::trim).filter(s -> !s.isEmpty()).toList();
			if (ids.size() > MAX_BRANDS) {
				throw OutletController.bad("brand takes at most " + MAX_BRANDS + " ids");
			}
			brands = String.join(",", ids);
		}
		if (accepting != null && !List.of("yes", "no", "unknown").contains(accepting)) {
			throw OutletController.bad("accepting_franchisees must be yes, no or unknown");
		}
		if (state != null && jdbc.sql("SELECT count(*) FROM states WHERE slug = :slug").param("slug", state)
				.query(Long.class).single() == 0) {
			throw OutletController.bad("unknown state: " + state);
		}
		return new OutletFilter(brands, category, state, accepting);
	}

	/** SQL conditions, each starting with AND, using the named parameters bound by {@link #bind}. */
	static final String WHERE = """
			  AND (cast(:brands AS text) IS NULL OR o.brand_id = ANY(string_to_array(:brands, ',')))
			  AND (cast(:category AS text) IS NULL OR b.category = :category)
			  AND (cast(:state AS text) IS NULL OR s.slug = :state)
			  AND (cast(:accepting AS text) IS NULL OR b.accepting_franchisees = :accepting)
			""";

	JdbcClient.StatementSpec bind(JdbcClient.StatementSpec spec) {
		return spec.param("brands", brands).param("category", category).param("state", state).param("accepting",
				accepting);
	}
}
