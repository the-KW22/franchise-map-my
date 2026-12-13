package my.franchisemap.api;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.math.BigDecimal;
import java.util.List;

/**
 * One row of the {@code area_stats} view. {@code brands} and {@code missingBrands} are only filled on the
 * detail endpoints; {@code stateSlug} and {@code stateName} only for districts.
 */
@JsonInclude(JsonInclude.Include.NON_NULL)
public record Area(
		String level,
		String slug,
		String name,
		String stateSlug,
		String stateName,
		Long population,
		int outlets,
		int brandsPresent,
		int brandsMissing,
		BigDecimal outletsPer100k,
		List<BrandCount> brands,
		List<MissingBrand> missingBrands) {

	/** A brand present in the area, with its open-outlet count and per-100k figure (null without population). */
	public record BrandCount(String id, String name, String category, String acceptingFranchisees, int outlets,
			BigDecimal outletsPer100k) {
	}

	/** A brand that accepts (or may accept) franchisees but has no open outlet in the area. */
	public record MissingBrand(String id, String name, String category, String acceptingFranchisees) {
	}

	Area withBrands(List<BrandCount> present, List<MissingBrand> missing) {
		return new Area(level, slug, name, stateSlug, stateName, population, outlets, brandsPresent, brandsMissing,
				outletsPer100k, present, missing);
	}
}
