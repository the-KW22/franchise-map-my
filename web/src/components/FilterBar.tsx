"use client";

import { useState } from "react";
import type { Brand } from "@/lib/api";
import type { Filters } from "@/lib/filters";
import { STATES } from "@/lib/places";
import { useMediaQuery } from "@/lib/useMediaQuery";
import { BrandField, CategoryField, StateField } from "./FilterFields";

type Props = { filters: Filters; brands: Brand[]; onChange(f: Filters): void; onOpenSheet(): void };
type Menu = "brand" | "category" | "state";

export const EMPTY_FILTERS: Filters = { brands: [], category: undefined, state: undefined, open: false };

export function hasFilters(f: Filters): boolean {
  return f.brands.length > 0 || !!f.category || !!f.state || !!f.open;
}

function Chip({ label, active, pressed, onClick }: { label: string; active: boolean; pressed?: boolean; onClick(): void }) {
  return (
    <button
      type="button"
      aria-pressed={pressed}
      onClick={onClick}
      className={`shrink-0 rounded-full border px-3 py-1.5 text-xs shadow-sm ${active ? "border-neutral-900 bg-neutral-900 text-white" : "border-neutral-300 bg-white text-neutral-800"}`}
    >
      {label}
    </button>
  );
}

export function FilterBar({ filters, brands, onChange, onOpenSheet }: Props) {
  const desktop = useMediaQuery("(min-width: 768px)");
  const [menu, setMenu] = useState<Menu | null>(null);

  const open = (m: Menu) => (desktop ? setMenu(menu === m ? null : m) : onOpenSheet());
  const brandLabel =
    filters.brands.length === 1
      ? (brands.find((b) => b.id === filters.brands[0])?.name ?? filters.brands[0])
      : filters.brands.length > 1
        ? `${filters.brands.length} brands`
        : "Brand ▾";
  const stateLabel = filters.state ? (STATES.find((s) => s.slug === filters.state)?.name ?? filters.state) : "State ▾";

  return (
    <div className="relative">
      <div className="flex gap-1.5 overflow-x-auto pb-1 md:overflow-visible">
        <Chip label={brandLabel} active={filters.brands.length > 0} onClick={() => open("brand")} />
        <Chip label={filters.category ?? "Category ▾"} active={!!filters.category} onClick={() => open("category")} />
        <Chip label={stateLabel} active={!!filters.state} onClick={() => open("state")} />
        <Chip
          label="Open to franchisees"
          active={!!filters.open}
          pressed={!!filters.open}
          onClick={() => onChange({ ...filters, open: !filters.open })}
        />
        {hasFilters(filters) && (
          <button type="button" onClick={() => onChange(EMPTY_FILTERS)} className="shrink-0 px-2 text-xs text-neutral-700 underline">
            Reset
          </button>
        )}
      </div>
      {desktop && menu && (
        <div className="absolute left-0 top-9 z-20 max-h-72 w-80 overflow-y-auto rounded-lg bg-white p-3 shadow-lg">
          {menu === "brand" && <BrandField filters={filters} brands={brands} onChange={onChange} />}
          {menu === "category" && <CategoryField filters={filters} brands={brands} onChange={onChange} />}
          {menu === "state" && <StateField filters={filters} onChange={onChange} />}
        </div>
      )}
    </div>
  );
}
