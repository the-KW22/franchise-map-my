import { describe, expect, it } from "vitest";
import { categoryColor, UNKNOWN_CATEGORY_COLOR } from "./categories";

describe("categoryColor", () => {
  it("knownCategoryHasItsColour", () => {
    expect(categoryColor("Beverage")).toBe("#e6503c");
  });
  it("unknownCategoryIsGrey", () => {
    expect(categoryColor("Spaceships")).toBe(UNKNOWN_CATEGORY_COLOR);
    expect(UNKNOWN_CATEGORY_COLOR).toBe("#6b7280");
  });
});
