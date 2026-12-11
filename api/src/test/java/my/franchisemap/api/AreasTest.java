package my.franchisemap.api;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;
import org.springframework.jdbc.core.simple.JdbcClient;

@Import(TestcontainersConfiguration.class)
@SpringBootTest
class AreasTest {

	@Autowired
	JdbcClient jdbc;

	@Test
	void all16StatesAndFederalTerritoriesAreLoaded() {
		assertThat(count("SELECT count(*) FROM states")).isEqualTo(16);
		assertThat(count("SELECT count(*) FROM states WHERE population IS NULL OR NOT ST_IsValid(geom)")).isZero();
	}

	@Test
	void all160DistrictsAreLoadedWithPopulationAndEveryStateHasOne() {
		assertThat(count("SELECT count(*) FROM districts")).isEqualTo(160);
		assertThat(count("SELECT count(*) FROM districts WHERE population IS NULL OR NOT ST_IsValid(geom)")).isZero();
		assertThat(count("SELECT count(*) FROM states s WHERE NOT EXISTS (SELECT 1 FROM districts d WHERE d.state_id = s.id)"))
				.isZero();
	}

	@Test
	void totalPopulationIsPlausible() {
		long total = jdbc.sql("SELECT sum(population) FROM states").query(Long.class).single();
		assertThat(total).isBetween(30_000_000L, 40_000_000L);
	}

	@Test
	void knownPointsFallInTheRightDistrict() {
		assertThat(districtAt(101.7118, 3.1528)).isEqualTo("Kuala Lumpur"); // KL Tower
		assertThat(districtAt(110.3593, 1.5535)).isEqualTo("Kuching");
		assertThat(districtAt(116.0735, 5.9804)).isEqualTo("Kota Kinabalu");
		assertThat(districtAt(100.3327, 5.4141)).isEqualTo("Timur Laut"); // George Town
		assertThat(districtAt(101.6869, 2.9264)).isEqualTo("Putrajaya");
	}

	@Test
	void districtsDoNotOverlap() {
		// tolerate boundary slivers (about 0.001 km2), not whole overlapping areas
		assertThat(count("SELECT count(*) FROM districts a JOIN districts b ON a.id < b.id "
				+ "AND ST_Intersects(a.geom, b.geom) WHERE ST_Area(ST_Intersection(a.geom, b.geom)) > 1e-7")).isZero();
	}

	private int count(String sql) {
		return jdbc.sql(sql).query(Integer.class).single();
	}

	private String districtAt(double lng, double lat) {
		return jdbc.sql("SELECT name FROM districts WHERE ST_Contains(geom, ST_SetSRID(ST_MakePoint(:lng, :lat), 4326))")
				.param("lng", lng).param("lat", lat).query(String.class).single();
	}

}
