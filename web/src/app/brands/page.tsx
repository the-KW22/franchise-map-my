import type { Metadata } from "next";
import { BrandTable } from "@/components/BrandTable";
import { getBrands, type Brand } from "@/lib/api";

/** Rebuilt hourly at most, so a page built while the API was down fixes itself. */
export const revalidate = 3600;

export const metadata: Metadata = {
  title: "Franchise brands in Malaysia: costs compared | Franchise Map Malaysia",
  description: "Outlet counts and published franchise costs for each brand, side by side.",
};

export default async function BrandsPage() {
  let brands: Brand[] = [];
  let failed = false;
  try {
    brands = await getBrands();
  } catch {
    failed = true;
  }
  return (
    <div className="h-full overflow-y-auto">
      <div className="mx-auto max-w-5xl space-y-4 px-4 py-6">
        <h1 className="text-2xl font-bold">Brands compared</h1>
        <p className="text-sm text-neutral-600">
          Costs are only what each brand publishes itself, with the source and date on its page. Open a brand to see
          where a figure came from. Verify with the franchisor before deciding anything.
        </p>
        {failed ? (
          <p role="alert" className="text-sm text-red-700">
            The brand list could not be loaded. Try again in a few minutes.
          </p>
        ) : (
          <BrandTable brands={brands} />
        )}
      </div>
    </div>
  );
}
