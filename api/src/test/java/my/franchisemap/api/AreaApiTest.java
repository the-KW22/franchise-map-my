package my.franchisemap.api;

import static org.hamcrest.Matchers.hasSize;
import static org.hamcrest.Matchers.containsString;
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

/** R-1 and R-2: the area statistics view and the /areas endpoints, on three tea outlets, one food outlet and a benchmark. */
@Import(TestcontainersConfiguration.class)
@SpringBootTest
@AutoConfigureMockMvc
class AreaApiTest {

	@Autowired
	MockMvc mvc;

	@Autowired
	JdbcClient jdbc;

	@BeforeEach
	void seed() {
		clean();
		jdbc.sql("INSERT INTO brands (id, name, category, origin, franchise_model, accepting_franchisees, outlet_source) VALUES "
				+ "('zz-tea', 'ZZ Tea', 'beverage', 'local', 'unit_franchise', 'yes', 'locator'), "
				+ "('zz-food', 'ZZ Food', 'food', 'local', 'unit_franchise', 'unknown', 'locator'), "
				+ "('zz-big', 'ZZ Big', 'food', 'international', 'company_owned', 'no', 'locator')").update();
		outlet("zz-tea", "1", 101.7118, 3.1528, "open");   // KL Tower, Kuala Lumpur
		outlet("zz-tea", "2", 101.7200, 3.1600, "open");   // Kuala Lumpur
		outlet("zz-tea", "3", 101.7150, 3.1550, "closed"); // closed: never counted
		outlet("zz-tea", "4", 110.3593, 1.5535, "open");   // Kuching, Sarawak
		outlet("zz-big", "1", 101.7118, 3.1528, "open");   // benchmark brand in Kuala Lumpur
		refresh();
	}

	@AfterEach
	void clean() {
		jdbc.sql("DELETE FROM outlets WHERE brand_id LIKE 'zz-%'").update();
		jdbc.sql("DELETE FROM brands WHERE id LIKE 'zz-%'").update();
		refresh();
	}

	private void refresh() {
		jdbc.sql("REFRESH MATERIALIZED VIEW area_brand_counts").update();
	}

	private void outlet(String brand, String ref, double lng, double lat, String status) {
		jdbc.sql("INSERT INTO outlets (id, brand_id, name, state_id, district_id, geom, source, source_ref, first_seen, last_seen, status) "
				+ "SELECT :id, :brand, :name, d.state_id, d.id, p.g, 'locator', :ref, current_date, current_date, :status "
				+ "FROM (SELECT ST_SetSRID(ST_MakePoint(:lng, :lat), 4326) AS g) p "
				+ "JOIN districts d ON ST_Contains(d.geom, p.g)")
				.param("id", brand + ":" + ref).param("brand", brand).param("name", brand + " " + ref)
				.param("lng", lng).param("lat", lat).param("ref", ref).param("status", status).update();
	}

	@Test
	void statesListHasCountsAndPer100kAndOnlyCountsOpenOutlets() throws Exception {
		mvc.perform(get("/areas")).andExpect(status().isOk()).andExpect(jsonPath("$", hasSize(16)))
				.andExpect(jsonPath("$[?(@.slug=='kuala-lumpur')].outlets").value(3))
				.andExpect(jsonPath("$[?(@.slug=='kuala-lumpur')].brandsPresent").value(2))
				.andExpect(jsonPath("$[?(@.slug=='sarawak')].outlets").value(1))
				.andExpect(jsonPath("$[?(@.slug=='perlis')].outlets").value(0));
	}

