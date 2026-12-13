import Link from "next/link";
import type { Brand } from "@/lib/api";
import {
  NOT_DISCLOSED,
  capitalText,
  feeText,
  formatDate,
  formatRoyalty,
  sourceTypeLabel,
  statusOf,
} from "@/lib/brandFormat";
import { BrandMiniMap } from "./BrandMiniMap";

const TONES = {
  open: "bg-emerald-100 text-emerald-900",
  benchmark: "bg-amber-100 text-amber-900",
  unknown: "bg-neutral-200 text-neutral-800",
};

function Cost({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded border border-neutral-200 p-3">
      <dt className="text-xs text-neutral-500">{label}</dt>
      <dd className={value ? "mt-1 font-semibold" : "mt-1 text-neutral-500"}>{value || NOT_DISCLOSED}</dd>
    </div>
  );
}

export function BrandDetail({ brand }: { brand: Brand }) {
  const id = brand.id ?? "";
  const category = brand.category ?? "";
  const status = statusOf(brand);
  const states = brand.stateCounts ?? [];
  const hasCosts = Boolean(feeText(brand) || capitalText(brand) || brand.royaltyPct != null);
  const refreshed = formatDate(brand.lastRefreshed);

  return (
    <article className="mx-auto max-w-3xl space-y-6 px-4 py-6">
      <Link href="/" className="text-sm text-blue-700 underline">
        ← Back to the map
      </Link>

      <header className="space-y-2">
        <h1 className="text-2xl font-bold">{brand.name}</h1>
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <span className={`rounded-full px-2.5 py-0.5 font-medium ${TONES[status.tone]}`}>{status.label}</span>
          <span className="text-neutral-600">{category}</span>
          {brand.franchisorCompany && <span className="text-neutral-600">· {brand.franchisorCompany}</span>}
        </div>
        {brand.description && <p className="text-neutral-800">{brand.description}</p>}
      </header>

      <section aria-labelledby="costs" className="space-y-2">
        <h2 id="costs" className="text-lg font-semibold">
          Costs
        </h2>
        <dl className="grid gap-2 sm:grid-cols-3">
          <Cost label="Franchise fee" value={feeText(brand)} />
          <Cost label="Initial capital" value={capitalText(brand)} />
          <Cost label="Royalty" value={formatRoyalty(brand.royaltyPct)} />
        </dl>
        {hasCosts && brand.costSourceUrl ? (
          <p className="text-sm text-neutral-600" data-testid="cost-source">
            From{" "}
            <a className="underline" href={brand.costSourceUrl} target="_blank" rel="noopener noreferrer">
              {sourceTypeLabel(brand.costSourceType)}
            </a>
            , as of {formatDate(brand.costAsOf)}.
            {brand.costQuotedText && <q className="mt-1 block italic">{brand.costQuotedText}</q>}
          </p>
        ) : (
          <p className="text-sm text-neutral-600">The brand has not published costs that we could find.</p>
        )}
        <p className="text-xs text-neutral-500">
          Figures are what the brand publishes and may be out of date. Verify with the franchisor before deciding
          anything.
        </p>
      </section>

      <section aria-labelledby="outlets" className="space-y-2">
        <h2 id="outlets" className="text-lg font-semibold">
          Outlets: {(brand.outletCount ?? 0).toLocaleString("en-US")}
        </h2>
        <BrandMiniMap brandId={id} category={category} />
        <Link href={`/?brand=${encodeURIComponent(id)}`} className="inline-block text-sm text-blue-700 underline">
          Open on the full map
        </Link>
        {refreshed && <p className="text-xs text-neutral-500">Outlets last refreshed {refreshed}.</p>}
      </section>

      {states.length > 0 && (
        <section aria-labelledby="by-state" className="space-y-2">
          <h2 id="by-state" className="text-lg font-semibold">
            Outlets by state
          </h2>
          <ul className="divide-y divide-neutral-200 rounded border border-neutral-200 text-sm">
            {states.map((s) => (
              <li key={s.slug} className="flex justify-between px-3 py-1.5">
                <Link
                  className="underline"
                  href={`/?brand=${encodeURIComponent(id)}&state=${encodeURIComponent(s.slug ?? "")}`}
                >
                  {s.name}
                </Link>
                <span>{s.outlets}</span>
              </li>
            ))}
          </ul>
        </section>
      )}

      {brand.franchiseUrl && (
        <p>
          <a
            className="inline-block rounded bg-neutral-900 px-4 py-2 text-sm font-medium text-white"
            href={brand.franchiseUrl}
            target="_blank"
            rel="noopener noreferrer"
          >
            Official franchise page
          </a>
        </p>
      )}
    </article>
  );
}
