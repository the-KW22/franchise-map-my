import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { NearMeButton } from "./NearMeButton";

function setup(geo?: Partial<Geolocation>) {
  Object.defineProperty(navigator, "geolocation", { value: geo, configurable: true });
  const p = { onLocated: vi.fn(), onMessage: vi.fn() };
  render(<NearMeButton {...p} />);
  return p;
}
afterEach(() => Object.defineProperty(navigator, "geolocation", { value: undefined, configurable: true }));

describe("NearMeButton", () => {
  it("doesNotAskUntilClicked", () => {
    const get = vi.fn();
    setup({ getCurrentPosition: get });
    expect(get).not.toHaveBeenCalled();
  });

  it("successCallsOnLocated", () => {
    const p = setup({ getCurrentPosition: (ok) => ok({ coords: { latitude: 3.1, longitude: 101.7 } } as GeolocationPosition) });
    fireEvent.click(screen.getByRole("button", { name: /Near me/ }));
    expect(p.onLocated).toHaveBeenCalledWith({ lat: 3.1, lng: 101.7 });
  });

  it("deniedShowsMessage", () => {
    const p = setup({ getCurrentPosition: (_ok, err) => err?.({ code: 1 } as GeolocationPositionError) });
    fireEvent.click(screen.getByRole("button", { name: /Near me/ }));
    expect(p.onMessage).toHaveBeenCalledWith("Location permission denied");
    expect(p.onLocated).not.toHaveBeenCalled();
  });

  it("otherFailureShowsGenericMessage", () => {
    const p = setup({ getCurrentPosition: (_ok, err) => err?.({ code: 2 } as GeolocationPositionError) });
    fireEvent.click(screen.getByRole("button", { name: /Near me/ }));
    expect(p.onMessage).toHaveBeenCalledWith("Could not find your location");
  });

  it("unavailableShowsMessage", () => {
    const p = setup(undefined);
    fireEvent.click(screen.getByRole("button", { name: /Near me/ }));
    expect(p.onMessage).toHaveBeenCalledWith("Location is not available in this browser");
  });
});
