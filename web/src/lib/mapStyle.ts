import type { StyleSpecification } from "maplibre-gl";
import { MAP_STYLE_URL } from "./config";

/**
 * The stock Positron style costs about 1.3 MB of glyphs and sprite before the map is usable on a slow phone
 * (see docs/performance/lighthouse-2026-12.md). This trims it:
 *  - labels show the Latin name only, so Thai, Chinese and other script ranges are never requested;
 *  - italic labels use the regular font (one glyph file fewer per range);
 *  - no sprite: the icon dots and road shields are dropped (the text labels stay).
 */
// English first: name:latin keeps diacritics (Vietnamese, Thai romanisation), which pull in extra glyph files.
const LATIN_NAME = ["coalesce", ["get", "name_en"], ["get", "name:latin"], ["get", "name"]];

type Layer = Record<string, unknown> & { type?: string; layout?: Record<string, unknown> };

export function slimStyle(style: StyleSpecification): StyleSpecification {
  const layers = (style.layers as unknown as Layer[]).map((layer) => {
    if (layer.type !== "symbol" || !layer.layout) return layer;
    const layout = { ...layer.layout };
    if (JSON.stringify(layout["text-field"] ?? null).includes('"name:nonlatin"')) layout["text-field"] = LATIN_NAME;
    if (Array.isArray(layout["text-font"])) {
      layout["text-font"] = layout["text-font"].map((f) => (f === "Noto Sans Italic" ? "Noto Sans Regular" : f));
    }
    delete layout["icon-image"];
    return { ...layer, layout };
  });
  const rest = { ...style };
  delete rest.sprite;
  return { ...rest, layers } as unknown as StyleSpecification;
}

type VectorSource = { type: string; url?: string; [key: string]: unknown };
const TILEJSON_FIELDS = ["tiles", "minzoom", "maxzoom", "bounds", "scheme", "attribution", "encoding"];

/** Put a vector source's TileJSON inline, so MapLibre does not need another round trip for it. */
async function inlineTileJson(source: VectorSource): Promise<void> {
  if (source.type !== "vector" || !source.url) return;
  try {
    const res = await fetch(source.url);
    if (!res.ok) return;
    const tilejson = (await res.json()) as Record<string, unknown>;
    if (!Array.isArray(tilejson.tiles)) return;
    delete source.url;
    for (const key of TILEJSON_FIELDS) if (tilejson[key] !== undefined) source[key] = tilejson[key];
  } catch {
    // leave the url in place; MapLibre fetches it itself
  }
}

async function fetchSlimStyle(): Promise<StyleSpecification> {
  const res = await fetch(MAP_STYLE_URL);
  if (!res.ok) throw new Error(`style ${res.status}`);
  const style = slimStyle((await res.json()) as StyleSpecification);
  await Promise.all(Object.values(style.sources).map((s) => inlineTileJson(s as unknown as VectorSource)));
  return style;
}

let cached: Promise<StyleSpecification | string> | null = null;

/**
 * The slimmed style, fetched once. Call it early (it starts as soon as this module's caller runs, before
 * MapLibre has loaded). Falls back to the plain style URL if anything goes wrong.
 */
export function loadStyle(): Promise<StyleSpecification | string> {
  cached ??= fetchSlimStyle().catch(() => MAP_STYLE_URL);
  return cached;
}

/** For tests. */
export function resetStyleCache(): void {
  cached = null;
}
