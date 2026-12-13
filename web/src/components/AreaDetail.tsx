import Link from "next/link";
import type { Area } from "@/lib/api";
import { formatPer100k, formatPopulation } from "@/lib/areaFormat";
import { statusOf } from "@/lib/brandFormat";

function Figure({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded border border-neutral-200 p-3">
      <dt className="text-xs text-neutral-500">{label}</dt>
      <dd className="mt-1 text-lg font-semibold">{value}</dd>
    </div>
  );
}

export function AreaDetail({ area }: { area: Area }) {
  const brands = area.brands ?? [];
  const missing = area.missingBrands ?? [];
  return (
    <article className="mx-auto max-w-3xl space-y-6 px-4 py-6">
      <Link href="/areas" className="text-sm text-blue-700 underline">
        ← All states
      </Link>

      <header className="space-y-2">
        <h1 className="text-2xl font-bold">{area.name}</h1>
        <p className="text-sm text-neutral-600">
          How many outlets of the brands we track are open here, and which are not here yet.
        </p>
      </header>

      <dl className="grid gap-2 sm:grid-cols-4">
        <Figure label="Population" value={formatPopulation(area.population)} />
        <Figure label="Open outlets" value={area.outlets.toLocaleString("en-US")} />
        <Figure label="Outlets per 100,000 residents" value={formatPer100k(area.outletsPer100k)} />
        <Figure label="Brands not here yet" value={String(area.brandsMissing)} />
      </dl>

      <section aria-labelledby="present" className="space-y-2">
        <h2 id="present" className="text-lg font-semibold">
          Brands here ({brands.length})
        </h2>
        {brands.length === 0 ? (
          <p className="text-sm text-neutral-600">None of the brands we track has an open outlet here yet.</p>
        ) : (
          <table className="w-full text-left text-sm">
            <thead className="text-xs text-neutral-500">
              <tr>
                <th className="py-1 pr-2 font-medium">Brand</th>
                <th className="py-1 pr-2 font-medium">Category</th>
                <th className="py-1 pr-2 text-right font-medium">Outlets</th>
                <th className="py-1 text-right font-medium">Per 100,000</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-neutral-200">
              {brands.map((b) => (
                <tr key={b.id}>
                  <td className="py-1.5 pr-2">
                    <Link className="underline" href={`/brands/${encodeURIComponent(b.id)}`}>
                      {b.name}
                    </Link>
                    {b.acceptingFranchisees === "no" && (
                      <span className="ml-2 text-xs text-neutral-500">{statusOf(b).label}</span>
                    )}
                  </td>
                  <td className="py-1.5 pr-2 text-neutral-600">{b.category}</td>
                  <td className="py-1.5 pr-2 text-right">{b.outlets.toLocaleString("en-US")}</td>
                  <td className="py-1.5 text-right">{formatPer100k(b.outletsPer100k)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        <p>
          <Link href={`/?state=${encodeURIComponent(area.slug)}`} className="text-sm text-blue-700 underline">
            See these outlets on the map
          </Link>
        </p>
      </section>

      <section aria-labelledby="missing" className="space-y-2">
        <h2 id="missing" className="text-lg font-semibold">
          Brands not here yet ({missing.length})
        </h2>
        {missing.length === 0 ? (
          <p className="text-sm text-neutral-600">Every brand we track that takes franchisees is here.</p>
        ) : (
          <ul className="divide-y divide-neutral-200 rounded border border-neutral-200 text-sm">
            {missing.map((b) => (
              <li key={b.id} className="flex justify-between px-3 py-1.5">
                <Link className="underline" href={`/brands/${encodeURIComponent(b.id)}`}>
                  {b.name}
                </Link>
                <span className="text-neutral-600">{b.category}</span>
              </li>
            ))}
          </ul>
        )}
        <p className="text-xs text-neutral-500">
          Brands that only trade as benchmarks are left out. Not here yet can also mean we could not find the
          brand&apos;s outlets: it does not mean a gap in the market. Verify with the franchisor before deciding
          anything.
        </p>
      </section>

      <p className="text-xs text-neutral-500">
        Population: Department of Statistics Malaysia (DOSM), 1 January 2024, via OpenDOSM. Boundaries: geoBoundaries,
        derived from OpenStreetMap contributors and citypopulation.de.
      </p>
    </article>
  );
}
