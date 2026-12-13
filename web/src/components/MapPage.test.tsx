import { act, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

/* eslint-disable @typescript-eslint/no-explicit-any */
const h = vi.hoisted(() => ({ map: null as any }));
vi.mock("./MapView", () => ({
  MapView: (p: any) => {
    h.map = p;
    return <div data-testid="map" data-filters={JSON.stringify(p.filters)} />;
  },
}));
const api = vi.hoisted(() => ({ getBrands: vi.fn(), getNear: vi.fn(), getMeta: vi.fn() }));
vi.mock("@/lib/api", async (orig) => ({ ...(await orig<typeof import("@/lib/api")>()), ...api }));

import { MapPage } from "./MapPage";

const brands = [
  { id: "tealive", name: "Tealive", category: "Beverage" },
  { id: "mart", name: "Mart", category: "Convenience store" },
];
const filtersShown = () => JSON.parse(screen.getByTestId("map").getAttribute("data-filters")!);

async function mount(search = "") {
  window.history.replaceState(null, "", `/${search}`);
  render(<MapPage />);
  await act(async () => {});
}

beforeEach(() => {
  api.getBrands.mockResolvedValue(brands);
  api.getMeta.mockResolvedValue({ lastSuccessfulRun: { finishedAt: "2026-12-14T01:30:00Z" } });
  api.getNear.mockResolvedValue({ type: "FeatureCollection", features: [], truncated: false });
  vi.stubGlobal("matchMedia", (q: string) => ({ matches: true, media: q, addEventListener() {}, removeEventListener() {} }));
});
afterEach(() => { vi.unstubAllGlobals(); Object.defineProperty(navigator, "geolocation", { value: undefined, configurable: true }); });

describe("MapPage", () => {
  it("passesTheLastRunDateToTheMap", async () => {
    await mount();
    expect(h.map.dataUpdated).toBe("2026-12-14T01:30:00Z");
  });

  it("loadsFiltersFromTheUrl", async () => {
    await mount("?brand=tealive&state=selangor&open=1");
    expect(filtersShown()).toMatchObject({ brands: ["tealive"], state: "selangor", open: true });
  });

  it("unknownBrandInUrlIsIgnored", async () => {
    await mount("?brand=tealive,nope&z=abc&lat=x");
    expect(filtersShown().brands).toEqual(["tealive"]);
  });

  it("filtersAreWrittenToTheUrl", async () => {
    await mount();
    await act(async () => h.map.onViewChange({ lat: 3.1, lng: 101.7, z: 9 }));
    fireEvent.click(screen.getByRole("button", { name: /Open to franchisees/ }));
    await act(async () => {});
    expect(window.location.search).toContain("open=1");
    expect(window.location.search).toContain("z=9");
  });

  it("searchingForABrandAddsAFilter", async () => {
    await mount();
    fireEvent.change(screen.getByRole("combobox"), { target: { value: "tea" } });
    fireEvent.click(screen.getByRole("option", { name: /Tealive/ }));
    expect(filtersShown().brands).toEqual(["tealive"]);
  });

  it("outsideMalaysiaDoesNotMoveMap", async () => {
    Object.defineProperty(navigator, "geolocation", {
      configurable: true,
      value: { getCurrentPosition: (ok: any) => ok({ coords: { latitude: 51.5, longitude: -0.12 } }) },
    });
    await mount();
    fireEvent.click(screen.getByRole("button", { name: /Near me/ }));
    await act(async () => {});
    expect(screen.getByText("You appear to be outside Malaysia")).toBeInTheDocument();
    expect(h.map.flyTo).toBeUndefined();
    expect(api.getNear).not.toHaveBeenCalled();
  });

  it("insideMalaysiaFliesAndReportsNearbyCount", async () => {
    api.getNear.mockResolvedValue({ type: "FeatureCollection", features: [{}, {}, {}], truncated: false });
    Object.defineProperty(navigator, "geolocation", {
      configurable: true,
      value: { getCurrentPosition: (ok: any) => ok({ coords: { latitude: 3.139, longitude: 101.687 } }) },
    });
    await mount();
    fireEvent.click(screen.getByRole("button", { name: /Near me/ }));
    await act(async () => {});
    expect(h.map.flyTo).toMatchObject({ lat: 3.139, lng: 101.687, z: 14 });
    expect(screen.getByText("3 outlets within 5 km")).toBeInTheDocument();
  });

  it("showsMessageWhenNearbyLookupFails", async () => {
    api.getNear.mockRejectedValue(new Error("boom"));
    Object.defineProperty(navigator, "geolocation", {
      configurable: true,
      value: { getCurrentPosition: (ok: any) => ok({ coords: { latitude: 3.139, longitude: 101.687 } }) },
    });
    await mount();
    fireEvent.click(screen.getByRole("button", { name: /Near me/ }));
    await act(async () => {});
    expect(h.map.flyTo).toBeDefined();
    expect(screen.queryByText(/outlets within/)).toBeNull();
  });
});
