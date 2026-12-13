import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { Brand } from "@/lib/api";
import { BrandTable } from "./BrandTable";

const brands: Brand[] = [
  { id: "mb", name: "Marrybrown", category: "Fast food", outletCount: 100, franchiseFeeMin: 150000, franchiseFeeMax: 150000, initialCapitalMin: 800000, initialCapitalMax: 1000000, royaltyPct: 4, acceptingFranchisees: "yes" },
  { id: "fm", name: "FamilyMart", category: "Convenience store", outletCount: 300, acceptingFranchisees: "no" },
  { id: "tl", name: "Tealive", category: "Beverage", outletCount: 900, initialCapitalMin: 400000, initialCapitalMax: 650000, acceptingFranchisees: "yes" },
];
const order = () => screen.getAllByRole("rowheader").map((r) => r.textContent);

describe("BrandTable", () => {
  it("startsSortedByNameAndLinksToBrandPages", () => {
    render(<BrandTable brands={brands} />);
    expect(order()).toEqual(["FamilyMart", "Marrybrown", "Tealive"]);
    expect(screen.getByRole("link", { name: "Marrybrown" })).toHaveAttribute("href", "/brands/mb");
  });

  it("showsNotDisclosedForMissingValues", () => {
    render(<BrandTable brands={brands} />);
    const row = screen.getByRole("link", { name: "FamilyMart" }).closest("tr")!;
    expect(within(row).getAllByText("not disclosed")).toHaveLength(3);
    expect(within(row).getByText("Benchmark only")).toBeInTheDocument();
  });

  it("sortsWhenAHeaderIsClickedAndFlipsOnSecondClick", () => {
    render(<BrandTable brands={brands} />);
    fireEvent.click(screen.getByRole("button", { name: "Outlets" }));
    expect(order()).toEqual(["Tealive", "FamilyMart", "Marrybrown"]);
    expect(screen.getByRole("columnheader", { name: /Outlets/ })).toHaveAttribute("aria-sort", "descending");
    fireEvent.click(screen.getByRole("button", { name: /Outlets/ }));
    expect(order()).toEqual(["Marrybrown", "FamilyMart", "Tealive"]);
  });

  it("keepsMissingCostsLastWhenSortingByCapital", () => {
    render(<BrandTable brands={brands} />);
    fireEvent.click(screen.getByRole("button", { name: "Initial capital" }));
    expect(order()).toEqual(["Tealive", "Marrybrown", "FamilyMart"]);
  });
});