	@Test
	void stateDetailListsBrandsPresentMissingAndPerCapita() throws Exception {
		Long population = jdbc.sql("SELECT population FROM states WHERE slug = 'kuala-lumpur'").query(Long.class).single();
		double expected = Math.round(2 * 100000.0 / population * 100) / 100.0;
		mvc.perform(get("/areas/kuala-lumpur")).andExpect(status().isOk()).andExpect(jsonPath("$.level").value("state"))
				.andExpect(jsonPath("$.population").value(population))
				.andExpect(jsonPath("$.brands", hasSize(2)))
				.andExpect(jsonPath("$.brands[0].id").value("zz-tea"))
				.andExpect(jsonPath("$.brands[0].outlets").value(2))
				.andExpect(jsonPath("$.brands[0].outletsPer100k").value(expected))
				// zz-food accepts "unknown" and is absent; zz-big is a benchmark so it is never "missing"
				.andExpect(jsonPath("$.missingBrands[?(@.id=='zz-food')]", hasSize(1)))
				.andExpect(jsonPath("$.missingBrands[?(@.id=='zz-tea')]", hasSize(0)))
				.andExpect(jsonPath("$.missingBrands[?(@.id=='zz-big')]", hasSize(0)));
	}

	@Test
	void brandsMissingExcludesBenchmarksAndCountsFranchisableBrandsAbsent() throws Exception {
		Integer franchisable = jdbc.sql("SELECT count(*) FROM brands WHERE accepting_franchisees <> 'no'")
				.query(Integer.class).single();
		mvc.perform(get("/areas/perlis")).andExpect(jsonPath("$.brandsMissing").value(franchisable))
				.andExpect(jsonPath("$.brands", hasSize(0)));
		mvc.perform(get("/areas/sarawak")).andExpect(jsonPath("$.brandsMissing").value(franchisable - 1));
	}

	@Test
	void districtsListAndDetail() throws Exception {
		mvc.perform(get("/areas").param("level", "district").param("state", "kuala-lumpur"))
				.andExpect(status().isOk()).andExpect(jsonPath("$", hasSize(1)))
				.andExpect(jsonPath("$[0].slug").value("kuala-lumpur"))
				.andExpect(jsonPath("$[0].stateSlug").value("kuala-lumpur")).andExpect(jsonPath("$[0].outlets").value(3));
		mvc.perform(get("/areas").param("level", "district")).andExpect(jsonPath("$", hasSize(160)));
		mvc.perform(get("/areas/sarawak/kuching")).andExpect(status().isOk())
				.andExpect(jsonPath("$.level").value("district")).andExpect(jsonPath("$.stateName").value("Sarawak"))
				.andExpect(jsonPath("$.brands[0].id").value("zz-tea"));
	}

	@Test
	void unknownAreasAndBadParametersAreProblemDetails() throws Exception {
		mvc.perform(get("/areas/nowhere")).andExpect(status().isNotFound())
				.andExpect(jsonPath("$.detail").value("No state with id nowhere"));
		mvc.perform(get("/areas/sarawak/nowhere")).andExpect(status().isNotFound());
		mvc.perform(get("/areas").param("level", "town")).andExpect(status().isBadRequest());
		mvc.perform(get("/areas").param("state", "sarawak")).andExpect(status().isBadRequest());
	}

	@Test
	void areaStatsAreOnlyAsFreshAsTheLastRefresh() throws Exception {
		outlet("zz-food", "1", 101.7118, 3.1528, "open");
		mvc.perform(get("/areas/kuala-lumpur")).andExpect(jsonPath("$.outlets").value(3));
		refresh();
		mvc.perform(get("/areas/kuala-lumpur")).andExpect(jsonPath("$.outlets").value(4));
	}

	@Test
	void areasAreCachedButErrorsAreNot() throws Exception {
		mvc.perform(get("/areas")).andExpect(header().string("Cache-Control", "public, max-age=300"));
		mvc.perform(get("/areas/nowhere")).andExpect(header().doesNotExist("Cache-Control"));
		mvc.perform(get("/v3/api-docs")).andExpect(org.springframework.test.web.servlet.result.MockMvcResultMatchers
				.content().string(containsString("/areas/{state}/{district}")));
	}
}
