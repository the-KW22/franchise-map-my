import type { Metadata, Viewport } from "next";
import Link from "next/link";
import { API_BASE_URL, MAP_STYLE_URL } from "@/lib/config";
import "./globals.css";

export const metadata: Metadata = {
  title: "Franchise Map Malaysia",
  description: "Every outlet of franchise brands in Malaysia on one map, for would-be franchisees.",
};

export const viewport: Viewport = { width: "device-width", initialScale: 1 };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://tiles.openfreemap.org" crossOrigin="" />
        <link rel="preconnect" href={API_BASE_URL} crossOrigin="" />
        {/* Start these before the JavaScript has loaded; MapLibre and loadStyle() use them later. */}
        <link rel="preload" href={MAP_STYLE_URL} as="fetch" crossOrigin="anonymous" />
        <link rel="preload" href="/maplibre-gl-csp-worker.js" as="fetch" crossOrigin="anonymous" />
      </head>
      <body className="flex h-dvh flex-col bg-white text-neutral-900 antialiased">
        <header className="flex h-11 shrink-0 items-center justify-between bg-neutral-900 px-3 text-white">
          <span className="text-sm font-semibold">Franchise Map Malaysia</span>
          <nav className="flex gap-4 text-sm">
            <Link href="/" className="hover:underline">
              Map
            </Link>
            <Link href="/brands" className="hover:underline">
              Brands
            </Link>
            <Link href="/areas" className="hover:underline">
              Areas
            </Link>
          </nav>
        </header>
        <main className="relative min-h-0 flex-1">{children}</main>
        <footer className="shrink-0 truncate border-t border-neutral-200 px-3 py-1 text-[11px] text-neutral-500">
          Outlet data from public sources. Not every outlet is franchisee-owned.
        </footer>
      </body>
    </html>
  );
}
