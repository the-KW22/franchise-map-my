package my.franchisemap.api;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.util.List;

/** A brand row plus its open-outlet count. {@code stateCounts} is only filled on the detail endpoint. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public record Brand(
		String id,
		String name,
		String category,
		String description,
		String origin,
		String franchiseModel,
		String acceptingFranchisees,
		String franchisorCompany,
		String website,
		String franchiseUrl,
		BigDecimal franchiseFeeMin,
		BigDecimal franchiseFeeMax,
		BigDecimal initialCapitalMin,
		BigDecimal initialCapitalMax,
		BigDecimal royaltyPct,
		String costSourceUrl,
		LocalDate costAsOf,
		String costSourceType,
		String costQuotedText,
		String outletSource,
		OffsetDateTime lastRefreshed,
		long outletCount,
		List<StateCount> stateCounts) {

	public record StateCount(String slug, String name, long outlets) {
	}

	Brand withStateCounts(List<StateCount> counts) {
		return new Brand(id, name, category, description, origin, franchiseModel, acceptingFranchisees, franchisorCompany, website,
				franchiseUrl, franchiseFeeMin, franchiseFeeMax, initialCapitalMin, initialCapitalMax, royaltyPct,
				costSourceUrl, costAsOf, costSourceType, costQuotedText, outletSource, lastRefreshed, outletCount, counts);
	}
}
