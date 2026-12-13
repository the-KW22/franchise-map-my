import { render, screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

vi.mock("./BrandMiniMap", () => ({ BrandMiniMap: (p: { brandId: string }) => <div data-testid="mini-map">{p.brandId}</div> }));

import { BrandDetail } from "./BrandDetail";
import type { Brand } from "@/lib/api";

const full: Brand = {
  id: "marrybrown",
  name: "Marrybrown",
  category: "Fast food",
  description: "Malaysian fried chicken chain.",
  acceptingFranchisees: "yes",
  franchiseUrl: "https://marrybrown.com/corporate/franchise-opportunities/",
  franchiseFeeMin: 150000,
  franchiseFeeMax: 150000,
  initialCapitalMin: 800000,
  initialCapitalMax: 1000000,
  royaltyPct: 4,
  costSourceUrl: "https://marrybrown.com/corporate/franchise-opportunities/",
  costSourceType: "official",
  costAsOf: "2026-12-11",
  costQuotedText: "Royalty 4% of Gross Sales",
  outletCount: 1234,
  stateCounts: [
    { slug: "selangor", name: "Selangor", outlets: 300 },
    { slug: "johor", name: "Johor", outlets: 200 },
  ],
};

describe("BrandDetail", () => {
  it("showsCostsWithSourceAndDate", () => {
    render(<BrandDetail brand={full} />);
    expect(screen.getByText("RM800,000 – RM1,000,000")).toBeInTheDocument();
    expect(screen.getByText("4% of gross sales")).toBeInTheDocument();
    const src = screen.getByTestId("cost-source");
    expect(within(src).getByRole("link", { name: "the brand's own site" })).toHaveAttribute("href", full.costSourceUrl);
    expect(src).toHaveTextContent("as of 11 Dec 2026");
    expect(src).toHaveTextContent("Royalty 4% of Gross Sales");
  });

  it("showsNotDisclosedWhenThereAreNoCosts", () => {
    render(<BrandDetail brand={{ id: "x", name: "X", category: "c", acceptingFranchisees: "unknown", outletCount: 0 }} />);
    expect(screen.getAllByText("Not publicly disclosed")).toHaveLength(3);
    expect(screen.queryByTestId("cost-source")).not.toBeInTheDocument();
    expect(screen.getByText("Not confirmed")).toBeInTheDocument();
  });

  it("showsBenchmarkBadge", () => {
    render(<BrandDetail brand={{ ...full, acceptingFranchisees: "no" }} />);
    expect(screen.getByText("Benchmark only")).toBeInTheDocument();
  });

  it("listsStatesLinkedToTheFilteredMapAndTheOfficialPage", () => {
    render(<BrandDetail brand={full} />);
    expect(screen.getByRole("link", { name: "Selangor" })).toHaveAttribute("href", "/?brand=marrybrown&state=selangor");
    expect(screen.getByRole("link", { name: "Official franchise page" })).toHaveAttribute("href", full.franchiseUrl);
    expect(screen.getByTestId("mini-map")).toHaveTextContent("marrybrown");
    expect(screen.getByText("Outlets: 1,234")).toBeInTheDocument();
  });

  it("hidesTheOfficialLinkAndStateListWhenMissing", () => {
    render(<BrandDetail brand={{ ...full, franchiseUrl: undefined, stateCounts: [] }} />);
    expect(screen.queryByRole("link", { name: "Official franchise page" })).not.toBeInTheDocument();
    expect(screen.queryByText("Outlets by state")).not.toBeInTheDocument();
  });
});
