import Link from "next/link";
import type { Area } from "@/lib/api";
import { formatPer100k, formatPopulation } from "@/lib/areaFormat";

/** States in a table, in the order given (the API sorts by name). */
export function AreaTable({ areas }: { areas: Area[] }) {
  return (
    <table className="w-full text-left text-sm">
      <thead className="text-xs text-neutral-500">
        <tr>
          <th className="py-1 pr-2 font-medium">State</th>
          <th className="py-1 pr-2 text-right font-medium">Population</th>
          <th className="py-1 pr-2 text-right font-medium">Outlets</th>
          <th className="py-1 pr-2 text-right font-medium">Per 100,000</th>
          <th className="py-1 text-right font-medium">Brands not here</th>
        </tr>
      </thead>
      <tbody className="divide-y divide-neutral-200">
        {areas.map((a) => (
          <tr key={a.slug}>
            <td className="py-1.5 pr-2">
              <Link className="underline" href={`/areas/${encodeURIComponent(a.slug)}`}>
                {a.name}
              </Link>
            </td>
            <td className="py-1.5 pr-2 text-right">{formatPopulation(a.population)}</td>
            <td className="py-1.5 pr-2 text-right">{a.outlets.toLocaleString("en-US")}</td>
            <td className="py-1.5 pr-2 text-right">{formatPer100k(a.outletsPer100k)}</td>
            <td className="py-1.5 text-right">{a.brandsMissing}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
