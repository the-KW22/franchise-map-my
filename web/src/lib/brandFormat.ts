import type { Brand } from "./api";

export const NOT_DISCLOSED = "Not publicly disclosed";

const rm = (n: number) => `RM${n.toLocaleString("en-US", { maximumFractionDigits: 0 })}`;

/** "RM800,000 – RM1,000,000", "RM150,000", or "" when neither end is known. */
export function formatMoneyRange(min?: number, max?: number): string {
  if (min == null && max == null) return "";
  if (min == null || max == null || min === max) return rm((min ?? max) as number);
  return `${rm(min)} – ${rm(max)}`;
}

export function formatRoyalty(pct?: number): string {
  return pct == null ? "" : `${pct}% of gross sales`;
}

export const feeText = (b: Brand) => formatMoneyRange(b.franchiseFeeMin, b.franchiseFeeMax);
export const capitalText = (b: Brand) => formatMoneyRange(b.initialCapitalMin, b.initialCapitalMax);

export type Status = { label: string; tone: "open" | "benchmark" | "unknown" };

/** "Benchmark" is a brand that does not take individual franchisees (kept for comparison). */
export function statusOf(b: Pick<Brand, "acceptingFranchisees">): Status {
  switch (b.acceptingFranchisees) {
    case "yes":
      return { label: "Open to franchisees", tone: "open" };
    case "no":
      return { label: "Benchmark only", tone: "benchmark" };
    default:
      return { label: "Not confirmed", tone: "unknown" };
  }
}

const SOURCE_TYPES: Record<string, string> = {
  official: "the brand's own site",
  media: "a news report",
  blog: "a blog",
};
export const sourceTypeLabel = (t?: string) => (t && SOURCE_TYPES[t]) || "a public source";

/** "13 Dec 2026" from an ISO date or timestamp; "" if it does not parse. */
export function formatDate(iso?: string): string {
  const d = iso ? new Date(iso) : null;
  if (!d || Number.isNaN(d.getTime())) return "";
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "Asia/Kuala_Lumpur" });
}
