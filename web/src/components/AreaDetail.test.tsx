import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AreaDetail } from "./AreaDetail";
import { AreaTable } from "./AreaTable";
import type { Area } from "@/lib/api";

const kl: Area = {
  level: "state",
  slug: "kuala-lumpur",
  name: "Kuala Lumpur",
  population: 2_000_000,
  outlets: 30,
  brandsPresent: 2,
  brandsMissing: 1,
  outletsPer100k: 1.5,
  brands: [
    { id: "tealive", name: "Tealive", category: "Beverage", acceptingFranchisees: "yes", outlets: 20, outletsPer100k: 1 },
    { id: "kfc", name: "KFC", category: "Fast food", acceptingFranchisees: "no", outlets: 10, outletsPer100k: 0.5 },
  ],
  missingBrands: [{ id: "marrybrown", name: "Marrybrown", category: "Fast food", acceptingFranchisees: "yes" }],
};

describe("AreaDetail", () => {
  it("showsFiguresBrandsPresentAndMissing", () => {
    render(<AreaDetail area={kl} />);
    expect(screen.getByRole("heading", { name: "Kuala Lumpur" })).toBeInTheDocument();
    expect(screen.getByText("2,000,000")).toBeInTheDocument();
    expect(screen.getByText("1.50")).toBeInTheDocument();
    const present = screen.getByRole("table");
    expect(within(present).getByRole("link", { name: "Tealive" })).toHaveAttribute("href", "/brands/tealive");
    expect(within(present).getByText("Benchmark only")).toBeInTheDocument();
    const missing = screen.getByRole("heading", { name: "Brands not here yet (1)" }).closest("section")!;
    expect(within(missing).getByRole("link", { name: "Marrybrown" })).toHaveAttribute("href", "/brands/marrybrown");
  });

  it("saysSoWhenNoBrandIsPresentAndPopulationIsUnknown", () => {
    render(
      <AreaDetail
        area={{ ...kl, population: undefined, outletsPer100k: undefined, outlets: 0, brandsPresent: 0, brands: [] }}
      />,
    );
    expect(screen.getByText(/None of the brands we track has an open outlet here/)).toBeInTheDocument();
    expect(screen.getAllByText("n/a")).toHaveLength(2);
  });

  it("linksToTheMapForTheState", () => {
    render(<AreaDetail area={kl} />);
    expect(screen.getByRole("link", { name: "See these outlets on the map" })).toHaveAttribute(
      "href",
      "/?state=kuala-lumpur",
    );
  });
});

describe("AreaTable", () => {
  it("listsEachStateWithALinkAndPer100k", () => {
    render(<AreaTable areas={[kl, { ...kl, slug: "perlis", name: "Perlis", outletsPer100k: undefined }]} />);
    expect(screen.getByRole("link", { name: "Kuala Lumpur" })).toHaveAttribute("href", "/areas/kuala-lumpur");
    expect(screen.getAllByRole("row")).toHaveLength(3);
    expect(screen.getByText("n/a")).toBeInTheDocument();
  });
});
