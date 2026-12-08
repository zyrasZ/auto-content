import type { NextConfig } from "next";

const backendInternal = (
  process.env.BACKEND_INTERNAL_URL ||
  (process.env.NODE_ENV !== "production" ? "http://127.0.0.1:8000" : "")
).replace(/\/$/, "");

const nextConfig: NextConfig = {
  images: {
    unoptimized: true,
  },
  async rewrites() {
    if (!backendInternal) {
      return [];
    }
    return [
      {
        source: "/api/v1/:path*",
        destination: `${backendInternal}/api/v1/:path*`,
      },
      {
        source: "/media/:path*",
        destination: `${backendInternal}/media/:path*`,
      },
    ];
  },
};

export default nextConfig;
