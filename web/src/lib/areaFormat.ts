/** "12.34", or "n/a" when the area has no population figure. Always per 100,000 residents. */
export function formatPer100k(v?: number): string {
  return v == null ? "n/a" : v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

export function formatPopulation(n?: number): string {
  return n == null ? "n/a" : n.toLocaleString("en-US");
}
