package my.franchisemap.api;

import static org.assertj.core.api.Assertions.assertThat;
import static org.hamcrest.Matchers.containsString;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.List;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Import;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.test.web.servlet.MockMvc;

@Import(TestcontainersConfiguration.class)
@SpringBootTest
@AutoConfigureMockMvc
class OpenApiAndPlanTest {

	@Autowired
	MockMvc mvc;

	@Autowired
	JdbcClient jdbc;

	@AfterEach
	void clean() {
		jdbc.sql("DELETE FROM outlets WHERE brand_id = 'zz-bulk'").update();
		jdbc.sql("DELETE FROM brands WHERE id = 'zz-bulk'").update();
	}

	@Test
	void openApiDocumentListsTheReadEndpoints() throws Exception {
		mvc.perform(get("/v3/api-docs")).andExpect(status().isOk())
				.andExpect(content().string(containsString("/brands/{id}")))
				.andExpect(content().string(containsString("/outlets/near")))
				.andExpect(content().string(containsString("/outlets/clusters")))
				.andExpect(content().string(containsString("/meta")));
	}

	/** A-2 acceptance: the bounding-box query must use the GiST index once the table is not tiny. */
	@Test
	void bboxQueryUsesTheGistIndex() {
		jdbc.sql("INSERT INTO brands (id, name, category, origin, franchise_model, outlet_source) "
				+ "VALUES ('zz-bulk', 'Bulk', 'food', 'local', 'unit_franchise', 'locator')").update();
		jdbc.sql("INSERT INTO outlets (id, brand_id, name, geom, source, source_ref, first_seen, last_seen) "
				+ "SELECT 'zz-bulk:' || g, 'zz-bulk', 'o' || g, "
				+ "ST_SetSRID(ST_MakePoint(100 + random() * 14, 1 + random() * 6), 4326), 'locator', g::text, "
				+ "current_date, current_date FROM generate_series(1, 20000) g").update();
		jdbc.sql("ANALYZE outlets").update();
		List<String> plan = jdbc.sql("EXPLAIN ANALYZE SELECT o.id FROM outlets o "
				+ "WHERE o.geom && ST_MakeEnvelope(101.6, 3.0, 101.8, 3.3, 4326) AND o.status = 'open'")
				.query(String.class).list();
		System.out.println("EXPLAIN ANALYZE (20,000 outlets):\n" + String.join("\n", plan));
		assertThat(String.join("\n", plan)).contains("outlets_geom_gist");
	}
}
