"use client";

import dynamic from "next/dynamic";

/** The map page reads the URL and needs WebGL, so it only renders in the browser. */
const MapPage = dynamic(() => import("./MapPage").then((m) => m.MapPage), {
  ssr: false,
  loading: () => <div className="flex h-full items-center justify-center text-neutral-500">Loading map…</div>,
});

export function MapPageLoader() {
  return <MapPage />;
}
