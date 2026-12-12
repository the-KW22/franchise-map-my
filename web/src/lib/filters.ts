export type Filters = {
  brands: string[];
  category?: string;
  state?: string;
  /** Only brands that are open to franchisees. */
  open?: boolean;
};

export type View = { lat: number; lng: number; z: number };

export type Known = { brands?: string[]; states?: string[] };

function num(v: string | null): number | undefined {
  if (v === null || v.trim() === "") return undefined;
  const n = Number(v);
  return Number.isFinite(n) ? n : undefined;
}

/**
 * Reads filters and the map view from URL params. Brands and states not in `known` are dropped; when a list is
 * not given (brands not loaded yet) nothing is dropped. A view with any bad number is ignored as a whole.
 */
export function parseUrlState(params: URLSearchParams, known: Known): { filters: Filters; view?: View } {
  const brands = (params.get("brand") ?? "")
    .split(",")
    .map((b) => b.trim())
    .filter((b) => b && (!known.brands || known.brands.includes(b)));
  const state = params.get("state") || undefined;
  const filters: Filters = {
    brands,
    category: params.get("category") || undefined,
    state: state && (!known.states || known.states.includes(state)) ? state : undefined,
    open: params.get("open") === "1",
  };
  const lat = num(params.get("lat"));
  const lng = num(params.get("lng"));
  const z = num(params.get("z"));
  const ok =
    lat !== undefined && lng !== undefined && z !== undefined && Math.abs(lat) <= 90 && Math.abs(lng) <= 180 && z >= 0 && z <= 22;
  return { filters, view: ok ? { lat, lng, z } : undefined };
}

/** Writes filters and the view; defaults are left out so the URL stays short. */
export function toUrlParams(filters: Filters, view: View): URLSearchParams {
  const p = new URLSearchParams();
  if (filters.brands.length) p.set("brand", filters.brands.join(","));
  if (filters.category) p.set("category", filters.category);
  if (filters.state) p.set("state", filters.state);
  if (filters.open) p.set("open", "1");
  p.set("lat", String(Number(view.lat.toFixed(4))));
  p.set("lng", String(Number(view.lng.toFixed(4))));
  p.set("z", String(Number(view.z.toFixed(2))));
  return p;
}
