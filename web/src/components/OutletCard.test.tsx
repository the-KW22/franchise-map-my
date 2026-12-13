import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { OutletCard } from "./OutletCard";

const outlet = {
  id: "t:1", brandId: "tealive", name: "Mid Valley", address: "Lot G-12, Mid Valley City", postcode: "59200",
  city: "Kuala Lumpur", sourceUrl: "https://example.com/store/1", category: "Beverage",
};

describe("OutletCard", () => {
  it("showsBrandNameAddressAndSource", () => {
    render(<OutletCard outlet={outlet} brandName="Tealive" onClose={() => {}} />);
    expect(screen.getByText("Tealive · Mid Valley")).toBeInTheDocument();
    expect(screen.getByText(/Lot G-12, Mid Valley City/)).toBeInTheDocument();
    expect(screen.getByText(/59200 Kuala Lumpur/)).toBeInTheDocument();
    const link = screen.getByRole("link", { name: /Source/ });
    expect(link).toHaveAttribute("href", "https://example.com/store/1");
    expect(link).toHaveAttribute("target", "_blank");
    expect(link).toHaveAttribute("rel", "noopener noreferrer");
  });

  it("saysWhenTheLocationIsOnlyApproximate", () => {
    const { rerender } = render(<OutletCard outlet={outlet} brandName="Tealive" onClose={() => {}} />);
    expect(screen.queryByText(/Approximate location/)).toBeNull();
    rerender(<OutletCard outlet={{ ...outlet, approximate: true }} brandName="Tealive" onClose={() => {}} />);
    expect(screen.getByText(/Approximate location/)).toBeInTheDocument();
  });

  it("omitsSourceLinkWhenMissing", () => {
    render(<OutletCard outlet={{ ...outlet, sourceUrl: undefined }} brandName="Tealive" onClose={() => {}} />);
    expect(screen.queryByRole("link", { name: /Source/ })).toBeNull();
  });

  it("onlyLinksHttpSources", () => {
    render(<OutletCard outlet={{ ...outlet, sourceUrl: "javascript:alert(1)" }} brandName="Tealive" onClose={() => {}} />);
    expect(screen.queryByRole("link", { name: /Source/ })).toBeNull();
  });

  it("closeButtonCallsOnClose", () => {
    const onClose = vi.fn();
    render(<OutletCard outlet={outlet} brandName="Tealive" onClose={onClose} />);
    fireEvent.click(screen.getByRole("button", { name: "Close" }));
    expect(onClose).toHaveBeenCalled();
  });
});
