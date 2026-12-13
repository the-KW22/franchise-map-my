import type { Metadata } from "next";
import { AreaTable } from "@/components/AreaTable";
import { getAreas, type Area } from "@/lib/api";

/** Rebuilt hourly at most, so a page built while the API was down fixes itself. */
export const revalidate = 3600;

export const metadata: Metadata = {
  title: "Franchise outlets by state in Malaysia | Franchise Map Malaysia",
  description: "Outlets per 100,000 residents and the brands not yet present, state by state.",
};

export default async function AreasPage() {
  let areas: Area[] = [];
  let failed = false;
  try {
    areas = await getAreas();
  } catch {
    failed = true;
  }
  return (
    <div className="h-full overflow-y-auto">
      <div className="mx-auto max-w-4xl space-y-4 px-4 py-6">
        <h1 className="text-2xl font-bold">How crowded is each state?</h1>
        <p className="text-sm text-neutral-600">
          Open outlets of the brands we track, per 100,000 residents. Open a state to see which brands are there and
          which are not. Verify with the franchisor before deciding anything.
        </p>
        {failed ? (
          <p role="alert" className="text-sm text-red-700">
            The state list could not be loaded. Try again in a few minutes.
          </p>
        ) : (
          <AreaTable areas={areas} />
        )}
      </div>
    </div>
  );
}
