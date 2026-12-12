import { describe, expect, it } from "vitest";
import { parseUrlState, toUrlParams, type Filters, type View } from "./filters";

const known = { brands: ["tealive", "zus"], states: ["selangor", "sarawak"] };

describe("url state", () => {
  it("roundTripsFiltersAndView", () => {
    const filters: Filters = { brands: ["tealive", "zus"], category: "Beverage", state: "selangor", open: true };
    const view: View = { lat: 3.139, lng: 101.6869, z: 11.25 };
    const params = toUrlParams(filters, view);
    expect(params.get("brand")).toBe("tealive,zus");
    expect(params.get("open")).toBe("1");
    const parsed = parseUrlState(new URLSearchParams(params.toString()), known);
    expect(parsed.filters).toEqual(filters);
    expect(parsed.view).toEqual(view);
  });

  it("dropsUnknownBrandAndState", () => {
    const { filters } = parseUrlState(new URLSearchParams("brand=tealive,nope&state=xx&open=1"), known);
    expect(filters).toEqual({ brands: ["tealive"], category: undefined, state: undefined, open: true });
  });

  it("keepsEverythingWhenNothingIsKnownYet", () => {
    const { filters } = parseUrlState(new URLSearchParams("brand=a,b&state=s"), {});
    expect(filters.brands).toEqual(["a", "b"]);
    expect(filters.state).toBe("s");
  });

  it("ignoresNonNumericZoom", () => {
    expect(parseUrlState(new URLSearchParams("lat=3&lng=101&z=abc"), known).view).toBeUndefined();
  });

  it("ignoresOutOfRangeCoordinates", () => {
    expect(parseUrlState(new URLSearchParams("lat=95&lng=101&z=5"), known).view).toBeUndefined();
  });

  it("emptyParamsGiveDefaults", () => {
    const parsed = parseUrlState(new URLSearchParams(""), known);
    expect(parsed.filters).toEqual({ brands: [], category: undefined, state: undefined, open: false });
    expect(parsed.view).toBeUndefined();
  });

  it("omitsDefaultsFromTheUrl", () => {
    expect(toUrlParams({ brands: [], open: false }, { lat: 4, lng: 102, z: 6 }).has("brand")).toBe(false);
    expect(toUrlParams({ brands: [], open: false }, { lat: 4, lng: 102, z: 6 }).has("open")).toBe(false);
  });
});
