import { CITIES, STATES } from "./places";

export type Suggestion = { kind: "brand" | "state" | "city"; id: string; label: string };

const MAX_SUGGESTIONS = 8;
const KIND_ORDER = { brand: 0, state: 1, city: 2 } as const;

/** 0 = starts with the query, 1 = a word starts with it, 2 = contains it, -1 = no match. */
function score(label: string, q: string): number {
  const l = label.toLowerCase();
  if (l.startsWith(q)) return 0;
  if (l.split(/[\s-]+/).some((w) => w.startsWith(q))) return 1;
  return l.includes(q) ? 2 : -1;
}

/** Suggestions from our own data only: brand names, states and a short list of towns. */
export function searchSuggestions(query: string, brands: { id?: string; name?: string }[]): Suggestion[] {
  const q = query.trim().toLowerCase();
  if (!q) return [];
  const all: Suggestion[] = [
    ...brands.filter((b) => b.id && b.name).map((b) => ({ kind: "brand" as const, id: b.id!, label: b.name! })),
    ...STATES.map((s) => ({ kind: "state" as const, id: s.slug, label: s.name })),
    ...CITIES.map((c) => ({ kind: "city" as const, id: c.name, label: c.name })),
  ];
  return all
    .map((s) => ({ s, sc: score(s.label, q) }))
    .filter((x) => x.sc >= 0)
    .sort((a, b) => a.sc - b.sc || KIND_ORDER[a.s.kind] - KIND_ORDER[b.s.kind] || a.s.label.localeCompare(b.s.label))
    .slice(0, MAX_SUGGESTIONS)
    .map((x) => x.s);
}
