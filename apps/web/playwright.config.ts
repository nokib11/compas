import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "e2e",
  timeout: 60_000,
  use: { baseURL: "http://localhost:4310", viewport: { width: 1366, height: 768 } },
  // Starts the web app and the engine together, unless they are already running.
  webServer: {
    command: "npm run dev",
    cwd: "../..",
    url: "http://localhost:4310/api/health",
    reuseExistingServer: true,
    timeout: 90_000,
  },
});
