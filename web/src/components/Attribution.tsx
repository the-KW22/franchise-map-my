/** Always-visible map credits (OpenFreeMap style, OpenMapTiles schema, OpenStreetMap data). */
/** "13 Dec 2026" from an ISO timestamp, in Malaysia time; "" if it does not parse. */
export function formatUpdated(iso?: string): string {
  const d = iso ? new Date(iso) : null;
  if (!d || Number.isNaN(d.getTime())) return "";
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "Asia/Kuala_Lumpur" });
}

export function Attribution({ lifted = false, updated }: { lifted?: boolean; updated?: string }) {
  const date = formatUpdated(updated);
  return (
    <div
      data-testid="attribution"
      className={`pointer-events-auto absolute left-1 z-10 rounded bg-white/85 px-1.5 py-0.5 text-[10px] text-neutral-700 ${
        lifted ? "bottom-36 md:bottom-1" : "bottom-1"
      }`}
    >
      <a className="underline" href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">
        © OpenStreetMap contributors
      </a>
      {" · "}
      <a className="underline" href="https://openfreemap.org" target="_blank" rel="noopener noreferrer">
        OpenFreeMap
      </a>
      {" · "}
      <a className="underline" href="https://openmaptiles.org" target="_blank" rel="noopener noreferrer">
        OpenMapTiles
      </a>
      {date && <span data-testid="last-updated"> · Data updated {date}</span>}
    </div>
  );
}
