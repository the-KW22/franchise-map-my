"use client";

import "maplibre-gl/dist/maplibre-gl.css";
import maplibregl, { type Map as MaplibreMap, type StyleSpecification } from "maplibre-gl";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Map, { Layer, Source, type MapLayerMouseEvent, type MapRef, type ViewStateChangeEvent } from "react-map-gl/maplibre";
import {
  ApiError,
  getClusters,
  getOutlets,
  type Bbox,
  type ClusterCollection,
  type OutletCollection,
  type OutletProps,
} from "@/lib/api";
import { categoryColor } from "@/lib/categories";
import { CLUSTER_MAX_ZOOM, MALAYSIA_BOUNDS } from "@/lib/config";
import type { Filters, View } from "@/lib/filters";
import { loadStyle } from "@/lib/mapStyle";
import { Attribution } from "./Attribution";

export type SelectedOutlet = OutletProps & { category: string };

export type FlyTo = { lng: number; lat: number; z: number; key: number };

type Props = {
  filters: Filters;
  initialView?: View;
  /** brand id -> category, from /brands; colours the pins. */
  categoryByBrand: Record<string, string>;
  onViewChange(view: View): void;
  onSelect(outlet: SelectedOutlet | null): void;
  flyTo?: FlyTo;
  /** A user-location dot to draw, if any. */
  userLocation?: { lng: number; lat: number };
  /** Outlets in the current view (cluster counts added up), or null before the first load. */
  onCountChange?(count: number | null): void;
  /** Lift the attribution above a bottom card on phones. */
  attributionLift?: boolean;
  dataUpdated?: string;
  /** Wheel zooming; turn off for a map embedded in a scrolling page. */
  scrollZoom?: boolean;
};

// The worker file is copied to public/ by scripts/copy-maplibre-worker.mjs.
maplibregl.setWorkerUrl("/maplibre-gl-csp-worker.js");

const DEBOUNCE_MS = 250;
const SLOW_HINT_MS = 3000;

function bboxOf(map: MaplibreMap): Bbox {
  const b = map.getBounds();
  const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));
  return [
    clamp(b.getWest(), -180, 180),
    clamp(b.getSouth(), -90, 90),
    clamp(b.getEast(), -180, 180),
    clamp(b.getNorth(), -90, 90),
  ].map((n) => Number(n.toFixed(5))) as Bbox;
}

function countLabel(n: number): string {
  return n >= 1000 ? `${(n / 1000).toFixed(n >= 10000 ? 0 : 1)}k` : String(n);
}

const EMPTY = { type: "FeatureCollection", features: [] } as const;

