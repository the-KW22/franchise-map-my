import type { components } from "@/api/schema";
import { API_BASE_URL } from "./config";
import type { Filters } from "./filters";

export type Brand = components["schemas"]["Brand"];
export type Meta = components["schemas"]["Meta"];
export type OutletProps = components["schemas"]["Props"];

export type OutletFeature = {
  type: "Feature";
  geometry: { type: "Point"; coordinates: [number, number] };
  properties: OutletProps;
};
export type OutletCollection = { type: "FeatureCollection"; features: OutletFeature[]; truncated: boolean };
export type ClusterFeature = {
  type: "Feature";
  geometry: { type: "Point"; coordinates: [number, number] };
  properties: { count: number };
};
export type ClusterCollection = { type: "FeatureCollection"; features: ClusterFeature[] };

/** From GET /areas and /areas/{state}. Written by hand: schema.d.ts is regenerated from a running API (npm run gen:api). */
export type AreaBrand = {
  id: string;
  name: string;
  category: string;
  acceptingFranchisees: string;
  outlets: number;
  outletsPer100k?: number;
};
export type MissingBrand = { id: string; name: string; category: string; acceptingFranchisees: string };
export type Area = {
  level: "state" | "district";
  slug: string;
  name: string;
  stateSlug?: string;
  stateName?: string;
  population?: number;
  outlets: number;
  brandsPresent: number;
  brandsMissing: number;
  outletsPer100k?: number;
  /** Only on the detail endpoints. */
  brands?: AreaBrand[];
  missingBrands?: MissingBrand[];
};

export type Bbox = [number, number, number, number];

/** Any failure to get a good answer from the API. `status` is 0 when the request never got a response. */
export class ApiError extends Error {
  constructor(
    public status: number,
    public detail: string,
  ) {
    super(detail);
    this.name = "ApiError";
  }
}

function filterParams(f: Filters, p: URLSearchParams) {
  if (f.brands.length) p.set("brand", f.brands.join(","));
  if (f.category) p.set("category", f.category);
  if (f.state) p.set("state", f.state);
  if (f.open) p.set("accepting_franchisees", "yes");
}

async function get<T>(path: string, params: URLSearchParams, signal?: AbortSignal): Promise<T> {
  const qs = params.toString();
  let res: Response;
  try {
    res = await fetch(`${API_BASE_URL}${path}${qs ? `?${qs}` : ""}`, { signal });
  } catch (e) {
    if (e instanceof DOMException && e.name === "AbortError") throw e;
    throw new ApiError(0, "Could not reach the server");
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (typeof body?.detail === "string") detail = body.detail;
    } catch {
      // keep the generic message
    }
    throw new ApiError(res.status, detail);
  }
  return (await res.json()) as T;
}

export function getBrands(signal?: AbortSignal) {
  return get<Brand[]>("/brands", new URLSearchParams(), signal);
}

export function getBrand(id: string, signal?: AbortSignal) {
  return get<Brand>(`/brands/${encodeURIComponent(id)}`, new URLSearchParams(), signal);
}

export function getAreas(signal?: AbortSignal) {
  return get<Area[]>("/areas", new URLSearchParams(), signal);
}

export function getArea(state: string, signal?: AbortSignal) {
  return get<Area>(`/areas/${encodeURIComponent(state)}`, new URLSearchParams(), signal);
}

export function getMeta(signal?: AbortSignal) {
  return get<Meta>("/meta", new URLSearchParams(), signal);
}

export function getOutlets(q: { bbox: Bbox; filters: Filters }, signal?: AbortSignal) {
  const p = new URLSearchParams({ bbox: q.bbox.join(",") });
  filterParams(q.filters, p);
  return get<OutletCollection>("/outlets", p, signal);
}

export function getClusters(q: { bbox: Bbox; zoom: number; filters: Filters }, signal?: AbortSignal) {
  const p = new URLSearchParams({ bbox: q.bbox.join(","), zoom: String(Math.floor(q.zoom)) });
  filterParams(q.filters, p);
  return get<ClusterCollection>("/outlets/clusters", p, signal);
}

export function getNear(
  q: { lat: number; lng: number; radiusKm: number; filters: Filters },
  signal?: AbortSignal,
) {
  const p = new URLSearchParams({ lat: String(q.lat), lng: String(q.lng), radius_km: String(q.radiusKm) });
  filterParams(q.filters, p);
  return get<OutletCollection>("/outlets/near", p, signal);
}
