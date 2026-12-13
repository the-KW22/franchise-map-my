import { describe, expect, it } from "vitest";
import type { Brand } from "./api";
import { sortBrands } from "./brandSort";

const b = (o: Partial<Brand>): Brand => ({ id: o.name?.toLowerCase(), outletCount: 0, ...o });
const names = (l: Brand[]) => l.map((x) => x.name);

const list = [
  b({ name: "B", franchiseFeeMin: 150000, franchiseFeeMax: 150000, acceptingFranchisees: "no", outletCount: 10 }),
  b({ name: "A", acceptingFranchisees: "yes", outletCount: 500 }),
  b({ name: "C", franchiseFeeMax: 50000, acceptingFranchisees: "unknown", outletCount: 5 }),
];

describe("sortBrands", () => {
  it("sortsByNameIgnoringCase", () => {
    expect(names(sortBrands([b({ name: "b" }), b({ name: "A" })], "name", "asc"))).toEqual(["A", "b"]);
  });

  it("putsMissingValuesLastInBothDirections", () => {
    expect(names(sortBrands(list, "fee", "asc"))).toEqual(["C", "B", "A"]);
    expect(names(sortBrands(list, "fee", "desc"))).toEqual(["B", "C", "A"]);
  });

  it("sortsNumbersNumerically", () => {
    expect(names(sortBrands(list, "outlets", "desc"))).toEqual(["A", "B", "C"]);
  });

  it("sortsOpenFirstThenUnknownThenNo", () => {
    expect(names(sortBrands(list, "open", "asc"))).toEqual(["A", "C", "B"]);
  });

  it("doesNotChangeTheInput", () => {
    const copy = [...list];
    sortBrands(list, "outlets", "asc");
    expect(list).toEqual(copy);
  });

  it("keepsAZeroRoyaltyAheadOfMissing", () => {
    const l = [b({ name: "X" }), b({ name: "Y", royaltyPct: 0 })];
    expect(names(sortBrands(l, "royalty", "asc"))).toEqual(["Y", "X"]);
  });
});
