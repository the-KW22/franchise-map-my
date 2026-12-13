import { describe, expect, it } from "vitest";
import { formatDate, formatMoneyRange, formatRoyalty, sourceTypeLabel, statusOf } from "./brandFormat";

describe("brandFormat", () => {
  it("formatsRangesAndSingleValues", () => {
    expect(formatMoneyRange(800000, 1000000)).toBe("RM800,000 – RM1,000,000");
    expect(formatMoneyRange(150000, 150000)).toBe("RM150,000");
    expect(formatMoneyRange(undefined, 50000)).toBe("RM50,000");
  });

  it("returnsEmptyWhenNothingIsKnown", () => {
    expect(formatMoneyRange()).toBe("");
    expect(formatRoyalty()).toBe("");
  });

  it("keepsAZeroRoyalty", () => {
    expect(formatRoyalty(0)).toBe("0% of gross sales");
    expect(formatRoyalty(4)).toBe("4% of gross sales");
  });

  it("mapsAcceptingFranchiseesToAStatus", () => {
    expect(statusOf({ acceptingFranchisees: "yes" }).tone).toBe("open");
    expect(statusOf({ acceptingFranchisees: "no" }).tone).toBe("benchmark");
    expect(statusOf({ acceptingFranchisees: "unknown" }).tone).toBe("unknown");
    expect(statusOf({}).tone).toBe("unknown");
  });

  it("labelsSourceTypes", () => {
    expect(sourceTypeLabel("official")).toBe("the brand's own site");
    expect(sourceTypeLabel("blog")).toBe("a blog");
    expect(sourceTypeLabel()).toBe("a public source");
  });

  it("formatsDatesInMalaysiaTimeAndIgnoresBadOnes", () => {
    expect(formatDate("2026-12-11")).toBe("11 Dec 2026");
    expect(formatDate("nope")).toBe("");
    expect(formatDate()).toBe("");
  });
});
