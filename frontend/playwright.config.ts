import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: false,
  retries: 0,
  expect: { timeout: 20_000 },
  reporter: [["list"], ["html", { open: "never" }]],
  use: {
    baseURL: "http://127.0.0.1:3100",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: {
    command: "npx concurrently --kill-others-on-fail \"cd ../backend && python -m uvicorn main:app --host 127.0.0.1 --port 8100\" \"npx next start --hostname 127.0.0.1 --port 3100\"",
    url: "http://127.0.0.1:3100/auth/login",
    env: { NEXT_PUBLIC_API_URL: "http://127.0.0.1:8100" },
    reuseExistingServer: true,
    timeout: 120_000,
  },
});
