"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import type { Brand } from "@/lib/api";
import { capitalText, feeText, formatRoyalty, statusOf } from "@/lib/brandFormat";
import { sortBrands, type SortDir, type SortKey } from "@/lib/brandSort";

const COLUMNS: { key: SortKey; label: string; numeric?: boolean }[] = [
  { key: "name", label: "Brand" },
  { key: "category", label: "Category" },
  { key: "outlets", label: "Outlets", numeric: true },
  { key: "fee", label: "Franchise fee" },
  { key: "capital", label: "Initial capital" },
  { key: "royalty", label: "Royalty" },
  { key: "open", label: "Open to franchisees" },
];

const MISSING = <span className="text-neutral-400">not disclosed</span>;

export function BrandTable({ brands }: { brands: Brand[] }) {
  const [key, setKey] = useState<SortKey>("name");
  const [dir, setDir] = useState<SortDir>("asc");
  const rows = useMemo(() => sortBrands(brands, key, dir), [brands, key, dir]);

  const click = (k: SortKey) => {
    if (k === key) setDir(dir === "asc" ? "desc" : "asc");
    else {
      setKey(k);
      setDir(k === "outlets" ? "desc" : "asc");
    }
  };

  return (
    <div className="overflow-x-auto rounded border border-neutral-200">
      <table className="w-full min-w-[44rem] text-left text-sm">
        <thead className="bg-neutral-50">
          <tr>
            {COLUMNS.map((c) => (
              <th
                key={c.key}
                scope="col"
                aria-sort={c.key === key ? (dir === "asc" ? "ascending" : "descending") : "none"}
                className={`px-3 py-2 font-semibold ${c.numeric ? "text-right" : ""}`}
              >
                <button type="button" onClick={() => click(c.key)} className="font-semibold hover:underline">
                  {c.label}
                  {c.key === key && <span aria-hidden="true">{dir === "asc" ? " ▲" : " ▼"}</span>}
                </button>
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-neutral-200">
          {rows.map((b) => (
            <tr key={b.id}>
              <th scope="row" className="px-3 py-2 font-medium">
                <Link className="text-blue-700 underline" href={`/brands/${encodeURIComponent(b.id ?? "")}`}>
                  {b.name}
                </Link>
              </th>
              <td className="px-3 py-2">{b.category}</td>
              <td className="px-3 py-2 text-right tabular-nums">{(b.outletCount ?? 0).toLocaleString("en-US")}</td>
              <td className="px-3 py-2">{feeText(b) || MISSING}</td>
              <td className="px-3 py-2">{capitalText(b) || MISSING}</td>
              <td className="px-3 py-2">{formatRoyalty(b.royaltyPct) || MISSING}</td>
              <td className="px-3 py-2">{statusOf(b).label}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
