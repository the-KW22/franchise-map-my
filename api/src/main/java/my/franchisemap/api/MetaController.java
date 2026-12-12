package my.franchisemap.api;

import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.json.JsonMapper;

@RestController
class MetaController {

	record Credit(String name, String licence, String url, String attribution) {
	}

	record Run(long id, OffsetDateTime startedAt, OffsetDateTime finishedAt, String status) {
	}

	record Meta(Run lastSuccessfulRun, Map<String, Object> brandResults, List<Credit> credits) {
	}

	static final List<Credit> CREDITS = List.of(
			new Credit("OpenStreetMap", "ODbL 1.0", "https://www.openstreetmap.org/copyright",
					"© OpenStreetMap contributors"),
			new Credit("All the Places", "CC0 1.0", "https://www.alltheplaces.xyz", "All the Places"),
			new Credit("geoBoundaries", "CC BY 3.0", "https://www.geoboundaries.org", "geoBoundaries; citypopulation.de"),
			new Credit("OpenDOSM population_district", "CC BY 4.0", "https://open.dosm.gov.my",
					"Department of Statistics Malaysia (DOSM), via OpenDOSM"));

	private final JdbcClient jdbc;
	private final JsonMapper json;

	MetaController(JdbcClient jdbc, JsonMapper json) {
		this.jdbc = jdbc;
		this.json = json;
	}

	/** The latest run that finished as success or partial; null fields when the pipeline has never succeeded. */
	@GetMapping("/meta")
	Meta meta() {
		record RunRow(long id, OffsetDateTime startedAt, OffsetDateTime finishedAt, String status, String brandResults) {
		}
		return jdbc.sql("""
				SELECT id, started_at, finished_at, status, brand_results::text AS brand_results
				FROM pipeline_runs WHERE status IN ('success', 'partial')
				ORDER BY started_at DESC LIMIT 1
				""").query(RunRow.class).optional()
				.map(r -> new Meta(new Run(r.id(), r.startedAt(), r.finishedAt(), r.status()),
						json.readValue(r.brandResults(), new TypeReference<Map<String, Object>>() {
						}), CREDITS))
				.orElse(new Meta(null, Map.of(), CREDITS));
	}
}
