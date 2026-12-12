package my.franchisemap.api;

import java.util.List;
import java.util.Map;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/** Open outlets grouped into grid cells, for the zoomed-out map. */
@RestController
class ClusterController {

	record Cluster(String type, OutletController.Point geometry, Map<String, Object> properties) {
	}

	record ClusterCollection(String type, List<Cluster> features) {
	}

	static final int MAX_ZOOM = 22;

	private final JdbcClient jdbc;

	ClusterController(JdbcClient jdbc) {
		this.jdbc = jdbc;
	}

	/**
	 * Cell size is 112.5 / 2^zoom degrees, about 80 px on screen at that zoom (a 256 px tile spans 360 / 2^zoom).
	 * Each cell becomes one point at the average position of its outlets.
	 */
	@GetMapping("/outlets/clusters")
	ClusterCollection clusters(@RequestParam String bbox, @RequestParam int zoom,
			@RequestParam(required = false) String brand, @RequestParam(required = false) String category,
			@RequestParam(required = false) String state,
			@RequestParam(name = "accepting_franchisees", required = false) String accepting) {
		double[] b = OutletController.parseBbox(bbox);
		if (zoom < 0 || zoom > MAX_ZOOM) {
			throw OutletController.bad("zoom must be between 0 and " + MAX_ZOOM);
		}
		var filter = OutletFilter.of(jdbc, brand, category, state, accepting);
		double cell = 112.5 / Math.pow(2, zoom);
		var rows = filter.bind(jdbc.sql("""
				SELECT count(*) AS n, avg(ST_X(o.geom)) AS lng, avg(ST_Y(o.geom)) AS lat
				FROM outlets o
				JOIN brands b ON b.id = o.brand_id
				LEFT JOIN states s ON s.id = o.state_id
				WHERE o.geom && ST_MakeEnvelope(:minLng, :minLat, :maxLng, :maxLat, 4326)
				  AND o.status = 'open'
				""" + OutletFilter.WHERE + """
				GROUP BY ST_SnapToGrid(o.geom, :cell)
				ORDER BY n DESC, lng, lat
				LIMIT :max
				""")).param("minLng", b[0]).param("minLat", b[1]).param("maxLng", b[2]).param("maxLat", b[3])
				.param("cell", cell).param("max", OutletController.MAX_RESULTS)
				.query((rs, i) -> new Cluster("Feature",
						new OutletController.Point("Point", List.of(round(rs.getDouble("lng")), round(rs.getDouble("lat")))),
						Map.<String, Object>of("count", rs.getLong("n"))))
				.list();
		return new ClusterCollection("FeatureCollection", rows);
	}

	private static double round(double v) {
		return Math.round(v * 1e6) / 1e6;
	}
}
