import { defineConfig, devices } from "@playwright/test";

const browserChannel = process.env.ALT_M35_BROWSER_CHANNEL;

export default defineConfig({
  testDir: "./tests/e2e",
  timeout: 60_000,
  expect: {
    timeout: 10_000
  },
  fullyParallel: false,
  workers: 1,
  reporter: process.env.CI ? "line" : "list",
  use: {
    baseURL: "http://127.0.0.1:3000",
    trace: "retain-on-failure",
    screenshot: "only-on-failure"
  },
  projects: [
    {
      name: "chromium",
      use: {
        ...devices["Desktop Chrome"],
        ...(browserChannel ? { channel: browserChannel } : {})
      }
    }
  ],
  webServer: [
    {
      command:
        "uv run --project services/learning-engine --locked " +
        "uvicorn ai_learning_twin_learning_engine.main:app " +
        "--host 127.0.0.1 --port 8000",
      cwd: ".",
      url: "http://127.0.0.1:8000/openapi.json",
      timeout: 120_000,
      reuseExistingServer: !process.env.CI,
      env: {
        ALT_M35_PRACTICE_REPOSITORY: "memory"
      }
    },
    {
      command:
        "pnpm --filter @fahmio/web exec next dev --turbopack --hostname 127.0.0.1 --port 3000",
      cwd: ".",
      url: "http://127.0.0.1:3000/practice",
      timeout: 120_000,
      reuseExistingServer: !process.env.CI,
      env: {
        NEXT_PUBLIC_LEARNING_ENGINE_URL: "http://127.0.0.1:8000"
      }
    }
  ]
});
