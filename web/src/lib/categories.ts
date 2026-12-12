export const UNKNOWN_CATEGORY_COLOR = "#6b7280";

/** Pin colour per category, keyed by the exact `category` text in brands.yaml. */
export const CATEGORY_COLORS: Record<string, string> = {
  Beverage: "#e6503c",
  "Fast food": "#e08a1e",
  "Restaurant & cafe": "#c2410c",
  "Convenience store": "#3b6fd4",
  Education: "#8a5cc2",
  Fitness: "#2f8f6b",
  Laundry: "#0e9bb5",
  Optical: "#b8860b",
};

export function categoryColor(category: string): string {
  return CATEGORY_COLORS[category] ?? UNKNOWN_CATEGORY_COLOR;
}
