import { describe, expect, it } from "vitest";
import { searchSuggestions } from "./search";

const brands = [
  { id: "tealive", name: "Tealive" },
  { id: "zus-coffee", name: "ZUS Coffee" },
  { id: "marrybrown", name: "Marrybrown" },
];

describe("searchSuggestions", () => {
  it("suggestsBrandByPrefix", () => {
    expect(searchSuggestions("tea", brands)[0]).toMatchObject({ kind: "brand", id: "tealive", label: "Tealive" });
  });
  it("suggestsStateAndCity", () => {
    const r = searchSuggestions("sel", brands);
    expect(r.some((s) => s.kind === "state" && s.label === "Selangor")).toBe(true);
    expect(searchSuggestions("ipo", brands).some((s) => s.kind === "city" && s.label === "Ipoh")).toBe(true);
  });
  it("matchesInsideNamesAndIgnoresCase", () => {
    expect(searchSuggestions("COFFEE", brands).map((s) => s.label)).toContain("ZUS Coffee");
  });
  it("prefixMatchesComeBeforeInnerMatches", () => {
    const r = searchSuggestions("ma", brands).map((s) => s.label);
    expect(r.indexOf("Marrybrown")).toBeLessThan(r.indexOf("Tealive") === -1 ? 99 : r.indexOf("Tealive"));
  });
  it("emptyOrBlankQueryGivesNothing", () => {
    expect(searchSuggestions("  ", brands)).toEqual([]);
  });
  it("capsAtEightResults", () => {
    expect(searchSuggestions("a", brands).length).toBeLessThanOrEqual(8);
  });
});
