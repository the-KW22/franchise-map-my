import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { BrandDetail } from "@/components/BrandDetail";
import { ApiError, getBrand, getBrands, type Brand } from "@/lib/api";

/** Rebuilt daily at most, so a page built while the API was down fixes itself. */
export const revalidate = 86400;

type Params = { params: Promise<{ id: string }> };

/** Build one page per brand. If the API is unreachable at build time the pages are rendered on first visit. */
export async function generateStaticParams() {
  try {
    return (await getBrands()).map((b) => ({ id: b.id as string }));
  } catch {
    return [];
  }
}

async function load(id: string): Promise<Brand> {
  try {
    return await getBrand(id);
  } catch (e) {
    if (e instanceof ApiError && e.status === 404) notFound();
    throw e;
  }
}

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const brand = await load((await params).id);
  return {
    title: `${brand.name}: outlets and franchise costs | Franchise Map Malaysia`,
    description: brand.description,
  };
}

export default async function BrandPage({ params }: Params) {
  const brand = await load((await params).id);
  return (
    <div className="h-full overflow-y-auto">
      <BrandDetail brand={brand} />
    </div>
  );
}
