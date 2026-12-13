"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { getBrands, getMeta, getNear, type Brand } from "@/lib/api";
import { MALAYSIA_BOUNDS } from "@/lib/config";
import { parseUrlState, toUrlParams, type Filters, type View } from "@/lib/filters";
import { CITIES, STATES } from "@/lib/places";
import type { Suggestion } from "@/lib/search";
import { FilterBar } from "./FilterBar";
import { FilterSheet } from "./FilterSheet";
import { MapView, type FlyTo, type SelectedOutlet } from "./MapView";
import { NearMeButton } from "./NearMeButton";
import { OutletCard } from "./OutletCard";
import { SearchBox } from "./SearchBox";

const NEAR_RADIUS_KM = 5;
const MESSAGE_MS = 5000;

function insideMalaysia(lat: number, lng: number): boolean {
  const [[w, s], [e, n]] = MALAYSIA_BOUNDS;
  return lng >= w && lng <= e && lat >= s && lat <= n;
}

export function MapPage() {
  // The URL is read once, on mount; after that the page owns the state and writes it back.
  const initial = useMemo(() => parseUrlState(new URLSearchParams(window.location.search), {}), []);
  const [filters, setFilters] = useState<Filters>(initial.filters);
  const [view, setView] = useState<View | undefined>(initial.view);
  const [brands, setBrands] = useState<Brand[]>([]);
  const [selected, setSelected] = useState<SelectedOutlet | null>(null);
  const [sheetOpen, setSheetOpen] = useState(false);
  const [count, setCount] = useState<number | null>(null);
  const [flyTo, setFlyTo] = useState<FlyTo>();
  const [me, setMe] = useState<{ lat: number; lng: number }>();
  const [message, setMessage] = useState<string | null>(null);
  const [dataUpdated, setDataUpdated] = useState<string>();

  useEffect(() => {
    const ctrl = new AbortController();
    getBrands(ctrl.signal)
      .then((list) => {
        setBrands(list);
        // Drop brands from the URL that the API does not know.
        const known = list.map((b) => b.id ?? "");
        setFilters((f) => (f.brands.every((b) => known.includes(b)) ? f : { ...f, brands: f.brands.filter((b) => known.includes(b)) }));
      })
      .catch(() => {});
    return () => ctrl.abort();
  }, []);

  useEffect(() => {
    const ctrl = new AbortController();
    getMeta(ctrl.signal)
      .then((m) => setDataUpdated(m.lastSuccessfulRun?.finishedAt))
      .catch(() => {}); // the date is a bonus
    return () => ctrl.abort();
  }, []);

  useEffect(() => {
    if (view) window.history.replaceState(null, "", `?${toUrlParams(filters, view)}`);
    else {
      const p = toUrlParams(filters, { lat: 0, lng: 0, z: 0 });
      ["lat", "lng", "z"].forEach((k) => p.delete(k));
      window.history.replaceState(null, "", p.toString() ? `?${p}` : window.location.pathname);
    }
  }, [filters, view]);

  useEffect(() => {
    if (!message) return;
    const t = setTimeout(() => setMessage(null), MESSAGE_MS);
    return () => clearTimeout(t);
  }, [message]);

  const categoryByBrand = useMemo(
    () => Object.fromEntries(brands.map((b) => [b.id ?? "", b.category ?? ""])),
    [brands],
  );
  const brandName = (id?: string) => brands.find((b) => b.id === id)?.name ?? id ?? "";

  const fly = useCallback((lng: number, lat: number, z: number) => setFlyTo((p) => ({ lng, lat, z, key: (p?.key ?? 0) + 1 })), []);

  const onPick = (s: Suggestion) => {
    if (s.kind === "brand") setFilters((f) => (f.brands.includes(s.id) ? f : { ...f, brands: [...f.brands, s.id] }));
    if (s.kind === "state") {
      const st = STATES.find((x) => x.slug === s.id);
      setFilters((f) => ({ ...f, state: s.id }));
      if (st) fly(st.lng, st.lat, st.z);
    }
    if (s.kind === "city") {
      const c = CITIES.find((x) => x.name === s.id);
      if (c) fly(c.lng, c.lat, c.z);
    }
  };

  const onLocated = async ({ lat, lng }: { lat: number; lng: number }) => {
    if (!insideMalaysia(lat, lng)) {
      setMessage("You appear to be outside Malaysia");
      return;
    }
    setMe({ lat, lng });
    fly(lng, lat, 14);
    try {
      const res = await getNear({ lat, lng, radiusKm: NEAR_RADIUS_KM, filters });
      const n = res.features.length;
      setMessage(`${res.truncated ? `${n.toLocaleString("en-MY")}+` : n.toLocaleString("en-MY")} outlets within ${NEAR_RADIUS_KM} km`);
    } catch {
      // The map still moved; the count is a bonus.
    }
  };

  return (
    <div className="relative h-full w-full">
      <MapView
        filters={filters}
        initialView={initial.view}
        categoryByBrand={categoryByBrand}
        onViewChange={setView}
        onSelect={setSelected}
        onCountChange={setCount}
        flyTo={flyTo}
        userLocation={me}
        attributionLift={!!selected}
        dataUpdated={dataUpdated}
      />

      <div className="absolute inset-x-2 top-2 z-10 flex flex-col gap-1.5 md:max-w-xl">
        <SearchBox brands={brands} onPick={onPick} />
        <FilterBar filters={filters} brands={brands} onChange={setFilters} onOpenSheet={() => setSheetOpen(true)} />
      </div>

      {message && (
        <p role="status" className="absolute inset-x-0 top-28 z-10 mx-auto w-fit max-w-[90%] rounded bg-neutral-900/90 px-3 py-1.5 text-xs text-white">
          {message}
        </p>
      )}

      <div className={`absolute right-2 z-10 ${selected ? "bottom-40 md:bottom-8" : "bottom-8"}`}>
        <NearMeButton onLocated={onLocated} onMessage={setMessage} />
      </div>

      {selected && <OutletCard outlet={selected} brandName={brandName(selected.brandId)} onClose={() => setSelected(null)} />}

      <FilterSheet
        open={sheetOpen}
        filters={filters}
        brands={brands}
        count={count}
        onChange={setFilters}
        onClose={() => setSheetOpen(false)}
      />
    </div>
  );
}
