package my.franchisemap.api;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

/**
 * Outlets as GeoJSON. Only open outlets are served. {@code approximate} is present (true) only when the pin is the
 * building, street or postcode area near the outlet rather than its own address.
 */
@RestController
class OutletController {

	record Point(String type, List<Double> coordinates) {
	}

	@JsonInclude(JsonInclude.Include.NON_NULL)
	record Props(String id, String brandId, String name, String address, String postcode, String city, String state,
			String sourceUrl, Double distanceKm, Boolean approximate) {
	}

	record Feature(String type, Point geometry, Props properties) {
	}

	/** GeoJSON FeatureCollection; {@code truncated} is true when the result was cut at the limit. */
	record OutletCollection(String type, List<Feature> features, boolean truncated) {
	}

	static final int MAX_RESULTS = 2000;
	static final double MAX_RADIUS_KM = 20;

	private final JdbcClient jdbc;

	OutletController(JdbcClient jdbc) {
		this.jdbc = jdbc;
	}

	/** bbox is minLng,minLat,maxLng,maxLat. Uses the GiST index through the && operator. */
	@GetMapping("/outlets")
	OutletCollection inBox(@RequestParam String bbox, @RequestParam(required = false) String brand,
			@RequestParam(required = false) String category, @RequestParam(required = false) String state,
			@RequestParam(name = "accepting_franchisees", required = false) String accepting,
			@RequestParam(defaultValue = "" + MAX_RESULTS) int limit) {
		double[] b = parseBbox(bbox);
		int cap = checkLimit(limit);
		var filter = OutletFilter.of(jdbc, brand, category, state, accepting);
		var rows = filter.bind(jdbc.sql(SELECT + """
				WHERE o.geom && ST_MakeEnvelope(:minLng, :minLat, :maxLng, :maxLat, 4326)
				  AND o.status = 'open'
				""" + OutletFilter.WHERE + """
				ORDER BY o.id
				LIMIT :fetch
				""")).param("minLng", b[0]).param("minLat", b[1]).param("maxLng", b[2]).param("maxLat", b[3])
				.param("fetch", cap + 1).query(OutletController::row).list();
		return collection(rows, cap);
	}

	@GetMapping("/outlets/near")
	OutletCollection near(@RequestParam double lat, @RequestParam double lng,
			@RequestParam("radius_km") double radiusKm, @RequestParam(required = false) String brand,
			@RequestParam(required = false) String category, @RequestParam(required = false) String state,
			@RequestParam(name = "accepting_franchisees", required = false) String accepting,
			@RequestParam(defaultValue = "" + MAX_RESULTS) int limit) {
		if (!(lat >= -90 && lat <= 90) || !(lng >= -180 && lng <= 180)) {
			throw bad("lat must be within -90..90 and lng within -180..180");
		}
		if (!(radiusKm > 0 && radiusKm <= MAX_RADIUS_KM)) {
			throw bad("radius_km must be greater than 0 and at most " + MAX_RADIUS_KM);
		}
		int cap = checkLimit(limit);
		var filter = OutletFilter.of(jdbc, brand, category, state, accepting);
		// The envelope prefilter lets the GiST index do the work; one degree is at least ~100 km here.
		var rows = filter.bind(jdbc.sql("""
				SELECT o.id, o.brand_id, o.name, o.address, o.postcode, o.city, s.slug AS state, o.source_url,
				       o.location_approximate, ST_X(o.geom) AS lng, ST_Y(o.geom) AS lat,
				       ST_Distance(o.geom::geography, q.pt::geography) / 1000 AS distance_km
				FROM (SELECT ST_SetSRID(ST_MakePoint(:lng, :lat), 4326) AS pt) q
				JOIN outlets o ON o.geom && ST_Expand(q.pt, :deg)
				             AND ST_DWithin(o.geom::geography, q.pt::geography, :meters)
				JOIN brands b ON b.id = o.brand_id
				LEFT JOIN states s ON s.id = o.state_id
				WHERE o.status = 'open'
				""" + OutletFilter.WHERE + """
				ORDER BY distance_km, o.id
				LIMIT :fetch
				""")).param("lng", lng).param("lat", lat).param("deg", radiusKm / 100).param("meters", radiusKm * 1000)
				.param("fetch", cap + 1).query(OutletController::row).list();
		return collection(rows, cap);
	}

	private static final String SELECT = """
			SELECT o.id, o.brand_id, o.name, o.address, o.postcode, o.city, s.slug AS state, o.source_url,
			       o.location_approximate, ST_X(o.geom) AS lng, ST_Y(o.geom) AS lat
			FROM outlets o
			JOIN brands b ON b.id = o.brand_id
			LEFT JOIN states s ON s.id = o.state_id
			""";

	private static Feature row(java.sql.ResultSet rs, int n) throws java.sql.SQLException {
		Double distance = hasColumn(rs, "distance_km") ? Math.round(rs.getDouble("distance_km") * 100) / 100.0 : null;
		var props = new Props(rs.getString("id"), rs.getString("brand_id"), rs.getString("name"), rs.getString("address"),
				rs.getString("postcode"), rs.getString("city"), rs.getString("state"), rs.getString("source_url"), distance,
				rs.getBoolean("location_approximate") ? Boolean.TRUE : null);
		return new Feature("Feature", new Point("Point", List.of(rs.getDouble("lng"), rs.getDouble("lat"))), props);
	}

	private static boolean hasColumn(java.sql.ResultSet rs, String name) throws java.sql.SQLException {
		var md = rs.getMetaData();
		for (int i = 1; i <= md.getColumnCount(); i++) {
			if (name.equalsIgnoreCase(md.getColumnLabel(i))) {
				return true;
			}
		}
		return false;
	}

	/** Rows were fetched with one extra to tell whether the cap cut the result. */
	private static OutletCollection collection(List<Feature> rows, int cap) {
		boolean truncated = rows.size() > cap;
		return new OutletCollection("FeatureCollection", truncated ? rows.subList(0, cap) : rows, truncated);
	}

	private static int checkLimit(int limit) {
		if (limit < 1 || limit > MAX_RESULTS) {
			throw bad("limit must be between 1 and " + MAX_RESULTS);
		}
		return limit;
	}

	static double[] parseBbox(String bbox) {
		String[] parts = bbox.split(",");
		if (parts.length != 4) {
			throw bad("bbox must be minLng,minLat,maxLng,maxLat");
		}
		double[] v = new double[4];
		try {
			for (int i = 0; i < 4; i++) {
				v[i] = Double.parseDouble(parts[i].trim());
			}
		}
		catch (NumberFormatException e) {
			throw bad("bbox values must be numbers");
		}
		boolean ok = v[0] >= -180 && v[2] <= 180 && v[1] >= -90 && v[3] <= 90 && v[0] < v[2] && v[1] < v[3];
		if (!ok) {
			throw bad("bbox must satisfy minLng < maxLng, minLat < maxLat, within -180..180 and -90..90");
		}
		return v;
	}

	static ResponseStatusException bad(String msg) {
		return new ResponseStatusException(HttpStatus.BAD_REQUEST, msg);
	}
}
