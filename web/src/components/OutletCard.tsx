import type { SelectedOutlet } from "./MapView";

type Props = { outlet: SelectedOutlet; brandName: string; onClose(): void };

function isHttp(url?: string): url is string {
  return !!url && /^https?:\/\//i.test(url);
}

/** Popup for one outlet: a bottom card on phones, an anchored card on desktop. */
export function OutletCard({ outlet, brandName, onClose }: Props) {
  const cityLine = [outlet.postcode, outlet.city].filter(Boolean).join(" ");
  return (
    <div
      role="dialog"
      aria-label="Outlet details"
      className="absolute inset-x-2 bottom-2 z-20 rounded-xl bg-white p-4 shadow-xl md:inset-x-auto md:bottom-8 md:left-4 md:right-auto md:w-80"
    >
      <button
        type="button"
        aria-label="Close"
        onClick={onClose}
        className="absolute right-2 top-2 h-8 w-8 text-lg text-neutral-500"
      >
        ×
      </button>
      <h2 className="pr-8 text-base font-semibold">
        {brandName} · {outlet.name}
      </h2>
      {outlet.address && (
        <p className="mt-1 text-sm text-neutral-700">{outlet.address}</p>
      )}
      {cityLine && <p className="text-sm text-neutral-700">{cityLine}</p>}
      {outlet.approximate && (
        <p className="mt-1 text-xs text-neutral-500">
          Approximate location: the pin marks the nearby building, street or
          postcode area, not the exact shop.
        </p>
      )}
      {isHttp(outlet.sourceUrl) && (
        <a
          href={outlet.sourceUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="mt-3 inline-block rounded-lg bg-neutral-900 px-3 py-1.5 text-sm text-white"
        >
          Source ↗
        </a>
      )}
    </div>
  );
}
