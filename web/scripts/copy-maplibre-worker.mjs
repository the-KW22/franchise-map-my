// Turbopack does not bundle MapLibre's web worker, so serve it as a static file and point MapLibre at it.
import { copyFileSync, mkdirSync } from "node:fs";

mkdirSync("public", { recursive: true });
copyFileSync("node_modules/maplibre-gl/dist/maplibre-gl-csp-worker.js", "public/maplibre-gl-csp-worker.js");
