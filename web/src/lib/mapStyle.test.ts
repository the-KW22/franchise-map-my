import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import type { StyleSpecification } from "maplibre-gl";
import { MAP_STYLE_URL } from "./config";
import { loadStyle, resetStyleCache, slimStyle } from "./mapStyle";

/* eslint-disable @typescript-eslint/no-explicit-any */
const NONLATIN = ["case", ["has", "name:nonlatin"], ["concat", ["get", "name:latin"], "\n", ["get", "name:nonlatin"]], ["get", "name"]];

function style(): StyleSpecification {
  return {
    version: 8,
    sprite: "https://tiles.example/sprites/ofm",
    glyphs: "https://tiles.example/fonts/{fontstack}/{range}.pbf",
    sources: { openmaptiles: { type: "vector", url: "https://tiles.example/planet" } },
    layers: [
      { id: "bg", type: "background", paint: { "background-color": "#fff" } },
      {
        id: "label_city",
        type: "symbol",
        source: "openmaptiles",
        "source-layer": "place",
        layout: { "text-field": NONLATIN, "text-font": ["Noto Sans Regular"], "icon-image": "circle_11_black" },
      },
      {
        id: "label_state",
        type: "symbol",
        source: "openmaptiles",
        "source-layer": "place",
        layout: { "text-field": NONLATIN, "text-font": ["Noto Sans Italic"] },
      },
      {
        id: "label_country",
        type: "symbol",
        source: "openmaptiles",
        "source-layer": "place",
        layout: { "text-field": ["get", "ref"], "text-font": ["Noto Sans Bold"] },
      },
    ],
  } as unknown as StyleSpecification;
}
const layer = (s: StyleSpecification, id: string) => (s.layers as any[]).find((l) => l.id === id);

describe("slimStyle", () => {
  it("dropsTheSprite", () => {
    expect(slimStyle(style()).sprite).toBeUndefined();
    expect(slimStyle(style()).glyphs).toBeDefined();
  });

  it("dropsIconsButKeepsTheLabelText", () => {
    const city = layer(slimStyle(style()), "label_city");
    expect(city.layout["icon-image"]).toBeUndefined();
    expect(city.layout["text-field"]).toBeDefined();
  });

  it("showsTheLatinNameOnly", () => {
    const field = JSON.stringify(layer(slimStyle(style()), "label_city").layout["text-field"]);
    expect(field).not.toContain("nonlatin");
    expect(field).toContain("name:latin");
    expect(field.indexOf("name_en")).toBeLessThan(field.indexOf("name:latin")); // English first, fewer glyph files
  });

  it("leavesTextWithoutANonLatinNameAlone", () => {
    expect(layer(slimStyle(style()), "label_country").layout["text-field"]).toEqual(["get", "ref"]);
  });

  it("usesRegularInsteadOfItalicAndKeepsBold", () => {
    const s = slimStyle(style());
    expect(layer(s, "label_state").layout["text-font"]).toEqual(["Noto Sans Regular"]);
    expect(layer(s, "label_country").layout["text-font"]).toEqual(["Noto Sans Bold"]);
  });

  it("leavesOtherLayersAndDoesNotMutateTheInput", () => {
    const input = style();
    const out = slimStyle(input);
    expect(layer(out, "bg")).toEqual(layer(input, "bg"));
    expect(input.sprite).toBeDefined();
    expect(layer(input, "label_city").layout["icon-image"]).toBe("circle_11_black");
  });
});

describe("loadStyle", () => {
  beforeEach(() => resetStyleCache());
  afterEach(() => vi.unstubAllGlobals());

  const json = (body: unknown, ok = true) => Promise.resolve({ ok, status: ok ? 200 : 500, json: () => Promise.resolve(body) });

  it("returnsTheSlimStyleWithTileJsonInline", async () => {
    const fetchMock = vi.fn((url: string) =>
      url === MAP_STYLE_URL ? json(style()) : json({ tiles: ["https://tiles.example/{z}/{x}/{y}.pbf"], minzoom: 0, maxzoom: 14, name: "x" }),
    );
    vi.stubGlobal("fetch", fetchMock);
    const s = (await loadStyle()) as any;
    expect(s.sprite).toBeUndefined();
    expect(s.sources.openmaptiles).toEqual({ type: "vector", tiles: ["https://tiles.example/{z}/{x}/{y}.pbf"], minzoom: 0, maxzoom: 14 });
  });

  it("keepsTheTileJsonUrlWhenThatFetchFails", async () => {
    vi.stubGlobal("fetch", vi.fn((url: string) => (url === MAP_STYLE_URL ? json(style()) : json({}, false))));
    const s = (await loadStyle()) as any;
    expect(s.sources.openmaptiles.url).toBe("https://tiles.example/planet");
  });

  it("fallsBackToTheStyleUrlWhenTheStyleFetchFails", async () => {
    vi.stubGlobal("fetch", vi.fn(() => Promise.reject(new Error("offline"))));
    expect(await loadStyle()).toBe(MAP_STYLE_URL);
  });

  it("fetchesOnlyOnce", async () => {
    const fetchMock = vi.fn((url: string) => (url === MAP_STYLE_URL ? json(style()) : json({ tiles: ["t"] })));
    vi.stubGlobal("fetch", fetchMock);
    await Promise.all([loadStyle(), loadStyle()]);
    await loadStyle();
    expect(fetchMock).toHaveBeenCalledTimes(2); // the style and its one vector source
  });
});
