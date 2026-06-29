import type { NextConfig } from "next";

const config: NextConfig = {
  // Strict mode — catches development issues early
  reactStrictMode: true,

  // Output: standalone for Docker deployments
  output: process.env.NEXT_OUTPUT === "standalone" ? "standalone" : undefined,

  // Image domains — add as external image providers are added
  images: {
    remotePatterns: [
      {
        protocol: "https",
        hostname: "**.sportsos.app",
      },
    ],
  },

  // Environment variables exposed to the browser
  // Prefix with NEXT_PUBLIC_ — never expose secrets here
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000",
    NEXT_PUBLIC_APP_ENV: process.env.NEXT_PUBLIC_APP_ENV ?? "development",
  },

  // Redirects (empty for now — add as routing needs grow)
  async redirects() {
    return [];
  },

  // Headers — security headers applied to all routes
  async headers() {
    return [
      {
        source: "/(.*)",
        headers: [
          { key: "X-Frame-Options", value: "DENY" },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          {
            key: "Permissions-Policy",
            value: "camera=(), microphone=(), geolocation=(self)",
          },
        ],
      },
    ];
  },
};

export default config;
