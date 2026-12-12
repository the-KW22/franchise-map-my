/** Always-visible map credits (OpenFreeMap style, OpenMapTiles schema, OpenStreetMap data). */
export function Attribution({ lifted = false }: { lifted?: boolean }) {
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
    </div>
  );
}
