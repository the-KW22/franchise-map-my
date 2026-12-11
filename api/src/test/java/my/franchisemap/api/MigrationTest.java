package my.franchisemap.api;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.jdbc.core.simple.JdbcClient;

@Import(TestcontainersConfiguration.class)
@SpringBootTest
class MigrationTest {

	@Autowired
	JdbcClient jdbc;

	@Test
	void migrationsApplyOnStartupAndPostgisIsAvailable() {
		Integer failed = jdbc.sql("SELECT count(*) FROM flyway_schema_history WHERE success = false")
				.query(Integer.class).single();
		Integer applied = jdbc.sql("SELECT count(*) FROM flyway_schema_history WHERE success = true")
				.query(Integer.class).single();
		String postgis = jdbc.sql("SELECT postgis_version()").query(String.class).single();

		assertThat(failed).isZero();
		assertThat(applied).isPositive();
		assertThat(postgis).isNotBlank();
	}

	@Test
	void schemaHasAllTablesAndSpatialIndexes() {
		var tables = jdbc.sql("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
				.query(String.class).list();
		assertThat(tables).contains("brands", "outlets", "states", "districts", "staging_outlets",
				"geocode_cache", "pipeline_runs");

		var gist = jdbc.sql("SELECT tablename FROM pg_indexes WHERE schemaname = 'public' AND indexdef LIKE '%USING gist%'")
				.query(String.class).list();
		assertThat(gist).contains("outlets", "states", "districts", "staging_outlets");
	}

	@Test
	void constraintsRejectBadData() {
		jdbc.sql("INSERT INTO brands (id, name, category, origin, franchise_model, outlet_source) "
				+ "VALUES ('tealive', 'Tealive', 'beverage', 'local', 'unit_franchise', 'locator')").update();

		// unknown enum value
		assertThatThrownBy(() -> jdbc.sql("INSERT INTO brands (id, name, category, origin, franchise_model, outlet_source) "
				+ "VALUES ('x', 'X', 'c', 'mars', 'unit_franchise', 'locator')").update())
				.isInstanceOf(DataIntegrityViolationException.class);

		// outlet id must be "{brand}:{source_ref}"
		assertThatThrownBy(() -> jdbc.sql("INSERT INTO outlets (id, brand_id, name, geom, source, source_ref, first_seen, last_seen) "
				+ "VALUES ('wrong', 'tealive', 'Outlet', ST_SetSRID(ST_MakePoint(101.7, 3.1), 4326), 'locator', '1', "
				+ "current_date, current_date)").update())
				.isInstanceOf(DataIntegrityViolationException.class);

		int rows = jdbc.sql("INSERT INTO outlets (id, brand_id, name, geom, source, source_ref, first_seen, last_seen) "
				+ "VALUES ('tealive:1', 'tealive', 'Outlet', ST_SetSRID(ST_MakePoint(101.7, 3.1), 4326), 'locator', '1', "
				+ "current_date, current_date)").update();
		assertThat(rows).isEqualTo(1);
	}

}
