import type { NextConfig } from "next";

const engineUrl = process.env.ENGINE_URL ?? "http://127.0.0.1:8310";

const nextConfig: NextConfig = {
  agentRules: false,
  experimental: { agentUpgrade: false },
  devIndicators: false,
  // The browser only talks to this app; requests to /api are passed on to the engine.
  rewrites: async () => [{ source: "/api/:path*", destination: `${engineUrl}/:path*` }],
};

export default nextConfig;
