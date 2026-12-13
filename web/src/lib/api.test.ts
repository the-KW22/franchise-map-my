import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError, getBrand, getClusters, getOutlets } from "./api";

function mockFetch(body: unknown, status = 200) {
  const fn = vi.fn().mockResolvedValue(new Response(JSON.stringify(body), { status }));
  vi.stubGlobal("fetch", fn);
  return fn;
}

afterEach(() => vi.unstubAllGlobals());

describe("api client", () => {
  it("getBrandEncodesTheIdAndThrowsOn404", async () => {
    const fn = mockFetch({ detail: "No brand with id a b" }, 404);
    await expect(getBrand("a b")).rejects.toMatchObject({ status: 404 });
    expect(fn.mock.calls[0][0]).toMatch(/\/brands\/a%20b$/);
  });

  it("buildsOutletsQueryWithCommaBrands", async () => {
    const fn = mockFetch({ type: "FeatureCollection", features: [], truncated: false });
    await getOutlets({ bbox: [100, 1, 102, 3], filters: { brands: ["a", "b"], open: true, state: "selangor" } });
    const url = new URL(fn.mock.calls[0][0] as string);
    expect(url.pathname).toBe("/outlets");
    expect(url.searchParams.get("bbox")).toBe("100,1,102,3");
    expect(url.searchParams.get("brand")).toBe("a,b");
    expect(url.searchParams.get("state")).toBe("selangor");
    expect(url.searchParams.get("accepting_franchisees")).toBe("yes");
  });

  it("buildsClustersQueryWithRoundedZoom", async () => {
    const fn = mockFetch({ type: "FeatureCollection", features: [] });
    await getClusters({ bbox: [100, 1, 102, 3], zoom: 7.6, filters: { brands: [] } });
    const url = new URL(fn.mock.calls[0][0] as string);
    expect(url.pathname).toBe("/outlets/clusters");
    expect(url.searchParams.get("zoom")).toBe("7");
    expect(url.searchParams.has("brand")).toBe(false);
  });

  it("throwsApiErrorWithProblemDetail", async () => {
    mockFetch({ detail: "bbox must be minLng,minLat,maxLng,maxLat" }, 400);
    const err = await getOutlets({ bbox: [0, 0, 1, 1], filters: { brands: [] } }).catch((e) => e);
    expect(err).toBeInstanceOf(ApiError);
    expect(err.status).toBe(400);
    expect(err.detail).toBe("bbox must be minLng,minLat,maxLng,maxLat");
  });

  it("passesAbortSignal", async () => {
    const fn = mockFetch({ type: "FeatureCollection", features: [], truncated: false });
    const ctrl = new AbortController();
    await getOutlets({ bbox: [0, 0, 1, 1], filters: { brands: [] } }, ctrl.signal);
    expect(fn.mock.calls[0][1].signal).toBe(ctrl.signal);
  });

  it("wrapsNetworkFailuresAsApiError", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    const err = await getOutlets({ bbox: [0, 0, 1, 1], filters: { brands: [] } }).catch((e) => e);
    expect(err).toBeInstanceOf(ApiError);
    expect(err.status).toBe(0);
  });
});
