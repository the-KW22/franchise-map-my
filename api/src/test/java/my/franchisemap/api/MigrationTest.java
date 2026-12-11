package my.franchisemap.api;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;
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

}
