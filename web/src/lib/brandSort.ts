import type { Brand } from "./api";

export type SortKey = "name" | "category" | "outlets" | "fee" | "capital" | "royalty" | "open";
export type SortDir = "asc" | "desc";

const OPEN_ORDER: Record<string, number> = { yes: 0, unknown: 1, no: 2 };

/** The value a column sorts on; undefined means "not disclosed" and always sorts last. */
function valueOf(b: Brand, key: SortKey): string | number | undefined {
  switch (key) {
    case "name":
      return b.name?.toLowerCase();
    case "category":
      return b.category?.toLowerCase();
    case "outlets":
      return b.outletCount;
    case "fee":
      return b.franchiseFeeMin ?? b.franchiseFeeMax;
    case "capital":
      return b.initialCapitalMin ?? b.initialCapitalMax;
    case "royalty":
      return b.royaltyPct;
    case "open":
      return OPEN_ORDER[b.acceptingFranchisees ?? "unknown"] ?? 1;
  }
}

export function sortBrands(brands: Brand[], key: SortKey, dir: SortDir): Brand[] {
  const sign = dir === "asc" ? 1 : -1;
  return [...brands].sort((a, b) => {
    const x = valueOf(a, key);
    const y = valueOf(b, key);
    if (x === undefined || y === undefined) {
      if (x === y) return (a.name ?? "").localeCompare(b.name ?? "");
      return x === undefined ? 1 : -1;
    }
    const c = typeof x === "string" ? x.localeCompare(y as string) : x - (y as number);
    return c !== 0 ? sign * c : (a.name ?? "").localeCompare(b.name ?? "");
  });
}
