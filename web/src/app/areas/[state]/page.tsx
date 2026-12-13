import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { AreaDetail } from "@/components/AreaDetail";
import { ApiError, getArea, getAreas, type Area } from "@/lib/api";

/** Rebuilt daily at most, so a page built while the API was down fixes itself. */
export const revalidate = 86400;

type Params = { params: Promise<{ state: string }> };

/** Build one page per state. If the API is unreachable at build time the pages are rendered on first visit. */
export async function generateStaticParams() {
  try {
    return (await getAreas()).map((a) => ({ state: a.slug }));
  } catch {
    return [];
  }
}

async function load(state: string): Promise<Area> {
  try {
    return await getArea(state);
  } catch (e) {
    if (e instanceof ApiError && e.status === 404) notFound();
    throw e;
  }
}

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const area = await load((await params).state);
  return {
    title: `Franchise outlets in ${area.name} | Franchise Map Malaysia`,
    description: `Which franchise brands have outlets in ${area.name}, outlets per 100,000 residents, and brands not here yet.`,
  };
}

export default async function AreaPage({ params }: Params) {
  const area = await load((await params).state);
  return (
    <div className="h-full overflow-y-auto">
      <AreaDetail area={area} />
    </div>
  );
}