export function MapView({
  filters,
  initialView,
  categoryByBrand,
  onViewChange,
  onSelect,
  flyTo,
  userLocation,
  onCountChange,
  attributionLift,
  dataUpdated,
  scrollZoom = true,
}: Props) {
  const mapRef = useRef<MapRef>(null);
  const mapInstance = useRef<MaplibreMap | null>(null);
  const filtersRef = useRef(filters);
  const requestId = useRef(0);
  const abort = useRef<AbortController | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const started = useRef(false);

  const [mapStyle, setMapStyle] = useState<StyleSpecification | string | undefined>(undefined);
  const [clusters, setClusters] = useState<ClusterCollection | null>(null);
  const [outlets, setOutlets] = useState<OutletCollection | null>(null);
  const [pending, setPending] = useState(false);
  const [slow, setSlow] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const run = useCallback(async (map: MaplibreMap) => {
    const id = ++requestId.current;
    abort.current?.abort();
    const ctrl = new AbortController();
    abort.current = ctrl;
    const zoom = map.getZoom();
    const bbox = bboxOf(map);
    setPending(true);
    try {
      if (zoom < CLUSTER_MAX_ZOOM) {
        const res = await getClusters({ bbox, zoom, filters: filtersRef.current }, ctrl.signal);
        if (id !== requestId.current) return;
        setClusters(res);
        setOutlets(null);
      } else {
        const res = await getOutlets({ bbox, filters: filtersRef.current }, ctrl.signal);
        if (id !== requestId.current) return;
        setOutlets(res);
        setClusters(null);
      }
      setError(null);
    } catch (e) {
      if (id !== requestId.current || (e instanceof DOMException && e.name === "AbortError")) return;
      setError(e instanceof ApiError ? e.detail : "Something went wrong loading outlets");
    } finally {
      if (id === requestId.current) {
        setPending(false);
        setSlow(false);
      }
    }
  }, []);

  const schedule = useCallback(
    (map: MaplibreMap) => {
      mapInstance.current = map;
      if (timer.current) clearTimeout(timer.current);
      timer.current = setTimeout(() => void run(map), DEBOUNCE_MS);
    },
    [run],
  );

  // The slimmed basemap style is fetched (once) before MapLibre has even loaded; the map is created meanwhile.
  useEffect(() => {
    let live = true;
    void loadStyle().then((s) => live && setMapStyle(s));
    return () => {
      live = false;
    };
  }, []);

  // First data request: as soon as the style is in, without waiting for the map's tiles and glyphs ("load").
  const start = useCallback(
    (map: MaplibreMap) => {
      mapInstance.current = map;
      if (started.current) return;
      started.current = true;
      void run(map);
    },
    [run],
  );

  // Refetch when the filters change.
  const filtersKey = JSON.stringify(filters);
  useEffect(() => {
    filtersRef.current = filters;
    if (mapInstance.current) schedule(mapInstance.current);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filtersKey, schedule]);

  useEffect(
    () => () => {
      if (timer.current) clearTimeout(timer.current);
      abort.current?.abort();
    },
    [],
  );

  // "Waking up the server" hint: only while nothing has loaded yet.
  const hasData = clusters !== null || outlets !== null;
  useEffect(() => {
    if (!pending || hasData) return;
    const t = setTimeout(() => setSlow(true), SLOW_HINT_MS);
    return () => clearTimeout(t);
  }, [pending, hasData]);

  useEffect(() => {
    if (flyTo) mapRef.current?.flyTo({ center: [flyTo.lng, flyTo.lat], zoom: flyTo.z, duration: 1200 });
  }, [flyTo]);

  const clusterData = useMemo(
    () => ({
      type: "FeatureCollection" as const,
      features: (clusters?.features ?? []).map((f) => ({
        ...f,
        properties: { ...f.properties, label: countLabel(f.properties.count) },
      })),
    }),
    [clusters],
  );

  const outletData = useMemo(
    () => ({
      type: "FeatureCollection" as const,
      features: (outlets?.features ?? []).map((f) => {
        const category = categoryByBrand[f.properties.brandId ?? ""] ?? "";
        return { ...f, properties: { ...f.properties, category, color: categoryColor(category) } };
      }),
    }),
    [outlets, categoryByBrand],
  );

  const handleMoveEnd = (e: ViewStateChangeEvent) => {
    const map = e.target as unknown as MaplibreMap;
    const c = map.getCenter();
    onViewChange({ lat: c.lat, lng: c.lng, z: map.getZoom() });
    schedule(map);
  };

  const handleClick = (e: MapLayerMouseEvent) => {
    const f = e.features?.[0];
    if (!f) {
      onSelect(null);
      return;
    }
    if (f.layer.id === "clusters") {
      const [lng, lat] = (f.geometry as unknown as { coordinates: [number, number] }).coordinates;
      const z = mapRef.current?.getZoom() ?? 5;
      mapRef.current?.easeTo({ center: [lng, lat], zoom: z + 2, duration: 600 });
    } else if (f.layer.id === "outlets") {
      const p = f.properties as unknown as SelectedOutlet;
      onSelect({ ...p, category: p.category ?? "" });
    }
  };

  const count = (clusters?.features.length ?? 0) + (outlets?.features.length ?? 0);
  const total = useMemo(
    () => (!hasData ? null : (clusters?.features.reduce((n, f) => n + f.properties.count, 0) ?? outlets?.features.length ?? 0)),
    [clusters, outlets, hasData],
  );
  useEffect(() => onCountChange?.(total), [total, onCountChange]);
  const empty = hasData && !pending && count === 0 && !error;

  return (
    <div className="relative h-full w-full">
      <Map
        ref={mapRef}
        mapLib={maplibregl}
        mapStyle={mapStyle}
        styleDiffing={false}
        initialViewState={initialView ? { latitude: initialView.lat, longitude: initialView.lng, zoom: initialView.z } : { bounds: MALAYSIA_BOUNDS }}
        attributionControl={false}
        scrollZoom={scrollZoom}
        interactiveLayerIds={["clusters", "outlets"]}
        onStyleData={(e) => start(e.target as unknown as MaplibreMap)}
        onLoad={(e) => start(e.target as unknown as MaplibreMap)}
        onMoveEnd={handleMoveEnd}
        onClick={handleClick}
        cursor="grab"
      >
        <Source id="clusters" type="geojson" data={clusterData ?? EMPTY}>
          <Layer
            id="clusters"
            type="circle"
            paint={{
              "circle-color": ["step", ["get", "count"], "#2f8f6b", 50, "#e08a1e", 500, "#e6503c"],
              "circle-radius": ["step", ["get", "count"], 14, 10, 18, 100, 24, 1000, 32],
              "circle-stroke-width": 3,
              "circle-stroke-color": "rgba(255,255,255,0.7)",
            }}
          />
          <Layer
            id="cluster-count"
            type="symbol"
            layout={{ "text-field": ["get", "label"], "text-font": ["Noto Sans Bold"], "text-size": 12, "text-allow-overlap": true }}
            paint={{ "text-color": "#ffffff" }}
          />
        </Source>
        <Source id="outlets" type="geojson" data={outletData}>
          <Layer
            id="outlets"
            type="circle"
            paint={{
              "circle-color": ["get", "color"],
              "circle-radius": 7,
              "circle-stroke-width": 2,
              "circle-stroke-color": "#ffffff",
            }}
          />
        </Source>
        {userLocation && (
          <Source
            id="me"
            type="geojson"
            data={{ type: "Feature", geometry: { type: "Point", coordinates: [userLocation.lng, userLocation.lat] }, properties: {} }}
          >
            <Layer
              id="me"
              type="circle"
              paint={{ "circle-color": "#2563eb", "circle-radius": 8, "circle-stroke-width": 3, "circle-stroke-color": "#ffffff" }}
            />
          </Source>
        )}
      </Map>

      <div className="pointer-events-none absolute inset-x-0 bottom-8 z-10 flex flex-col items-center gap-1 px-2 text-xs">
        {slow && <p className="rounded bg-neutral-900/85 px-2 py-1 text-white">Waking up the server… this can take up to a minute.</p>}
        {error && (
          <p role="alert" className="rounded bg-red-700 px-2 py-1 text-white">
            {error}
          </p>
        )}
        {outlets?.truncated && (
          <p className="rounded bg-neutral-900/85 px-2 py-1 text-white">Zoom in to see every outlet in this area.</p>
        )}
        {empty && <p className="rounded bg-neutral-900/85 px-2 py-1 text-white">No outlets in this view.</p>}
      </div>
      <Attribution lifted={attributionLift} updated={dataUpdated} />
    </div>
  );
}
