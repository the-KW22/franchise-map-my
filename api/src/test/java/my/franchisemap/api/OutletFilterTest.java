package my.franchisemap.api;

import static org.hamcrest.Matchers.containsInAnyOrder;
import static org.hamcrest.Matchers.hasSize;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.stream.Collectors;
import java.util.stream.IntStream;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Import;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.test.web.servlet.MockMvc;

/** The state, accepting_franchisees and multi-brand filters shared by the outlet endpoints. */
@Import(TestcontainersConfiguration.class)
@SpringBootTest
@AutoConfigureMockMvc
class OutletFilterTest {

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
				+ "('zz-food', 'ZZ Food', 'food', 'local', 'unit_franchise', 'no', 'locator'), "
				+ "('zz-gym', 'ZZ Gym', 'fitness', 'local', 'unit_franchise', 'unknown', 'locator')").update();
		outlet("zz-tea", "1", 101.7118, 3.1528, "kuala-lumpur");
		outlet("zz-food", "1", 101.7200, 3.1600, "kuala-lumpur");
		outlet("zz-food", "2", 110.3593, 1.5535, "sarawak");
		outlet("zz-gym", "1", 110.3600, 1.5540, "sarawak");
	}

	@AfterEach
	void clean() {
		jdbc.sql("DELETE FROM outlets WHERE brand_id LIKE 'zz-%'").update();
		jdbc.sql("DELETE FROM brands WHERE id LIKE 'zz-%'").update();
	}

	private void outlet(String brand, String ref, double lng, double lat, String state) {
		jdbc.sql("INSERT INTO outlets (id, brand_id, name, state_id, geom, source, source_ref, first_seen, last_seen, status) "
				+ "VALUES (:id, :brand, :name, (SELECT id FROM states WHERE slug = :state), "
				+ "ST_SetSRID(ST_MakePoint(:lng, :lat), 4326), 'locator', :ref, current_date, current_date, 'open')")
				.param("id", brand + ":" + ref).param("brand", brand).param("name", brand + " " + ref)
				.param("state", state).param("lng", lng).param("lat", lat).param("ref", ref).update();
	}

	@Test
	void brandAcceptsCommaSeparatedIds() throws Exception {
		mvc.perform(get("/outlets").param("bbox", WORLD).param("brand", "zz-tea,zz-gym")).andExpect(status().isOk())
				.andExpect(jsonPath("$.features", hasSize(2)))
				.andExpect(jsonPath("$.features[*].properties.id", containsInAnyOrder("zz-tea:1", "zz-gym:1")));
	}

	@Test
	void stateFiltersBySlug() throws Exception {
		mvc.perform(get("/outlets").param("bbox", WORLD).param("state", "sarawak")).andExpect(status().isOk())
				.andExpect(jsonPath("$.features", hasSize(2)))
				.andExpect(jsonPath("$.features[*].properties.state", containsInAnyOrder("sarawak", "sarawak")));
	}

	@Test
	void acceptingFranchiseesYesKeepsOnlyZzTea() throws Exception {
		mvc.perform(get("/outlets").param("bbox", WORLD).param("accepting_franchisees", "yes"))
				.andExpect(status().isOk()).andExpect(jsonPath("$.features", hasSize(1)))
				.andExpect(jsonPath("$.features[0].properties.brandId").value("zz-tea"));
	}

	@Test
	void filtersCombine() throws Exception {
		mvc.perform(get("/outlets").param("bbox", WORLD).param("state", "sarawak").param("brand", "zz-food,zz-tea"))
				.andExpect(status().isOk()).andExpect(jsonPath("$.features", hasSize(1)))
				.andExpect(jsonPath("$.features[0].properties.id").value("zz-food:2"));
	}

	@Test
	void unknownStateIs400() throws Exception {
		mvc.perform(get("/outlets").param("bbox", WORLD).param("state", "narnia")).andExpect(status().isBadRequest());
	}

	@Test
	void acceptingFranchiseesInvalidIs400() throws Exception {
		mvc.perform(get("/outlets").param("bbox", WORLD).param("accepting_franchisees", "maybe"))
				.andExpect(status().isBadRequest());
	}

	@Test
	void tooManyBrandsIs400() throws Exception {
		String ids = IntStream.range(0, 21).mapToObj(i -> "b" + i).collect(Collectors.joining(","));
		mvc.perform(get("/outlets").param("bbox", WORLD).param("brand", ids)).andExpect(status().isBadRequest());
	}

	@Test
	void nearAlsoHonoursNewFilters() throws Exception {
		mvc.perform(get("/outlets/near").param("lat", "1.5535").param("lng", "110.3593").param("radius_km", "5")
				.param("brand", "zz-gym")).andExpect(status().isOk()).andExpect(jsonPath("$.features", hasSize(1)))
				.andExpect(jsonPath("$.features[0].properties.id").value("zz-gym:1"));
		mvc.perform(get("/outlets/near").param("lat", "1.5535").param("lng", "110.3593").param("radius_km", "5")
				.param("state", "kuala-lumpur")).andExpect(status().isOk()).andExpect(jsonPath("$.features", hasSize(0)));
	}
}
