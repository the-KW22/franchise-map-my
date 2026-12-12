/** API origin. Set NEXT_PUBLIC_API_BASE_URL in Vercel; the default is the local API. */
export const API_BASE_URL: string = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8080";

/** Basemap style. One constant so switching to another OpenFreeMap style (or PMTiles) is a one-line change. */
export const MAP_STYLE_URL = "https://tiles.openfreemap.org/styles/positron";

/** Below this zoom the map shows server-side clusters; from this zoom up it shows individual outlets. */
export const CLUSTER_MAX_ZOOM = 12;

/** [[west, south], [east, north]] around Malaysia. */
export const MALAYSIA_BOUNDS: [[number, number], [number, number]] = [
  [99.6, 0.8],
  [119.3, 7.4],
];
