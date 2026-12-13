import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  async headers() {
    return [
      {
        // Copied from node_modules at build time, so its name is not hashed: let browsers reuse it for a day
        // instead of revalidating on every visit.
        source: "/maplibre-gl-csp-worker.js",
        headers: [{ key: "Cache-Control", value: "public, max-age=86400, stale-while-revalidate=604800" }],
      },
    ];
  },
};

export default nextConfig;
