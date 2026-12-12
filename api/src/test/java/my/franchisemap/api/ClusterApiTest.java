package my.franchisemap.api;

import static org.hamcrest.Matchers.hasSize;
import static org.hamcrest.Matchers.lessThanOrEqualTo;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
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
class ClusterApiTest {

	static final String WORLD = "-180,-90,180,90";

	@Autowired
	MockMvc mvc;

	@Autowired
	JdbcClient jdbc;

	@BeforeEach
	void seed() {
		clean();
		jdbc.sql("INSERT INTO brands (id, name, category, origin, franchise_model, accepting_franchisees, outlet_source) VALUES "
				+ "('zz-tea', 'ZZ Tea', 'beverage', 'local', 'unit_franchise', 'yes', 'locator'), "
				+ "('zz-food', 'ZZ Food', 'food', 'local', 'unit_franchise', 'no', 'locator')").update();
		outlet("zz-tea", "1", 101.7118, 3.1528, "open");   // KL Tower
		outlet("zz-tea", "2", 101.7200, 3.1600, "open");   // about 1 km away
		outlet("zz-tea", "3", 101.7150, 3.1550, "closed"); // closed: never counted
		outlet("zz-food", "1", 110.3593, 1.5535, "open");  // Kuching
	}

	@AfterEach
	void clean() {
		jdbc.sql("DELETE FROM outlets WHERE brand_id LIKE 'zz-%'").update();
		jdbc.sql("DELETE FROM brands WHERE id LIKE 'zz-%'").update();
	}

	private void outlet(String brand, String ref, double lng, double lat, String status) {
		jdbc.sql("INSERT INTO outlets (id, brand_id, name, state_id, geom, source, source_ref, first_seen, last_seen, status) "
				+ "VALUES (:id, :brand, :name, NULL, ST_SetSRID(ST_MakePoint(:lng, :lat), 4326), 'locator', :ref, "
				+ "current_date, current_date, :status)")
				.param("id", brand + ":" + ref).param("brand", brand).param("name", brand + " " + ref)
				.param("lng", lng).param("lat", lat).param("ref", ref).param("status", status).update();
	}

	@Test
	void zoomedOutGroupsNearbyOutlets() throws Exception {
		mvc.perform(get("/outlets/clusters").param("bbox", WORLD).param("zoom", "5")).andExpect(status().isOk())
				.andExpect(jsonPath("$.type").value("FeatureCollection")).andExpect(jsonPath("$.features", hasSize(2)))
				.andExpect(jsonPath("$.features[?(@.properties.count == 2)]", hasSize(1)))
				.andExpect(jsonPath("$.features[?(@.properties.count == 1)]", hasSize(1)));
	}

	@Test
	void clusterPointIsTheAverageOfItsOutlets() throws Exception {
		mvc.perform(get("/outlets/clusters").param("bbox", "100,2,103,4").param("zoom", "5")).andExpect(status().isOk())
				.andExpect(jsonPath("$.features", hasSize(1)))
				.andExpect(jsonPath("$.features[0].properties.count").value(2))
				.andExpect(jsonPath("$.features[0].geometry.coordinates[0]").value(101.7159))
				.andExpect(jsonPath("$.features[0].geometry.coordinates[1]").value(3.1564));
	}

	@Test
	void zoomedInSeparatesThem() throws Exception {
		mvc.perform(get("/outlets/clusters").param("bbox", "100,2,103,4").param("zoom", "18")).andExpect(status().isOk())
				.andExpect(jsonPath("$.features", hasSize(2)));
	}

	@Test
	void bboxLimitsCells() throws Exception {
		mvc.perform(get("/outlets/clusters").param("bbox", "109,1,111,2").param("zoom", "5")).andExpect(status().isOk())
				.andExpect(jsonPath("$.features", hasSize(1))).andExpect(jsonPath("$.features[0].properties.count").value(1));
	}

	@Test
	void filtersApply() throws Exception {
		mvc.perform(get("/outlets/clusters").param("bbox", WORLD).param("zoom", "5").param("brand", "zz-food"))
				.andExpect(status().isOk()).andExpect(jsonPath("$.features", hasSize(1)));
	}

	@Test
	void invalidZoomIs400() throws Exception {
		mvc.perform(get("/outlets/clusters").param("bbox", WORLD).param("zoom", "-1")).andExpect(status().isBadRequest());
		mvc.perform(get("/outlets/clusters").param("bbox", WORLD).param("zoom", "23")).andExpect(status().isBadRequest());
		mvc.perform(get("/outlets/clusters").param("bbox", WORLD)).andExpect(status().isBadRequest());
	}

	@Test
	void invalidBboxIs400() throws Exception {
		mvc.perform(get("/outlets/clusters").param("bbox", "1,2,3").param("zoom", "5")).andExpect(status().isBadRequest());
	}

	@Test
	void wholeWorldBboxReturnsAtMost2000Cells() throws Exception {
		jdbc.sql("INSERT INTO outlets (id, brand_id, name, geom, source, source_ref, first_seen, last_seen, status) "
				+ "SELECT 'zz-tea:g' || g, 'zz-tea', 'g' || g, "
				+ "ST_SetSRID(ST_MakePoint(100 + (g % 100) * 0.1, 1 + (g / 100) * 0.1), 4326), 'locator', 'g' || g, "
				+ "current_date, current_date, 'open' FROM generate_series(1, 3000) g").update();
		mvc.perform(get("/outlets/clusters").param("bbox", WORLD).param("zoom", "22")).andExpect(status().isOk())
				.andExpect(jsonPath("$.features.length()", lessThanOrEqualTo(2000)));
	}

	@Test
	void hasCacheControl() throws Exception {
		mvc.perform(get("/outlets/clusters").param("bbox", WORLD).param("zoom", "5")).andExpect(status().isOk())
				.andExpect(header().string("Cache-Control", "public, max-age=60"));
	}
}
