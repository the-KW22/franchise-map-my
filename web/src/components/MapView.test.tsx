import { act, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError } from "@/lib/api";

/* eslint-disable @typescript-eslint/no-explicit-any */
const h = vi.hoisted(() => ({ props: null as any }));

vi.mock("maplibre-gl/dist/maplibre-gl.css", () => ({}));
vi.mock("maplibre-gl", () => ({ default: { setWorkerUrl: vi.fn() } }));
vi.mock("@/lib/mapStyle", () => ({ loadStyle: () => Promise.resolve("slim-style") }));
vi.mock("react-map-gl/maplibre", async () => {
  const React = await import("react");
  const Map = React.forwardRef((props: any, ref: any) => {
    h.props = props;
    React.useImperativeHandle(ref, () => ({ flyTo: vi.fn(), easeTo: vi.fn() }));
    return <div data-testid="map">{props.children}</div>;
  });
  Map.displayName = "Map";
  return {
    default: Map,
    Source: (p: any) => <div data-testid={`source-${p.id}`} data-json={JSON.stringify(p.data)} />,
    Layer: () => null,
  };
});

const api = vi.hoisted(() => ({ getClusters: vi.fn(), getOutlets: vi.fn() }));
vi.mock("@/lib/api", async (orig) => ({ ...(await orig<typeof import("@/lib/api")>()), ...api }));

import { MapView } from "./MapView";

function fakeMap(zoom: number) {
  return {
    getZoom: () => zoom,
    getBounds: () => ({ getWest: () => 100, getSouth: () => 1, getEast: () => 104, getNorth: () => 5 }),
    getCenter: () => ({ lat: 3, lng: 102 }),
  };
}
const moveEnd = (zoom: number) => act(async () => { h.props.onMoveEnd({ target: fakeMap(zoom) }); vi.advanceTimersByTime(300); });
const cluster = (n: number) => ({
  type: "FeatureCollection",
  features: [{ type: "Feature", geometry: { type: "Point", coordinates: [102, 3] }, properties: { count: n } }],
});
const dataOf = (id: string) => JSON.parse(screen.getByTestId(`source-${id}`).getAttribute("data-json")!);

const baseProps = {
  filters: { brands: [] },
  initialView: undefined,
  categoryByBrand: { b1: "Beverage" },
  onViewChange: vi.fn(),
  onSelect: vi.fn(),
};

beforeEach(() => { vi.useFakeTimers(); api.getClusters.mockReset(); api.getOutlets.mockReset(); });
afterEach(() => vi.useRealTimers());

describe("MapView", () => {
  it("requestsDataAtFirstStyleDataWithoutWaitingForLoad", async () => {
    api.getClusters.mockResolvedValue(cluster(7));
    render(<MapView {...baseProps} />);
    await act(async () => { h.props.onStyleData({ target: fakeMap(5) }); });
    expect(api.getClusters).toHaveBeenCalledTimes(1); // no debounce wait, no "load" needed
    expect(dataOf("clusters").features[0].properties.count).toBe(7);
  });

  it("doesNotRefetchWhenLoadFollowsStyleData", async () => {
    api.getClusters.mockResolvedValue(cluster(7));
    render(<MapView {...baseProps} />);
    await act(async () => { h.props.onStyleData({ target: fakeMap(5) }); });
    await act(async () => { h.props.onStyleData({ target: fakeMap(5) }); h.props.onLoad({ target: fakeMap(5) }); vi.advanceTimersByTime(500); });
    expect(api.getClusters).toHaveBeenCalledTimes(1);
  });

  it("givesTheMapTheSlimStyle", async () => {
    render(<MapView {...baseProps} />);
    await act(async () => { await Promise.resolve(); });
    expect(h.props.mapStyle).toBe("slim-style");
  });

  it("usesClustersBelowZoom12", async () => {
    api.getClusters.mockResolvedValue(cluster(5));
    render(<MapView {...baseProps} />);
    await moveEnd(8);
    expect(api.getClusters).toHaveBeenCalledTimes(1);
    expect(api.getOutlets).not.toHaveBeenCalled();
    expect(dataOf("clusters").features[0].properties.count).toBe(5);
  });

  it("usesOutletsFromZoom12", async () => {
    api.getOutlets.mockResolvedValue({
      type: "FeatureCollection", truncated: false,
      features: [{ type: "Feature", geometry: { type: "Point", coordinates: [102, 3] }, properties: { id: "o1", brandId: "b1" } }],
    });
    render(<MapView {...baseProps} />);
    await moveEnd(12);
    expect(api.getOutlets).toHaveBeenCalledTimes(1);
    expect(api.getClusters).not.toHaveBeenCalled();
    expect(dataOf("outlets").features[0].properties.color).toBe("#e6503c");
  });

  it("ignoresStaleResponse", async () => {
    let resolveFirst!: (v: unknown) => void;
    api.getClusters.mockReturnValueOnce(new Promise((r) => { resolveFirst = r; })).mockResolvedValueOnce(cluster(2));
    render(<MapView {...baseProps} />);
    await moveEnd(8);
    await moveEnd(9);
    await act(async () => resolveFirst(cluster(99)));
    expect(dataOf("clusters").features[0].properties.count).toBe(2);
  });

  it("showsTruncatedNotice", async () => {
    api.getOutlets.mockResolvedValue({ type: "FeatureCollection", features: [], truncated: true });
    render(<MapView {...baseProps} />);
    await moveEnd(13);
    expect(screen.getByText(/Zoom in to see every outlet/)).toBeInTheDocument();
  });

  it("showsErrorBannerAndKeepsData", async () => {
    api.getClusters.mockResolvedValueOnce(cluster(7)).mockRejectedValueOnce(new ApiError(500, "Server error"));
    render(<MapView {...baseProps} />);
    await moveEnd(8);
    await moveEnd(9);
    expect(screen.getByRole("alert")).toHaveTextContent("Server error");
    expect(dataOf("clusters").features[0].properties.count).toBe(7);
  });

  it("showsEmptyMessage", async () => {
    api.getClusters.mockResolvedValue({ type: "FeatureCollection", features: [] });
    render(<MapView {...baseProps} />);
    await moveEnd(8);
    expect(screen.getByText(/No outlets in this view/)).toBeInTheDocument();
  });

  it("showsWakeUpHintWhenFirstRequestIsSlow", async () => {
    api.getClusters.mockReturnValue(new Promise(() => {}));
    render(<MapView {...baseProps} />);
    await moveEnd(8);
    await act(async () => { vi.advanceTimersByTime(3100); });
    expect(screen.getByText(/Waking up the server/)).toBeInTheDocument();
  });

  it("alwaysShowsAttribution", () => {
    render(<MapView {...baseProps} />);
    expect(screen.getByTestId("attribution")).toHaveTextContent("OpenStreetMap");
  });
});
