import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Attribution, formatUpdated } from "./Attribution";

describe("Attribution", () => {
  it("showsTheDataDateInMalaysiaTime", () => {
    render(<Attribution updated="2026-12-14T18:00:00Z" />);
    expect(screen.getByTestId("last-updated").textContent).toContain("15 Dec 2026");
  });
  it("hidesTheDateWhenThereIsNoRunOrItIsInvalid", () => {
    render(<Attribution updated="nonsense" />);
    expect(screen.queryByTestId("last-updated")).toBeNull();
    expect(formatUpdated(undefined)).toBe("");
  });
});
