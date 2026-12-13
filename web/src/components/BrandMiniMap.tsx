"use client";

import dynamic from "next/dynamic";

const MapView = dynamic(() => import("./MapView").then((m) => m.MapView), {
  ssr: false,
  loading: () => <div className="flex h-full items-center justify-center text-sm text-neutral-500">Loading map…</div>,
});

const NO_FILTER = { brands: [] as string[] };
const noop = () => {};

/** A small map of one brand's outlets. Wheel zoom is off so scrolling the page does not move the map. */
export function BrandMiniMap({ brandId, category }: { brandId: string; category: string }) {
  return (
    <div className="h-72 overflow-hidden rounded border border-neutral-200" data-testid="mini-map">
      <MapView
        filters={{ ...NO_FILTER, brands: [brandId] }}
        categoryByBrand={{ [brandId]: category }}
        onViewChange={noop}
        onSelect={noop}
        scrollZoom={false}
      />
    </div>
  );
}
