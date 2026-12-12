import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { FilterBar } from "./FilterBar";

const brands = [
  { id: "tealive", name: "Tealive", category: "Beverage" },
  { id: "zus", name: "ZUS Coffee", category: "Beverage" },
  { id: "mart", name: "Mart", category: "Convenience store" },
];

function setup(over: Partial<React.ComponentProps<typeof FilterBar>> = {}) {
  const props = {
    filters: { brands: [] as string[] },
    brands,
    onChange: vi.fn(),
    onOpenSheet: vi.fn(),
    ...over,
  };
  render(<FilterBar {...props} />);
  return props;
}

afterEach(() => vi.unstubAllGlobals());

describe("FilterBar", () => {
  it("chipsReflectFilters", () => {
    setup({ filters: { brands: ["tealive"], category: "Beverage", state: "selangor", open: true } });
    expect(screen.getByRole("button", { name: /Tealive/ })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Beverage/ })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Selangor/ })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Open to franchisees/ })).toHaveAttribute("aria-pressed", "true");
  });

  it("openToFranchiseesToggleCallsOnChange", () => {
    const p = setup();
    fireEvent.click(screen.getByRole("button", { name: /Open to franchisees/ }));
    expect(p.onChange).toHaveBeenCalledWith({ brands: [], open: true });
  });

  it("resetClearsAll", () => {
    const p = setup({ filters: { brands: ["zus"], category: "Beverage" } });
    fireEvent.click(screen.getByRole("button", { name: "Reset" }));
    expect(p.onChange).toHaveBeenCalledWith({ brands: [], category: undefined, state: undefined, open: false });
  });

  it("noResetButtonWithoutFilters", () => {
    setup();
    expect(screen.queryByRole("button", { name: "Reset" })).toBeNull();
  });

  it("onPhonesChipsOpenTheSheet", () => {
    vi.stubGlobal("matchMedia", (q: string) => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {} }));
    const p = setup();
    fireEvent.click(screen.getByRole("button", { name: /Category/ }));
    expect(p.onOpenSheet).toHaveBeenCalled();
  });

  it("onDesktopCategoryChipOpensDropdown", () => {
    vi.stubGlobal("matchMedia", (q: string) => ({ matches: true, media: q, addEventListener() {}, removeEventListener() {} }));
    const p = setup();
    fireEvent.click(screen.getByRole("button", { name: /Category/ }));
    expect(p.onOpenSheet).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("option", { name: "Convenience store" }));
    expect(p.onChange).toHaveBeenCalledWith({ brands: [], category: "Convenience store" });
  });
});
