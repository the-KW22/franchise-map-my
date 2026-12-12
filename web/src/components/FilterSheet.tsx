"use client";

import type { Brand } from "@/lib/api";
import type { Filters } from "@/lib/filters";
import { EMPTY_FILTERS } from "./FilterBar";
import { BrandField, CategoryField, StateField } from "./FilterFields";

type Props = {
  open: boolean;
  filters: Filters;
  brands: Brand[];
  /** Outlets (or clusters' outlets) in the current view, when known. */
  count?: number | null;
  onChange(f: Filters): void;
  onClose(): void;
};

/** Phone filters: a bottom sheet over the map. */
export function FilterSheet({ open, filters, brands, count, onChange, onClose }: Props) {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-30 md:hidden">
      <button type="button" aria-label="Close filters" className="absolute inset-0 bg-black/40" onClick={onClose} />
      <div role="dialog" aria-label="Filters" className="absolute inset-x-0 bottom-0 max-h-[80dvh] overflow-y-auto rounded-t-2xl bg-white p-4 shadow-2xl">
        <div className="mx-auto mb-3 h-1 w-9 rounded bg-neutral-300" />
        <h2 className="mb-2 text-base font-semibold">Filters</h2>
        <h3 className="mb-1 mt-3 text-[11px] font-medium uppercase text-neutral-500">Brand</h3>
        <BrandField filters={filters} brands={brands} onChange={onChange} />
        <h3 className="mb-1 mt-3 text-[11px] font-medium uppercase text-neutral-500">Category</h3>
        <CategoryField filters={filters} brands={brands} onChange={onChange} />
        <h3 className="mb-1 mt-3 text-[11px] font-medium uppercase text-neutral-500">State</h3>
        <StateField filters={filters} onChange={onChange} />
        <h3 className="mb-1 mt-3 text-[11px] font-medium uppercase text-neutral-500">Franchise</h3>
        <button
          type="button"
          aria-pressed={!!filters.open}
          onClick={() => onChange({ ...filters, open: !filters.open })}
          className={`rounded-full border px-3 py-1.5 text-xs ${filters.open ? "border-neutral-900 bg-neutral-900 text-white" : "border-neutral-300"}`}
        >
          {filters.open ? "✓ " : ""}Open to franchisees
        </button>
        <div className="sticky bottom-0 mt-5 flex items-center gap-3 bg-white pt-2">
          <button type="button" onClick={onClose} className="flex-1 rounded-lg bg-neutral-900 py-2.5 text-sm font-medium text-white">
            {typeof count === "number" ? `Show ${count.toLocaleString("en-MY")} outlets` : "Show outlets"}
          </button>
          <button type="button" onClick={() => onChange(EMPTY_FILTERS)} className="text-sm text-neutral-600 underline">
            Reset
          </button>
        </div>
      </div>
    </div>
  );
}
