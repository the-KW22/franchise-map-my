package my.franchisemap.api;

import static org.hamcrest.Matchers.hasSize;
import static org.hamcrest.Matchers.containsString;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.options;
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
class ReadApiTest {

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
		outlet("zz-tea", "1", 101.7118, 3.1528, "kuala-lumpur", "open");     // KL Tower
		outlet("zz-tea", "2", 101.7200, 3.1600, "kuala-lumpur", "open");     // about 1 km away
		outlet("zz-tea", "3", 101.7150, 3.1550, "kuala-lumpur", "closed");   // closed: never served
		outlet("zz-food", "1", 110.3593, 1.5535, "sarawak", "open");         // Kuching
	}

	@AfterEach
	void clean() {
		jdbc.sql("DELETE FROM outlets WHERE brand_id LIKE 'zz-%'").update();
		jdbc.sql("DELETE FROM brands WHERE id LIKE 'zz-%'").update();
		jdbc.sql("DELETE FROM pipeline_runs").update();
	}

	private void outlet(String brand, String ref, double lng, double lat, String state, String status) {
		jdbc.sql("INSERT INTO outlets (id, brand_id, name, state_id, geom, source, source_ref, first_seen, last_seen, status) "
				+ "VALUES (:id, :brand, :name, (SELECT id FROM states WHERE slug = :state), "
				+ "ST_SetSRID(ST_MakePoint(:lng, :lat), 4326), 'locator', :ref, current_date, current_date, :status)")
				.param("id", brand + ":" + ref).param("brand", brand).param("name", brand + " " + ref)
				.param("state", state).param("lng", lng).param("lat", lat).param("ref", ref).param("status", status)
				.update();
	}

	// ---- brands

	@Test
	void brandsListWithOpenOutletCounts() throws Exception {
		mvc.perform(get("/brands").param("category", "beverage")).andExpect(status().isOk())
				.andExpect(jsonPath("$", hasSize(1))).andExpect(jsonPath("$[0].id").value("zz-tea"))
				.andExpect(jsonPath("$[0].outletCount").value(2));
	}

	@Test
	void brandsFilterByAcceptingFranchisees() throws Exception {
		mvc.perform(get("/brands").param("accepting_franchisees", "no")).andExpect(status().isOk())
				.andExpect(jsonPath("$[?(@.id=='zz-food')]", hasSize(1)))
				.andExpect(jsonPath("$[?(@.id=='zz-tea')]", hasSize(0)));
		mvc.perform(get("/brands").param("accepting_franchisees", "maybe")).andExpect(status().isBadRequest());
	}

	@Test
	void brandDetailHasPerStateCounts() throws Exception {
		mvc.perform(get("/brands/zz-tea")).andExpect(status().isOk()).andExpect(jsonPath("$.outletCount").value(2))
				.andExpect(jsonPath("$.stateCounts", hasSize(1)))
				.andExpect(jsonPath("$.stateCounts[0].slug").value("kuala-lumpur"))
				.andExpect(jsonPath("$.stateCounts[0].outlets").value(2));
		mvc.perform(get("/brands/nope")).andExpect(status().isNotFound());
	}

	// ---- outlets

	@Test
	void bboxReturnsGeoJsonOfOpenOutletsInside() throws Exception {
		mvc.perform(get("/outlets").param("bbox", "101.6,3.0,101.8,3.3")).andExpect(status().isOk())
				.andExpect(jsonPath("$.type").value("FeatureCollection")).andExpect(jsonPath("$.truncated").value(false))
				.andExpect(jsonPath("$.features", hasSize(2)))
				.andExpect(jsonPath("$.features[0].geometry.type").value("Point"))
				.andExpect(jsonPath("$.features[0].properties.brandId").value("zz-tea"));
	}

	@Test
	void approximateIsOnlySentForPostcodeLevelPins() throws Exception {
		jdbc.sql("UPDATE outlets SET location_approximate = true WHERE id = (SELECT min(id) FROM outlets "
				+ "WHERE status = 'open' AND ST_X(geom) BETWEEN 101.6 AND 101.8 AND ST_Y(geom) BETWEEN 3.0 AND 3.3)")
				.update();
		mvc.perform(get("/outlets").param("bbox", "101.6,3.0,101.8,3.3")).andExpect(status().isOk())
				.andExpect(jsonPath("$.features[?(@.properties.approximate == true)]", hasSize(1)))
				.andExpect(jsonPath("$.features[?(@.properties.approximate)]", hasSize(1)));
	}

	@Test
	void bboxFiltersByBrandAndCategory() throws Exception {
		String world = "95,0,120,8";
		mvc.perform(get("/outlets").param("bbox", world).param("brand", "zz-food"))
				.andExpect(jsonPath("$.features", hasSize(1)));
		mvc.perform(get("/outlets").param("bbox", world).param("category", "beverage"))
				.andExpect(jsonPath("$.features", hasSize(2)));
	}

	@Test
	void bboxResultIsCappedAndFlagged() throws Exception {
		mvc.perform(get("/outlets").param("bbox", "95,0,120,8").param("limit", "1")).andExpect(status().isOk())
				.andExpect(jsonPath("$.features", hasSize(1))).andExpect(jsonPath("$.truncated").value(true));
		mvc.perform(get("/outlets").param("bbox", "95,0,120,8").param("limit", "999999"))
				.andExpect(status().isBadRequest());
	}

	@Test
	void bboxIsValidated() throws Exception {
		mvc.perform(get("/outlets").param("bbox", "1,2,3")).andExpect(status().isBadRequest());
		mvc.perform(get("/outlets").param("bbox", "a,b,c,d")).andExpect(status().isBadRequest());
		mvc.perform(get("/outlets").param("bbox", "102,3,101,4")).andExpect(status().isBadRequest());
		mvc.perform(get("/outlets")).andExpect(status().isBadRequest());
	}

	@Test
	void nearSortsByDistanceAndRespectsRadius() throws Exception {
		mvc.perform(get("/outlets/near").param("lat", "3.1528").param("lng", "101.7118").param("radius_km", "5"))
				.andExpect(status().isOk()).andExpect(jsonPath("$.features", hasSize(2)))
				.andExpect(jsonPath("$.features[0].properties.id").value("zz-tea:1"))
				.andExpect(jsonPath("$.features[0].properties.distanceKm").value(0.0))
				.andExpect(jsonPath("$.features[1].properties.id").value("zz-tea:2"));
		mvc.perform(get("/outlets/near").param("lat", "3.1528").param("lng", "101.7118").param("radius_km", "0.5"))
				.andExpect(jsonPath("$.features", hasSize(1)));
	}

	@Test
	void nearValidatesRadiusAndCoordinates() throws Exception {
		mvc.perform(get("/outlets/near").param("lat", "3").param("lng", "101").param("radius_km", "21"))
				.andExpect(status().isBadRequest());
		mvc.perform(get("/outlets/near").param("lat", "3").param("lng", "101").param("radius_km", "0"))
				.andExpect(status().isBadRequest());
		mvc.perform(get("/outlets/near").param("lat", "95").param("lng", "101").param("radius_km", "1"))
				.andExpect(status().isBadRequest());
		mvc.perform(get("/outlets/near").param("lat", "3").param("lng", "101")).andExpect(status().isBadRequest());
	}

	// ---- meta

	@Test
	void metaWithoutRunsStillHasCredits() throws Exception {
		mvc.perform(get("/meta")).andExpect(status().isOk()).andExpect(jsonPath("$.lastSuccessfulRun").doesNotExist())
				.andExpect(jsonPath("$.credits[0].attribution").value("© OpenStreetMap contributors"));
	}

	@Test
	void metaReportsLatestSuccessfulRunAndBrandStatus() throws Exception {
		jdbc.sql("INSERT INTO pipeline_runs (started_at, finished_at, status, brand_results) VALUES "
				+ "(now() - interval '2 day', now() - interval '2 day', 'success', '{\"old\": {\"status\": \"ok\"}}'), "
				+ "(now() - interval '1 day', now() - interval '1 day', 'partial', "
				+ "'{\"zz-tea\": {\"fetched\": 2, \"status\": \"ok\"}, \"zz-food\": {\"status\": \"skipped\"}}'), "
				+ "(now(), NULL, 'failed', '{}')").update();
		mvc.perform(get("/meta")).andExpect(jsonPath("$.lastSuccessfulRun.status").value("partial"))
				.andExpect(jsonPath("$.brandResults['zz-tea'].fetched").value(2))
				.andExpect(jsonPath("$.brandResults['zz-food'].status").value("skipped"));
	}

	// ---- errors, CORS, caching

	@Test
	void errorsArriveAsProblemDetails() throws Exception {
		mvc.perform(get("/brands/nope")).andExpect(status().isNotFound())
				.andExpect(header().string("Content-Type", containsString("application/problem+json")))
				.andExpect(jsonPath("$.status").value(404)).andExpect(jsonPath("$.detail").value("No brand with id nope"));
	}

	@Test
	void corsAllowsOnlyConfiguredOrigins() throws Exception {
		mvc.perform(get("/brands").header("Origin", "http://localhost:3000"))
				.andExpect(header().string("Access-Control-Allow-Origin", "http://localhost:3000"));
		mvc.perform(get("/brands").header("Origin", "https://evil.example")).andExpect(status().isForbidden());
		mvc.perform(options("/brands").header("Origin", "http://localhost:3000")
				.header("Access-Control-Request-Method", "GET")).andExpect(status().isOk());
	}

	@Test
	void readEndpointsSendCacheControlButErrorsDoNot() throws Exception {
		mvc.perform(get("/brands")).andExpect(header().string("Cache-Control", "public, max-age=300"));
		mvc.perform(get("/outlets").param("bbox", "95,0,120,8"))
				.andExpect(header().string("Cache-Control", "public, max-age=60"));
		mvc.perform(get("/meta")).andExpect(header().string("Cache-Control", "public, max-age=60"));
		mvc.perform(get("/brands/nope")).andExpect(header().doesNotExist("Cache-Control"));
	}
}
