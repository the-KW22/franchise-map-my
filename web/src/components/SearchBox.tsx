"use client";

import { useId, useState } from "react";
import type { Brand } from "@/lib/api";
import { searchSuggestions, type Suggestion } from "@/lib/search";

type Props = { brands: Brand[]; onPick(s: Suggestion): void };

const KIND_LABEL = { brand: "Brand", state: "State", city: "Place" } as const;

export function SearchBox({ brands, onPick }: Props) {
  const [q, setQ] = useState("");
  const listId = useId();
  const results = searchSuggestions(q, brands);
  const showList = q.trim().length > 0;

  return (
    <div className="relative">
      <input
        role="combobox"
        aria-expanded={showList}
        aria-controls={listId}
        aria-label="Search brand or place"
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder="Search brand or place…"
        className="w-full rounded-full bg-white px-4 py-2.5 text-sm shadow-md outline-none ring-1 ring-neutral-200 focus:ring-2 focus:ring-neutral-900"
      />
      {showList && (
        <ul id={listId} role="listbox" className="absolute inset-x-0 top-12 z-20 max-h-72 overflow-y-auto rounded-lg bg-white py-1 shadow-lg">
          {results.length === 0 && <li className="px-4 py-2 text-sm text-neutral-500">No matches</li>}
          {results.map((s) => (
            <li key={`${s.kind}:${s.id}`} role="presentation">
              <button
                type="button"
                role="option"
                aria-selected={false}
                className="flex w-full items-center justify-between px-4 py-2 text-left text-sm hover:bg-neutral-100"
                onClick={() => {
                  onPick(s);
                  setQ("");
                }}
              >
                <span>{s.label}</span>
                <span className="text-[11px] text-neutral-500">{KIND_LABEL[s.kind]}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
