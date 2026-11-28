import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  timeout: 60_000,
  fullyParallel: false, // tests share one demo database and run as a story
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  // in CI, "github" turns each failing test into an annotation on the run
  reporter: process.env.CI ? [["list"], ["github"], ["html", { open: "never" }]] : [["list"], ["html", { open: "never" }]],
  use: { baseURL: process.env.BASE_URL ?? "http://localhost:8080", trace: "retain-on-failure", screenshot: "only-on-failure" },
  // PW_CHANNEL=msedge or chrome runs against an installed browser instead of Playwright's download
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"], channel: process.env.PW_CHANNEL } },
    { name: "phone", use: { ...devices["Pixel 7"], channel: process.env.PW_CHANNEL }, testMatch: /smoke/ },
  ],
});
