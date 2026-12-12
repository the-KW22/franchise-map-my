"use client";

type Props = {
  onLocated(pos: { lat: number; lng: number }): void;
  onMessage(msg: string): void;
};

/** Asks for the browser's location only when tapped; never on page load. */
export function NearMeButton({ onLocated, onMessage }: Props) {
  const locate = () => {
    if (!navigator.geolocation) {
      onMessage("Location is not available in this browser");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (p) => onLocated({ lat: p.coords.latitude, lng: p.coords.longitude }),
      (err) => onMessage(err.code === 1 ? "Location permission denied" : "Could not find your location"),
      { enableHighAccuracy: false, timeout: 10000, maximumAge: 60000 },
    );
  };
  return (
    <button
      type="button"
      onClick={locate}
      aria-label="Near me"
      title="Near me"
      className="flex h-11 w-11 items-center justify-center rounded-full bg-white text-lg shadow-md ring-1 ring-neutral-200"
    >
      📍
    </button>
  );
}
