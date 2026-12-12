import type { Brand } from "@/lib/api";
import type { Filters } from "@/lib/filters";
import { STATES } from "@/lib/places";

type Option = { value: string; label: string };

function OptionList({
  label,
  options,
  selected,
  onToggle,
}: {
  label: string;
  options: Option[];
  selected: string[];
  onToggle(value: string): void;
}) {
  if (options.length === 0) return <p className="text-xs text-neutral-500">No data yet</p>;
  return (
    <div role="listbox" aria-label={label} aria-multiselectable className="flex flex-wrap gap-1.5">
      {options.map((o) => {
        const on = selected.includes(o.value);
        return (
          <button
            key={o.value}
            type="button"
            role="option"
            aria-selected={on}
            onClick={() => onToggle(o.value)}
            className={`rounded-full border px-3 py-1.5 text-xs ${on ? "border-neutral-900 bg-neutral-900 text-white" : "border-neutral-300 bg-white text-neutral-800"}`}
          >
            {o.label}
          </button>
        );
      })}
    </div>
  );
}

export function categoriesOf(brands: Brand[]): string[] {
  return [...new Set(brands.map((b) => b.category).filter((c): c is string => !!c))].sort();
}

type FieldProps = { filters: Filters; brands: Brand[]; onChange(f: Filters): void };

export function BrandField({ filters, brands, onChange }: FieldProps) {
  const options = brands.filter((b) => b.id).map((b) => ({ value: b.id!, label: b.name ?? b.id! }));
  return (
    <OptionList
      label="Brand"
      options={options}
      selected={filters.brands}
      onToggle={(id) =>
        onChange({
          ...filters,
          brands: filters.brands.includes(id) ? filters.brands.filter((b) => b !== id) : [...filters.brands, id],
        })
      }
    />
  );
}

export function CategoryField({ filters, brands, onChange }: FieldProps) {
  return (
    <OptionList
      label="Category"
      options={categoriesOf(brands).map((c) => ({ value: c, label: c }))}
      selected={filters.category ? [filters.category] : []}
      onToggle={(c) => onChange({ ...filters, category: filters.category === c ? undefined : c })}
    />
  );
}

export function StateField({ filters, onChange }: Pick<FieldProps, "filters" | "onChange">) {
  return (
    <OptionList
      label="State"
      options={STATES.map((s) => ({ value: s.slug, label: s.name }))}
      selected={filters.state ? [filters.state] : []}
      onToggle={(s) => onChange({ ...filters, state: filters.state === s ? undefined : s })}
    />
  );
}
