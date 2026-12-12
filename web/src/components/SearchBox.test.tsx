import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { SearchBox } from "./SearchBox";

const brands = [{ id: "tealive", name: "Tealive" }];

function setup() {
  const p = { brands, onPick: vi.fn() };
  render(<SearchBox {...p} />);
  return p;
}
const type = (v: string) => fireEvent.change(screen.getByRole("combobox"), { target: { value: v } });

describe("SearchBox", () => {
  it("pickingBrandCallsOnPick", () => {
    const p = setup();
    type("tea");
    fireEvent.click(screen.getByRole("option", { name: /Tealive/ }));
    expect(p.onPick).toHaveBeenCalledWith(expect.objectContaining({ kind: "brand", id: "tealive" }));
  });
  it("pickingStateCallsOnPick", () => {
    const p = setup();
    type("sel");
    fireEvent.click(screen.getByRole("option", { name: /Selangor/ }));
    expect(p.onPick).toHaveBeenCalledWith(expect.objectContaining({ kind: "state", id: "selangor" }));
  });
  it("noMatchShowsNoResults", () => {
    setup();
    type("zzzz");
    expect(screen.getByText(/No matches/)).toBeInTheDocument();
  });
  it("clearsTheBoxAfterPicking", () => {
    setup();
    type("tea");
    fireEvent.click(screen.getByRole("option", { name: /Tealive/ }));
    expect(screen.getByRole("combobox")).toHaveValue("");
  });
});
